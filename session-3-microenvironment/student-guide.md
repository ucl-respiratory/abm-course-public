# Session 3 — Student guide

**How much complexity should a model have?**

Python with Mesa 3.3. Start Jupyter **in this folder** (`session-3-microenvironment/`)
and open a **new notebook**. All the code you need is in this guide: copy each block
into a cell. Formative, no marks. A PGTA is circulating.

**Why today matters.** Last week you built a healthy airway tissue. Today it becomes
a smoker's airway and meets data from 42 people. It will fail. The question is what
to add to fix it, and how much. The rule you'll use: **a mechanism earns its place
only if it explains a pattern the simpler model can't.**

| | Practical | Time | What you come away with |
|---|---|---|---|
| P1 | Test the base model against the cohort | 25 min | Which patterns the model passes and fails, and why |
| P2 | Earn your mechanism | 30 min | One added mechanism, re-tested, with its cost in parameters |
| P3 | Complexity budget | 10 min | Where your mechanism sits among the class's |

**Predict before you run.** Write each 🔮 prediction in your dossier's prediction
log before running the cell.

---

## The model and the data, in brief

**The model** (`smoking_model.py`; read its docstring). A 20 × 20 patch of airway
lining; each site holds one basal cell. One tick is one year. One run is one person,
from birth to the age their cells were sampled. Each year, each cell:

1. **mutates:** gains about 20 "clock" mutations, plus about 60 more if the person
   smokes that year;
2. **may die:** 10% a year; smoke doubles that, unless the cell carries a driver;
3. **may divide** into an empty neighbouring site (90% a year). The daughter copies
   the parent's mutations. While smoking, a daughter sometimes gains a **driver**,
   which protects it from smoke.

At the sampling age, a few cells are "sequenced": each mutation is detected with
probability 0.9, as in the real data.

**The data** (`data/`). 42 patients (12 never, 14 current, 16 ex-smokers): start,
quit and sampling ages. 301 sequenced cells: a mutation count for each. The data
were made by a hidden model. Your job, over three sessions, is to work out what it
was.

**The three patterns** you test against all session:

- **(a)** Smokers' cells carry more mutations, more with longer smoking.
- **(b)** Ex-smokers have a subset of near-normal cells; current smokers have almost
  none.
- **(c)** Cells within one person vary a lot.

---

## Practical 1 — Test the base model against the cohort (25 min)

**Why.** Before adding anything, find out exactly where the simplest model fails. A
failed pattern isn't bad news: it tells you what is missing.

**🔮 Predict.** Which of (a), (b) and (c) will the base model pass?

### Step 1 — What changed since Session 2? (≈5 min)

Compare `smoking_model.py` with the clonal-competition ODD from last week
(`session-2-first-model/odd/clonal-competition-odd.md`). List every change: new
state variables, new rules, new parameters, a different world, a new observation
step.

📒 **Dossier 4.2.**

### Step 2 — Set up and sanity-check (≈5 min)

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from smoking_model import simulate_patient
from cohort import load_cohort, simulate_cohort, summary_statistics, plot_observed_vs_simulated

patients, observed = load_cohort()
patients.head()
```

🔮 A never-smoker gains 20 mutations per cell per year. How many will we *observe*
per year? Then check:

```python
counts, model = simulate_patient(sample_age=50, n_cells=10, seed=1)
print(np.mean(counts) / 50)
```

Why that number and not 20?

### Step 3 — Run every patient through the model (≈5 min)

Each simulated person gets that patient's own smoking history and the same number of
sequenced cells. One cohort takes about 2 seconds.

```python
sim = simulate_cohort(patients, seed=1)
plot_observed_vs_simulated(patients, observed, sim);
```

Look at the two plots side by side. What looks different?

### Step 4 — Test the patterns with numbers (≈10 min)

One run is an anecdote, so average over three:

```python
def test(mechanisms=(), seeds=(1, 2, 3), **params):
    """Simulate the cohort once per seed; return the mean summary statistics."""
    runs = [summary_statistics(patients, simulate_cohort(patients, mechanisms=mechanisms,
                                                         seed=s, **params))
            for s in seeds]
    return pd.DataFrame(runs).mean()

results = pd.DataFrame({"data": summary_statistics(patients, observed), "base": test()})
results.round(3)
```

What the rows mean (`never_`, `current_`, `ex_` are the three groups):

| Row | Meaning | Pattern |
|---|---|---|
| `*_rate` | Mutations per cell per year of age | (a) |
| `*_near_normal` | Share of a smoker's cells no faster than the fastest 5% of never-smokers' cells | (b) |
| `*_within_cv` | Spread of cells within one person (SD ÷ mean), averaged over people | (c) |

**Questions**

- Which patterns pass? Which fail, and by how much?
- Why can't this model make near-normal cells in ex-smokers? (Can a cell lose a
  mutation? Where do the cells alive after quitting come from?)
- Why are cells within one person so alike in the model?

📒 **Dossier 5:** fill in the base-model column of the pattern table.

**You're done when** you can say which patterns fail and give a reason for each.

**Debrief.** What would have to be true about the tissue for it to recover after
quitting?

---

## Practical 2 — Earn your mechanism (30 min)

**Why.** The base model fails. You'll add **one** mechanism and see whether it earns
its place: does it fix a failed pattern without breaking the others, and at what
cost?

Your group takes **one** mechanism (your PGTA will help groups spread out):

| Mechanism | The idea | New parameters (defaults) |
|---|---|---|
| `fitness_cost` | Drivers help under smoke but are a burden in clean air: after quitting, driver cells divide at half the rate | `fitness_cost` (0.5) |
| `reservoir` | A few sites hold slow-dividing stem cells, mostly shielded from smoke. They never die and occasionally divide, making ordinary low-mutation daughters | `reservoir_fraction` (0.05), `reservoir_exposure` (0.05), `reservoir_division_rate` (0.20) |
| `immune` | The immune system removes cells, more readily the more mutations they carry | `immune_rate` (0.05) |

**🔮 Predict.** Will your mechanism fix (b)? (c)? Will it break (a)?

### Step 1 — Write the ODD change (≈5 min)

In ODD terms: which state variables, rules and parameters does your mechanism add or
change? Read its code in `smoking_model.py` (search for its name).

📒 **Dossier 4.3.**

### Step 2 — Sanity check on one person (≈5 min)

Follow one ex-smoker (smoked from 18 to 50, sampled at 70) with and without your
mechanism. Replace `"reservoir"` with yours:

```python
for mech in [(), ("reservoir",)]:
    counts, m = simulate_patient(sample_age=70, n_cells=10, start_age=18, quit_age=50,
                                 mechanisms=mech, seed=1)
    print(mech or "base", "near-normal share of the whole tissue:",
          round(m.near_normal_fraction(), 2), "| sampled:", sorted(counts))
```

Does the mechanism do what you expected to this one person?

### Step 3 — Re-test the cohort (≈10 min)

```python
results["mine"] = test(mechanisms=("reservoir",))     # your mechanism here
results.round(3)
```

Does it fix (b)? (c)? Did (a) still pass?

**Optional: change a parameter.** For example
`test(mechanisms=("reservoir",), reservoir_fraction=0.10)`. Does more of your
mechanism close the gap? Is it plausible biologically?

### Step 4 — Count the price (≈5 min)

How many new parameters did you add? Which could you set from biology, and which
would you just have to guess?

📒 **Dossier 5:** your mechanism's column, and its price.

**Stretch: build your own.** Copy `smoking_model.py` to `my_smoking_model.py`, add
your mechanism, and run the cohort with it:

```python
import cohort, my_smoking_model
cohort.simulate_patient = my_smoking_model.simulate_patient   # use your model
results["own"] = test(mechanisms=("my_mechanism",))
```

(Add `"my_mechanism"` to `MECHANISMS` in your copy.) Then compare it with the
built-in version of the same idea.

**You're done when** you have a results column for your mechanism and can say, in
one line, what it fixed and what it cost.

---

## Practical 3 — Complexity budget (10 min, whole class)

Each group reports **in one line**: our mechanism; did it fix (b)? (c)? how many new
parameters?

Think about:

- Did more than one mechanism move the model the right way?
- Can patterns (a)–(c) tell the mechanisms apart?
- What new data would? (What could you measure that you don't have now?)

---

## After the session

📒 **Dossier:**

- **Section 5:** fill in the other groups' columns from P3.
- **Section 3:** revise your abstraction with the levels table (gene, cell, clone,
  patient, cohort: which does the model simulate, and which does it summarise?).
- **Section 6:** add what you learned today to your verification plan.
- **Prediction log:** today's predictions and outcomes.

Keep your group's mechanism and results. They are one of the competing explanations
in Session 5.

**Next week:** every parameter so far was a guess. You'll fit two of them to the
data and find out what the data can and can't pin down.
