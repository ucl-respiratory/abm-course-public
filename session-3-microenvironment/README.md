# Session 3 — How much complexity should a model have?

**ABM for Cancer · UCL Computational Cancer MSc · Session 3 of 5**

**Start here:** [`student-guide.md`](student-guide.md) (how the session works, and
the reading list). The practicals are in one notebook, `workshop.ipynb`:
[**open it in Colab**](https://colab.research.google.com/github/ucl-respiratory/abm-course-public/blob/main/session-3-microenvironment/workshop.ipynb),
nothing to install. Or start Jupyter **in this folder** and open it there.

## The big idea

Last week's healthy tissue becomes a smoker's airway and meets data from 42 people.
It fails to reproduce some patterns. You add a mechanism to fix it, and have to
justify it: **a mechanism earns its place only if it explains a pattern the simpler
model can't.**

## What's in this folder

| File | What it is |
|------|-----------|
| `student-guide.md` | How the session works: pairs and groups, what you'll do, reading |
| `workshop.ipynb` | The practicals. Every cell is ready to run |
| `smoking_model.py` | The smoking model, with switchable mechanisms. Read its docstring |
| `cohort.py` | Helpers: load the cohort, simulate every patient, summary statistics, and the plots that explore the data and draw the three patterns (the same plots work on model output) |
| `data/synthetic_patients.csv`, `data/synthetic_cells.csv` | The synthetic cohort: 42 people, 1,622 sequenced cells (16–60 each) |
| `tumour_oxygen_model.py`, `viz.py` | Lecture demo: a tumour with an oxygen field and a necrotic core |
| `example_output.png` | What a run of the oxygen demo looks like |

Sessions 4 and 5 import `smoking_model.py` and `cohort.py` from here, so keep this
folder next to theirs.
