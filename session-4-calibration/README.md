# Session 4 — Fitting a model to data, and learning from it

**ABM for Cancer · UCL Computational Cancer MSc · Session 4 of 5**

**Start here:** [`student-guide.md`](student-guide.md) (what each practical is
for). The practicals are in one notebook, `workshop.ipynb`:
[**open it in Colab**](https://colab.research.google.com/github/ucl-respiratory/abm-course-public/blob/main/session-4-calibration/workshop.ipynb),
nothing to install. Or start Jupyter **in this folder** and open it there.

Python (Mesa 3.3.x), plus scikit-learn for P5. Same environment as Session 3
(scikit-learn is already in the course environment and on Colab).

---

## The big idea

Last week every parameter of the smoking model was a guess. This week you fit two of
them, `clock_rate` and `smoke_mutation_rate`, to the synthetic cohort, and find out
what the fit can and cannot tell you.

An ABM has **no likelihood** you can write down, but you can **simulate** from it.
Approximate Bayesian Computation (ABC) uses exactly that:

> draw parameters from the prior → simulate → summarise → keep the runs whose
> summaries are close to the data → the kept parameters are the posterior.

Then three checks that matter as much as the fit:

1. **Recovery:** fit fake data made at values you chose. Do you get them back?
2. **Identifiability:** can the data pin each parameter down, or only a combination
   (a ridge)?
3. **Model check:** simulate from the fit and compare *everything* with the data.
   A fit always returns an answer, even for the wrong model.

Finally, a first look at next week's question, **which model made the data?**,
answered the way Selway-Clarke et al. (2025) did it: train a classifier on runs
from each model, check its accuracy on runs it hasn't seen, then ask it about the
data.

## Run the workshop

**On Colab** (recommended): [open `workshop.ipynb` in Colab](https://colab.research.google.com/github/ucl-respiratory/abm-course-public/blob/main/session-4-calibration/workshop.ipynb), do
**File → Save a copy in Drive**, then run the first cell. It installs Mesa and
fetches the course files (about 30 seconds).

**On your own Python**, from this folder:

```bash
jupyter notebook workshop.ipynb
```

The 2,000-cohort sweep is **pre-computed** (`data/smoking_sweep.csv`), so nothing
heavy runs on your laptop. A few cells simulate a handful of cohorts live (about 2 s
each). You won't write any algorithm code: every cell runs as given, and you
predict, change the values marked `# change me`, and interpret. The one open-ended
cell is `my_summary` in P1, which already works and invites your own idea.

## What's here

| File | What it is |
|------|-----------|
| `workshop.ipynb` | The practicals P1–P5 |
| `data/smoking_sweep.csv` | 2,000 simulated cohorts on a Latin hypercube over the two parameters |
| `data/model_choice_runs.csv` | 150 simulated cohorts from each of three models (A, B, C), as summaries, for P5 |
| `student-guide.md` | What each practical is for, and what to write in your dossier |

The model and cohort helpers are in `../session-3-microenvironment/`
(`smoking_model.py`, `cohort.py`).

## Model dossier

P1–P5 fill **§7 Inference and identifiability** of your dossier, and P4 updates
**§5**. Write your predictions in the prediction log before you run each 🔮 cell.
