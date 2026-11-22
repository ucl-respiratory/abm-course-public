# Session 2 — Specifying ABMs: ODD, auditing AI code, and find-the-bug

**Agent-Based Modelling for Cancer** · UCL Computational Cancer MSc · Session 2 of 5
NetLogo Web for the first two practicals; **Python (Mesa 3.3) for the last one**, so
install Python before this session (see the top-level README).

---

## The big idea

An AI will write your model in seconds. It will run, it will look plausible, and it
may be wrong. One vague prompt gives you three different models. The defence is a
**specification** precise enough to check code against. The standard one for ABMs is
the **ODD protocol**. This week you write one, use one to audit code you didn't
write, and rebuild a model in Python from its ODD alone.

## What you will do

1. **P1:** write an ODD for the Session 1 tumour model, then see whether a neighbour
   could rebuild it from your ODD alone.
2. **P2:** find the bugs in six versions of a clonal-competition model, each "written
   by an AI" from the same ODD.
3. **P3:** get an AI to write that model in Python from the ODD, audit it, and check
   it against NetLogo by comparing output distributions (docking).

> **Looking ahead:** the Python clonal-competition model is the tissue that Session 3
> turns into a smoker's airway.

## How to run

- **NetLogo (P1, P2):** go to https://www.netlogoweb.org/launch, click **"Upload a
  Model"**, and choose the `.nlogo` file.
- **Python (P3):** from this folder, `python models/docking.py --model
  models/my_model.py`. Without a model of your own, `python models/docking.py`
  checks the reference model.

## What's in this folder

| File | What it is | Used in |
|------|-----------|---------|
| `student-guide.md` | The practical tasks, step by step | All |
| `odd-template.md` | ODD template to fill in | P1 |
| `models/1-tumour-growth.nlogo` | The Session 1 tumour model | P1 |
| `odd/clonal-competition-odd.md` | Reference ODD for the clonal-competition model | P2, P3 |
| `models/2-clonal-competition.nlogo` | The clonal-competition model (lecture demo) | T3 |
| `models/find-the-bug/variant-1…6.nlogo` | Six "AI-written" versions to audit | P2 |
| `odd/ai-prompt-template.md` | The prompt for P3 | P3 |
| `models/clonal_competition.py` | Reference Mesa version (fallback) | P3 |
| `models/docking.py` | Compares a Mesa model with the NetLogo ensemble | P3 |
| `data/netlogo_clonal_ensemble.csv` | 100 pre-computed NetLogo runs per condition | P3 |
| `models/poorly_specified_models/*.nlogox` | Three AI models from a one-line prompt (lecture demo; NetLogo 7 desktop) | T1 |

## The ODD protocol in one paragraph

**ODD** = **O**verview, **D**esign concepts, **D**etails (Grimm et al. 2006, 2010,
2020). *Overview*: purpose and patterns, entities and state variables, process and
schedule. *Design concepts*: emergence, stochasticity, interaction, observation and
others. *Details*: initialisation, input data, submodels. Written well, it is both
the best prompt you can give an AI and the checklist for auditing what comes back.

## Homework

Fill in sections 4.1 and 6 of `model-dossier.md` (top of the repo), and read the
docstring of `session-3-microenvironment/smoking_model.py`.
