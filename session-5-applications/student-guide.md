# Session 5 — Student guide

**One real study, end to end**

Today you take one published study, Selway-Clarke et al. (2025), round the whole
modelling cycle you have learned: why they built the model they did, how they chose
between competing hypotheses, what the evidence supports, and how you would review it.
At each step you do the same thing to our own smoking model.

Python with scikit-learn for P2 and P3. Start Jupyter **in this folder**
(`session-5-applications/`) and open a **new notebook**. All the code you need is in
this guide. P1 and P4 need only paper or a text file. Formative, no marks. A PGTA is
circulating.

| | Practical | Time | What you come away with |
|---|---|---|---|
| P1 | Ours vs theirs | 13 min | Your Session 3 mechanism mapped onto the paper's hypotheses, and what their "immune" module really tests |
| P2 | Their pipeline, our model | 20 min | Distances → MDS → classifiers on our model, and a verdict on our cohort with its limits |
| P3 | Choosing is not estimating | 12 min | Parameters within the chosen mechanism, and which ones the data can't pin down |
| P4 | Be the reviewer | 20 min | A review of the study, section by section, using your dossier's eight headings |

**Bring:** your dossier (`model-dossier.md`), especially §4.3 (your Session 3
mechanism) and §5.

**Predict before you run.** Write each 🔮 prediction in your dossier's prediction log
first.

---

## Practical 1 — Ours vs theirs (13 min)

**Why.** In Session 3 your group added one mechanism to explain recovery. The paper
did the same thing with four hypotheses, at research scale. Comparing the two is
Session 2's skill (reading a model against its specification) applied to a published
model.

**You need:** your dossier §4.3, and the paper's ODD,
[`odd/selway-clarke-odd.md`](odd/selway-clarke-odd.md). Read **sections 1–3
and 7 and the parameter table**.

**Steps**

1. 🔮 Which of the paper's four hypotheses (Quiescent, Protected, Immune,
   Smoking-addicted drivers) is closest to your Session 3 mechanism?
2. Fill in this table for your mechanism (5 min):

   | | Our model | Their model | Would the difference change patterns (a)–(c)? |
   |---|---|---|---|
   | What the mechanism does | | | |
   | When it acts (smoking, after quitting, always) | | | |
   | Its parameters | | | |

3. **Spec gap (Session 2).** Find one thing their ODD doesn't pin down: a place where
   two careful programmers could build different models. (Look for **[gap]**.)
   Does it matter for their question?
4. **One test (Session 2 toolkit).** Write one test you would run on their code: an
   extreme parameter, a known result, or an invariant.
5. **What does their "immune" module test?** Read its rule in §7.7. Is it immune
   biology, or something more general?

**You're done when** you can say which hypothesis yours corresponds to, one way they
differ, and what the "immune" rule actually is.

📒 **Dossier §8:** start the competing-explanations list with the paper's four.

---

## Practical 2 — Their pipeline, our model (20 min)

**Why.** The paper didn't fit one model. It asked *which* hypotheses explain the data,
with no likelihood. Its recipe: simulate a library of runs for every hypothesis,
compare cohorts with a set of **distance functions**, turn each distance table into
coordinates with **multidimensional scaling (MDS)**, train classifiers on the runs
(where the answer is known), check that the data sit inside the library, and only
then classify the data. You'll do every step on our model.

**The data**

- `data/distance_library.npz`: one 751 × 751 table per distance function. Rows and
  columns 0–749 are simulated cohorts, 150 from each of five paradigms (`base`,
  `fitness_cost`, `immune`, `reservoir`, `reservoir+immune`), each with parameters
  drawn at random from broad ranges. **Row and column 750 is the observed
  cohort** you have studied since Session 3. `labels` holds the 750 paradigm names.
- The seven distances each compare two cohorts patient by patient (weighted by
  log(1 + cells sequenced)):

  | Distance | Compares | Like the paper's |
  |---|---|---|
  | `wasserstein` | each patient's mutation counts (earth-mover distance) | Wasserstein, unnormalised |
  | `wasserstein_mean` | the same after subtracting each patient's mean | mean-normalised |
  | `wasserstein_z` | the same after z-scoring | z-normalised |
  | `spread` | within-patient spread (SD / mean) | dispersion |
  | `low_share` | share of a smoker's cells that look unexposed | the less-mutated peak |
  | `neg_random` | a random number: **negative control** | random control |
  | `neg_zero` | always 0: **negative control** | constant control |

- `data/library_runs.csv`: the paradigm and parameters of each run, in the same order.
  **Don't use the parameters as features**: you could never measure them in a patient.

### Step 1 — Load, and look at one distance (≈4 min)

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold, cross_val_score, cross_val_predict
from sklearn.metrics import ConfusionMatrixDisplay

lib = np.load("data/distance_library.npz")
y = lib["labels"]                                   # 750 labels; row 750 is the data
DISTANCES = [k for k in lib.files if k != "labels"]
REAL = [d for d in DISTANCES if not d.startswith("neg")]
CONTROLS = ["neg_random", "neg_zero"]
PARADIGMS = ["base", "fitness_cost", "immune", "reservoir", "reservoir+immune"]

def classical_mds(D, k):
    """Coordinates whose Euclidean distances approximate the table D."""
    n = len(D)
    J = np.eye(n) - 1 / n
    B = -0.5 * J @ (D ** 2) @ J
    vals, vecs = np.linalg.eigh(B)
    top = np.argsort(vals)[::-1][:k]
    return vecs[:, top] * np.sqrt(np.maximum(vals[top], 0))

E = classical_mds(lib["spread"].astype(float), 2)
for p in PARADIGMS:
    i = np.r_[y == p, False]
    plt.scatter(*E[i].T, s=10, alpha=0.6, label=p)
plt.scatter(*E[-1], marker="*", s=300, c="k", label="observed")
plt.legend(); plt.xlabel("MDS 1"); plt.ylabel("MDS 2");
```

MDS finds points whose distances on the map match the table, like drawing a map from
a table of road distances. Why do three paradigms land on top of each other?

🔮 Which paradigms will a classifier confuse with each other? Write it down.

### Step 2 — Embed every distance, then classify (≈5 min)

Five MDS dimensions per distance, concatenated into one feature vector per cohort:

```python
K = 5
emb = {d: classical_mds(lib[d].astype(float), K) for d in DISTANCES}

def features(names):
    X = np.hstack([emb[d] for d in names])
    return X[:-1], X[-1:]                           # the runs, the observed cohort

cv = StratifiedKFold(5, shuffle=True, random_state=0)
logreg = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
forest = RandomForestClassifier(n_estimators=300, random_state=0)

Xr, Xo = features(DISTANCES)
for name, clf in [("logistic regression", logreg), ("random forest", forest)]:
    print(name, cross_val_score(clf, Xr, y, cv=cv).mean().round(2))
```

With five equally common paradigms, what would guessing give?

### Step 3 — The confusion matrix (≈4 min)

```python
pred = cross_val_predict(forest, Xr, y, cv=cv)
ConfusionMatrixDisplay.from_predictions(y, pred, labels=PARADIGMS, xticks_rotation=30);
```

Rows are the true paradigm, columns the prediction.

- Which paradigms are confused with which? Is it random, or in blocks?
- Why can't the data separate the ones that get confused? (What does `fitness_cost`
  act on? Is that in the data?)
- The paper found that Quiescent left a clear mark and smoking-addicted drivers
  barely any. Which of our paradigms play those parts?

### Step 4 — Negative controls (≈2 min)

```python
print("controls only:", cross_val_score(forest, features(CONTROLS)[0], y, cv=cv).mean().round(2))
```

This is what "no information" looks like. Compare it with Step 2.

### Step 5 — Is the observed cohort inside each paradigm's cloud? (≈3 min)

A classifier can't extrapolate. So before asking it about the data, check that the
data look like a run. For each paradigm: how far is the observed cohort from that
paradigm's runs, compared with how far its runs are from each other?

```python
rows = {}
for d in REAL:
    D = lib[d].astype(float)
    rows[d] = {}
    for p in PARADIGMS:
        i = np.where(y == p)[0]
        within = D[np.ix_(i, i)][np.triu_indices(len(i), 1)]
        with np.errstate(divide="ignore"):
            rows[d][p] = np.median(D[-1, i]) / np.median(within)
pd.DataFrame(rows).T.round(1)          # about 1 = like a typical run; >> 1 = outside
```

Which paradigms' clouds is the data outside? What does that say about them? (The
paper also dropped distances on which the data sat outside **every** model. What
would that mean?)

### Step 6 — Ask about the data (≈3 min)

🔮 Which paradigm will the classifiers pick for the observed cohort?

```python
for name, clf in [("logistic regression", logreg), ("random forest", forest)]:
    clf.fit(Xr, y)
    probs = pd.Series(clf.predict_proba(Xo)[0], index=clf.classes_)
    print(name); print(probs.round(2).to_string(), "\n")
```

How confident is each? Given Step 3, which part of the answer do you trust, and which
less?

### Stretch (any time left)

- **Which distance carries the signal?** Train on one distance at a time
  (`features([d])`). The paper did the same by leaving each distance out.
- **Training balance is a prior.** Keep only 30 of the `reservoir+immune` runs and
  refit. Does the verdict change? Does the confidence?
- **Summaries vs distances.** `data/selection_runs.csv` holds the same 750 runs as
  summary statistics (the old way). Does the distance library do better?

**You're done when** you can say which paradigm the classifiers pick, how sure they
are, and which paradigms these data can't tell apart.

📒 **Dossier §8:** the result, and which mechanisms these data can't separate.

---

## Practical 3 — Choosing is not estimating (12 min)

**Why.** P2 chose a mechanism. That says nothing yet about its parameters. The paper
ran 10,000 cohorts of its chosen paradigm, kept the 5% closest to the data, and
compared them with the prior: Session 4's rejection ABC.

**The data:** `data/qi_sweep.csv`, 1000 cohorts of `reservoir+immune` with
parameters drawn from the priors, and each run's distance to the observed cohort for
every distance function.

🔮 Which parameters will the data pin down, and which won't they?

```python
sweep = pd.read_csv("data/qi_sweep.csv")
PARAMS = ["clock_rate", "smoke_mutation_rate", "reservoir_fraction",
          "reservoir_division_rate", "immune_rate"]

def closest(sweep, names, q=0.05):
    """Sum of distances, each scaled by its 0.5-99.5% range; keep the closest q."""
    scaled = [sweep[d] / (sweep[d].quantile(0.995) - sweep[d].quantile(0.005))
              for d in names]
    total = sum(scaled)
    return sweep[total <= total.quantile(q)]

kept = closest(sweep, ["wasserstein"])
fig, axes = plt.subplots(1, 5, figsize=(16, 3))
for ax, p in zip(axes, PARAMS):
    bins = np.linspace(sweep[p].min(), sweep[p].max(), 16)
    ax.hist(sweep[p], bins, density=True, alpha=0.4, label="all runs (prior)")
    ax.hist(kept[p], bins, density=True, alpha=0.7, label="closest 5%")
    ax.set_title(p)
axes[0].legend()
pd.DataFrame({"prior": sweep[PARAMS].mean(), "closest 5%": kept[PARAMS].mean(),
              "sd": kept[PARAMS].std()}).round(3)
```

1. Which posteriors look like the prior? What does that mean (Session 4)?
2. Compare the smoking rate with your Session 4 fit of the base model (43). Why is it
   different now?
3. Now rank by all five real distances: `closest(sweep, REAL)`. What changes? What
   does that tell you about the choice of distance?

**You're done when** you can say which parameters these data pin down, and which
they don't, even though the mechanism they belong to was chosen.

📒 **Dossier §7:** add a line: estimating within the chosen mechanism.

---

## Practical 4 — Be the reviewer (20 min)

**Why.** Every study gets reviewed before it is published, and the questions a good
reviewer asks are the ones this course has taught. You review the study first; then
the class compares notes.

**Work** in groups. Your PGTA gives each group **two** of the eight dossier sections,
so that between you the class covers all eight.

| § | Section | Ask of the study |
|---|---|---|
| 1 | Question | Is it specific, mechanistic, decidable? |
| 2 | Why an ABM? | Would a simpler model, or one summary statistic, have done? |
| 3 | Abstraction | What is left out? Could any omission change the answer? |
| 4 | ODD | Could you rebuild it? Where would you have to guess? |
| 5 | Patterns and mechanisms | Is every addition forced by a pattern? Is anything circular? |
| 6 | Verification | How do we know the code does what the ODD says? |
| 7 | Fitting and identifiability | Can these data tell the hypotheses apart? Which parameters are known? |
| 8 | Competing explanations | What else could produce the same data? |

**Steps** (≈10 min writing)

For each of your two sections:

1. What did the study do? (One line.)
2. What is its weakest point? (One line.)
3. **One major concern**, written as a reviewer would: the concern, why it matters for
   the conclusion, and **the analysis that would settle it**.
4. Would that analysis change the conclusion? Possibly, probably not, or can't tell?

Then (≈10 min) each group reads out its strongest concern. The class sorts them by
session on the board, and checks which the paper (or its supplement) already answers.

**You're done when** you have one concern per section, each with an analysis that
would settle it.

📒 **Dossier §1:** now write the answer to the course question. What do the course's
results and the study support? How sure are you, and what would change your mind?

---

## Take-home capstone — a one-page model proposal

**Why.** Building the model is now the easy part. The hard parts are the decisions:
the question, what to leave out, how to check it, whether the data can answer it.
You've made each of those decisions once for the smoking model, in your dossier, and
reviewed someone else's today. Now make them for a question of your own.

**Work** alone or in pairs. **Design, don't code.** Choose a cancer question, or a new
question about the smoking airway. Each section below has the same number in your
dossier.

**1. Question.** One sentence. Specific, mechanistic, and decidable: what result
would answer it?

**2. Why an ABM?** Which item on the Session 1 checklist applies: individual
differences, space and local interaction, rare events or small numbers, history?
Would an equation model do? If yes, say so.

**3. Abstraction.** The agents; the environment; which levels you simulate and which
you summarise (gene, cell, clone, tissue, patient, cohort); what you deliberately
leave out, and why that's safe for this question.

**4. ODD outline.** Entities and state variables; space and time scales (what one
tick and one site mean); the schedule; each submodel in one line; what you observe,
and how it matches how the data were measured.

**5. Patterns and mechanisms.** Two or three observed patterns, at different levels,
that the model must reproduce. The simplest base model. Each added mechanism, and the
pattern that justifies it.

**6. Verification plan.** How you would check AI-written code against your ODD: two
tests (extreme parameters, a known result, an invariant), and whether you'd dock it
against a second implementation.

**7. Fitting and identifiability.** Which parameters you'd fit and to what summaries
or distances; the recovery test you'd run first; which parameters you suspect the
data can't separate, and what measurement would fix that.

**8. Competing explanations.** The alternative mechanisms, and the data that would
tell them apart. How would you choose between them?

**Before you hand it in,** read it as a reviewer would, with today's P4 table.

---

## After the course

- 📒 Finish your dossier: §1 (the answer), §7, §8 and the prediction log. Read it
  through once. It is a complete account of one agent-based model, from question to
  comparison.
- Keep your capstone. It is a project plan you can start on.
