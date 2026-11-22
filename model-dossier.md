# Model dossier: smoking and the airway

**Your running write-up of the course model.** You fill it in a bit at a time over
five weeks. By Session 5 it is a complete, honest account of one agent-based model:
what it is for, what it assumes, how it was checked, what the data say about it, and
what it still can't tell apart.

Its eight sections are the same as the eight sections of the **Session 5 capstone**,
where you propose a model for a question of your own. This dossier is your worked
example of every section.

Formative, no marks. Your PGTA may ask to see it at the start of a session.

**Read Part A before you write anything.** It says what we are modelling and why.
Every section after it refers back to it.

---

## Part A — What we are modelling, and why

### The biology

- The airways of the lung are lined by a thin layer of cells. **Basal cells** are the
  stem cells of that lining: they divide to replace cells that die, so the lining
  renews itself throughout life.
- Every time a cell lives through a year, it picks up a few **mutations** (changes
  to its DNA) from normal wear and tear. This is the "clock": mutation counts rise
  steadily with age.
- **Smoking adds many more.** Tobacco smoke is mutagenic, so a smoker's basal cells
  carry far more mutations than a never-smoker's of the same age. Smoke is also
  toxic: it kills cells, and cells with certain **driver** mutations survive it
  better, so their descendants (a **clone**) spread across the lining.
- **The surprise** (Yoshida et al. 2020, Nature): when single airway cells from
  ex-smokers were sequenced, a sizeable share looked **near-normal**, with mutation
  counts like a never-smoker's, about four times as often as in current smokers.
  The airway seems to recover after quitting.
- **The puzzle:** mutations can't be removed from a cell. Every cell alive after
  someone quits descends from cells that lived through the smoking years. So where
  do near-normal cells come from?

### The question

> **What process lets the airway lining recover after someone stops smoking?**

There are several possible answers, and they are different biology. Our model is a
way to test them against data.

### The data

We have a cohort of patients (synthetic, but laid out exactly like the real study).
For each person we know their smoking history, and for a handful of their basal
cells we know the mutation count:

| patient | smoking status | started | quit | age sampled | cells sequenced |
|---|---|---|---|---|---|
| P001 | never | | | 71 | 5 |
| P013 | current | 16 | | 60 | 8 |
| P027 | ex | 19 | 50 | 57 | 6 |

…and for each sequenced cell, one number: its mutation count (e.g. P001's first
cell has 1,396).

Notice what we **don't** have: which cells carry drivers, where the cells were in
the tissue, or any person sampled twice. A model can only be tested on what was
measured.

### Why a model, and why this kind

We can't watch someone's airway for 60 years. We can simulate it. Each possible
answer to the question becomes a set of rules for how cells behave. We run the rules
through each patient's own life (birth, start smoking, quit, biopsy), measure the
simulated cells the way the real cells were measured, and ask which rules reproduce
the data.

The model is **agent-based** because the data are about *individual cells* that
differ from each other, the process depends on *which neighbour fills a gap*, and the
interesting events (a protected cell, a spreading clone) are *rare and local*. An
equation for the average cell would average away exactly what the data show.
(Section 2 asks you to make this argument yourself.)

### The model, in one table

This is where the course ends up (`session-3-microenvironment/smoking_model.py`).
You build towards it in steps.

| | In the model | What it stands for |
|---|---|---|
| **Agent** | One basal cell | A stem cell of the airway lining |
| **Space** | A 20 × 20 grid, one cell per site, edges wrap | A small patch of lining (400 cells; a real airway has around a billion, so this is a sample) |
| **One tick** | One year | One year of the person's life |
| **One run** | Birth to the age sampled | One person |
| **Many runs** | One run per patient, each with their own history | The cohort |
| **What a cell knows** | Its mutation count; whether it has a driver | Its DNA damage; whether it resists smoke |
| **Each year, each cell** | Gains mutations (clock, plus smoking if smoking); may die (more often while smoking, unless it has a driver); may divide into an empty neighbouring site | Ageing, smoke damage, smoke toxicity, tissue repair |
| **Output** | Mutation counts of a few random cells at the sampling age, each mutation detected with probability 0.9 | Single-cell sequencing of a biopsy |

### What the model is *not*

It is not a lung, not a model of cancer, and not a model of every gene or cell type.
Its rates are illustrative guesses until Session 4 fits them. It is the smallest
model that can be compared with the data, which is the point.

### How it grows, and why each step

| Session | What you have | Why this step comes now |
|---|---|---|
| 1 | A question and a sketch on paper | Decide what matters before writing any rules |
| 2 | A **healthy airway patch** that renews itself: cells die, neighbours divide into the gap, clones drift (`clonal_competition.py`) | The smoking model is this tissue plus smoking. Get the healthy tissue right, and checked, first |
| 3 | The same patch **plus smoking, mutation counts, drivers and the sequencing step**; then **one extra mechanism** to explain recovery (`smoking_model.py`) | Now it can be compared with the data. When it fails, the failure says what's missing |
| 4 | The same model, **fitted** to the cohort | The rates were guesses; find which values the data support, and which they can't pin down |
| 5 | **Five versions** of the model (different mechanisms), compared | Decide which explanation of recovery the data favour, and how sure we can be |

---

## Part B — How to use this dossier

1. **Copy this file** somewhere of your own. Keep one copy for the whole course.
2. **Fill in only this week's sections.** The roadmap below says which. Most of it
   happens in the practicals; the rest is short homework.
3. **Don't delete earlier answers.** When you revise, label them `v1`, `v2` and add
   the new one underneath. The change log at the end asks why it changed.
4. **Short is good.** Bullets and tables are fine. Each section gives a length.
5. **Predict before you run anything,** in the prediction log at the end.

Each section has the same four parts:

- **Why this section exists:** what decision it records.
- **The model at this point:** what exists when you write it.
- **Write:** the prompts.
- **A good answer:** how to check yourself.

### Roadmap

| Section | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| 1. Question | **write** | | | | **answer it** |
| 2. Why an ABM? | **write** | | | | |
| 3. Abstraction | **write** | | **revise** | | |
| 4. ODD | | **4.1 healthy tissue** | **4.2 smoking, 4.3 mechanism** | | |
| 5. Patterns and mechanisms | | | **write** | **update** | |
| 6. Verification plan | | **write** | **add results** | | |
| 7. Fitting and identifiability | | | | **write** | |
| 8. Competing explanations | | | | | **write** |
| Change log, prediction log | ✓ | ✓ | ✓ | ✓ | ✓ |

---

## 1. Question

> **When:** Session 1, after the opening lecture. Answered in Session 5.
> **Length:** three short answers now; one paragraph in Session 5.

**Why this section exists.** A model is an answer to a question. If the question is
vague ("model smoking"), there is no way to decide what goes in the model or to know
when it has worked. A good modelling question names something you can **observe**,
admits **more than one explanation**, and could be **decided** by some data.

**The model at this point.** None. You have Part A.

**Write (v1, Session 1):**

- The question, in your own words, in one sentence:
  > 
- What would you measure in people to see the answer? (Look at the data in Part A.)
  > 
- Two different biological explanations of recovery that could both be true:
  > 

**A good answer:** your two explanations would lead to different rules for cells.
If they wouldn't, they aren't really different explanations.

**Write (Session 5): the answer.** What do the course's results support? How sure
are you, and what would change your mind?

> 

---

## 2. Why an ABM?

> **When:** Session 1, after "when to use an ABM".
> **Length:** the table and two sentences.

**Why this section exists.** An ABM is slow, has many parameters and has no formula
you can fit directly (Session 4). It is worth that price only if the question needs
individuals, space or rare events. If it doesn't, an equation model is better. This
section is where you justify the choice.

**The model at this point.** None yet. Judge the question and the data in Part A.

**Write.** Tick what matters **for this question and these data**, and say why:

| Reason to use an ABM | Applies? | Why, here |
|---|---|---|
| Individuals differ, and the data are about individuals | | |
| Space and local interaction matter | | |
| Small numbers or rare events matter | | |
| History of individuals matters | | |

An equation model would track the *average* mutation count over time. What would it
get wrong about the data?

> 

**A good answer** points at a specific feature of the data (for example, what the
spread of cell counts within one ex-smoker looks like), not at ABMs in general.

---

## 3. Abstraction

> **When:** Session 1 (the think-pair-share), revised in Session 3 (after "levels of
> organisation").
> **Length:** four bullets for v1; one table for v2.

**Why this section exists.** Every model is a deliberate caricature. The skill is
choosing what to keep, and the question decides that, not a wish for realism. This
section records what you kept, what you left out, and why, so a reader can judge
whether the omissions matter.

**The model at this point.** Session 1: none; you are designing it. Session 3: the
model in Part A's table exists, so you can compare your design with it.

**Write (v1, Session 1):**

- What is an agent, and why that and not something bigger or smaller (a gene, a
  clone, a whole airway)?
  > 
- What is the environment?
  > 
- What are you deliberately leaving out, and why can the question do without it?
  > 
- Where does randomness come in? Is it because we don't know the details, because
  the biology really is chancy, or something else?
  > 

**Write (v2, Session 3).** For each level, does the course model simulate it
(agents), summarise it (a number or rule) or let it emerge?

| Level | Simulated, summarised or emerges? | How, in `smoking_model.py` |
|---|---|---|
| Mutation / gene | | |
| Cell | | |
| Clone | | |
| Tissue patch | | |
| Person | | |
| Cohort | | |

Compare with v1. Which of your omissions did the course model also make? Which
things did it leave out that you kept?

> 

**A good answer** gives a reason for every omission that refers to the question.

---

## 4. ODD: the model's specification

> **When:** 4.1 after Session 2 (homework); 4.2 in Session 3, Practical 1; 4.3 in
> Session 3, Practical 2.
> **Length:** 4.1 about half a page; 4.2 and 4.3 list *changes only*.

**Why this section exists.** The ODD (Overview, Design concepts, Details) is the
model written precisely enough that someone, or an AI, could build it without
guessing, and that you can check any code against. Session 2 showed what happens
without one: a one-line prompt gave three different models. Here you write the
course model's ODD in three layers, one per step of its growth, each listing only
what is new.

### 4.1 Layer 1: the healthy airway patch (after Session 2)

**The model at this point.** The clonal-competition model from Session 2
(`session-2-first-model/odd/clonal-competition-odd.md` and
`models/clonal_competition.py`). It is a **healthy airway patch with no smoking**:
the grid is full of basal cells; each tick a cell may die, and a cell divides only
into an empty neighbouring site, so a death is replaced by a neighbour's daughter.
Each cell carries a clone label, so you can watch clones drift and, with a fitter
mutant, take over. It has no mutation counts, no smoking and no years: one tick is
"one round of decisions".

**Why it comes first.** The smoking model is this tissue plus smoking. If the basic
turnover were wrong, everything built on it would be too. That is why you checked it
twice in Session 2, against its ODD and against NetLogo.

**Write**, in your own words (don't copy the ODD out):

- What is an agent, what does it know, and what is a site?
  > 
- What happens in one tick, in order?
  > 
- Space: size, which neighbours count, what happens at the edges.
  > 
- What does this patch show that no rule states? (Hint: clones.)
  > 
- Gaps you found in the ODD during Session 2 (places where it didn't say):
  > 
- Your docking result: did the Python model agree with NetLogo? On which output?
  > 

### 4.2 Layer 2: adding smoking and sequencing (Session 3, Practical 1)

**The model at this point.** `smoking_model.py` with no extra mechanisms (the
"base model"). It is layer 1 turned into one person's airway: ticks become years,
the person may start and stop smoking, every cell counts its mutations, smoke adds
mutations and kills cells without drivers, and at the sampling age a few cells are
"sequenced" exactly as the real ones were.

**Why this layer.** Layer 1 can't be compared with the data: it has no mutations, no
smoking and no years. Layer 2 adds exactly what is needed to produce the same kind
of numbers the data contain, and nothing else.

**Write.** Read the docstring at the top of `smoking_model.py`. For each ODD
element, what changed from layer 1, and why was it needed for the question?

| ODD element | Layer 1 | Layer 2 | Why the change was needed |
|---|---|---|---|
| Purpose and patterns | | | |
| Entities and state variables | | | |
| Scales (tick, run, grid size, edges) | | | |
| Process and scheduling | | | |
| Stochasticity | | | |
| Observation | | | |
| Initialisation | | | |
| Input data (each patient's history) | | | |
| Submodels and parameters | | | |

### 4.3 Layer 3: your added mechanism (Session 3, Practical 2)

**The model at this point.** The base model plus **one** mechanism, chosen because
the base model failed a pattern in the data (section 5).

**Why this layer.** A mechanism should be added only to explain a pattern the
simpler model can't. This layer records what you added, which pattern it is meant to
explain, and what it cost.

**Write:**

- The mechanism, in one sentence of biology:
  > 
- The pattern it is meant to fix:
  > 
- The new or changed rules, precisely:
  > 
- Every new parameter, with its value and where the value came from:

  | Parameter | Value | Source (data, literature, guess) |
  |---|---|---|
  | | | |

**A good answer** for any layer could be handed to someone who has never seen the
code, and they would build the same model.

---

## 5. Patterns and mechanisms

> **When:** Session 3 (Practicals 1–3); updated in Session 4 (after the model
> check).
> **Length:** two tables and a few sentences.

**Why this section exists.** The patterns are the tests the model must pass, written
down *before* you look at whether it passes. When it fails one, the failure tells you
what is missing, and a mechanism earns its place only by fixing a failure. This
section records that reasoning, so a reader can see that each part of the model is
there for a reason.

**The model at this point.** Session 3: the base model (layer 2), then the base
model plus your mechanism (layer 3). Session 4: the base model with fitted rates.

**Write.** The patterns, from the data (Session 3 lecture):

| | Pattern in the data | Level (cell, person, cohort) | The number that measures it |
|---|---|---|---|
| (a) | | | |
| (b) | | | |
| (c) | | | |

The results. Write the number, then pass or fail:

| Number | Data | Base model | Your mechanism | Other groups' mechanisms |
|---|---|---|---|---|
| | | | | |
| | | | | |
| | | | | |

- Why does the base model fail where it fails? Answer in terms of cells, not code.
  > 
- Did your mechanism fix it? Did it break anything that passed before?
  > 
- What did it cost: how many new parameters, and which could you not sensibly set?
  > 
- Did more than one mechanism move the model the right way? Can patterns (a)–(c)
  tell them apart?
  > 

**Update (Session 4).** After fitting the base model's rates, does it still fail?
Is the problem the mechanism or the rates?

> 

**A good answer** explains each failure biologically ("every cell alive after
quitting lived through the smoking years, so…").

---

## 6. Verification plan

> **When:** after Session 2 (homework); results added in Session 3.
> **Length:** a table of four to six tests.

**Why this section exists.** Code that runs and looks plausible can still be wrong,
especially code an AI wrote. Verification asks: does the code do what the ODD says?
(Validation, whether the model matches the world, is section 5.) Writing the tests
*before* seeing the smoking model's code stops you from only testing what you expect
to work.

**The model at this point.** After Session 2: you know the healthy patch well and
have read the smoking model's description (its docstring), not its code. In Session
3: you can run it.

**Write.** Use the Session 2 toolkit: read against the spec, extreme parameters,
known results, invariants, trace one agent, compare distributions.

| Test | What it checks | What you expect, and why | What happened (Session 3) |
|---|---|---|---|
| e.g. a never-smoker, no mechanisms | the mutation clock and the sequencing step | | |
| | | | |
| | | | |
| | | | |

Which of these tests would catch a bug in your added mechanism (4.3)? If none would,
add one.

> 

**A good answer** has an expected result worked out from the ODD *before* running,
for every test.

---

## 7. Fitting and identifiability

> **When:** Session 4 (Practicals 1–4).
> **Length:** one table and four short answers.

**Why this section exists.** Every rate in the model so far was a guess. Fitting asks
which values are consistent with the data. Identifiability asks whether the data can
tell the values apart at all. A fit always returns an answer, even when the data
can't support it or the model is wrong, so this section records the checks as well as
the estimates.

**The model at this point.** The base model. Two rates are fitted: the clock
(`clock_rate`, mutations per cell per year) and the extra from smoking
(`smoke_mutation_rate`). Every Session 3 mechanism shares these two, so fitting
them doesn't favour any explanation of recovery.

**Write:**

- The numbers (summary statistics) you would fit on, and what each tells you about
  which rate:
  > 
- **Recovery check:** fake data at values you chose, then fitted. Did you get them
  back?

  | Rate | Value you chose | Value recovered (mean ± SD) |
  |---|---|---|
  | `clock_rate` | | |
  | `smoke_mutation_rate` | | |

- **Fit to the cohort:** estimates with uncertainty, and the tolerance used.
  > 
- **Identifiability:** which rates trade off against each other when you leave out
  the never-smokers, and why, in terms of the biology? What data break the trade-off?
  > 
- **Model check:** simulating from the fitted rates, what does the model still fail
  to reproduce? (Copy the conclusion into the Session 4 update of section 5.)
  > 

**A good answer** says what the data *can't* tell you, not only what they can.

---

## 8. Competing explanations

> **When:** Session 5 (Practical 1).
> **Length:** a list, a small table and three short answers.

**Why this section exists.** Section 5 showed that more than one mechanism can move
the model towards the data. Section 1 asked *which process* explains recovery. This
section asks whether the data can choose between the explanations, and how
confidently.

**The model at this point.** Five versions of the smoking model: the base model,
three with one Session 3 mechanism each, and one with two mechanisms combined. Each
was run many times with rates drawn from broad ranges.

**Write:**

- The five versions, one line of biology each:
  > 
- How well can a classifier tell them apart from simulated data?

  | | Accuracy |
  |---|---|
  | Chance | |
  | Negative controls only | |
  | Logistic regression | |
  | Random forest | |

- Which versions are confused with each other? Explain why using what the data do
  and don't measure (Part A).
  > 
- Which version does the classifier pick for the cohort, and how confident is it?
  > 
- What new measurement would separate the versions that can't be told apart now?
  > 

Now go back and write the **answer** in section 1.

**A good answer** treats "these two can't be told apart with these data" as a
result, not a failure.

---

## Change log

One row per session: what changed in the model or in your thinking, and why.

| Session | What changed | Why |
|---|---|---|
| 1 | | |
| 2 | | |
| 3 | | |
| 4 | | |
| 5 | | |

---

## Prediction log

Before each practical, write what you expect. Fill in the last column afterwards.

| Session | Practical | I predict… | What happened |
|---|---|---|---|
| 1 | P1 Ants | | |
| 1 | P2 Tumour | | |
| 2 | P1 ODD swap | | |
| 2 | P2 Find the bug | | |
| 2 | P3 Docking | | |
| 3 | P1 Base model vs cohort | | |
| 3 | P2 Your mechanism | | |
| 4 | P2 Fitting | | |
| 4 | P3 The ridge | | |
| 5 | P1 Choosing a mechanism | | |

---

## From dossier to capstone

In Session 5 you write a one-page proposal for a cancer question of your own, with
the same eight sections. Start with your own **Part A**: the biology, the question,
the data you would have, and the model in one table. Then, for each section, look at
what you wrote here and ask what the equivalent is for your question. The sections
students most often leave thin are **3 (what you leave out)** and **7
(identifiability)**. Your dossier shows you how to do both.
