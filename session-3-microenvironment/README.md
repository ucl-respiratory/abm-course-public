# Session 3 — How much complexity should a model have?

**ABM for Cancer · UCL Computational Cancer MSc · Session 3 of 5**

Python with Mesa 3.3 (set up as in the [top-level README](../README.md)). Start
Jupyter **in this folder**, open a new notebook, and follow
[`student-guide.md`](student-guide.md): all the code you need is there.

## The big idea

Last week's healthy tissue becomes a smoker's airway and meets data from 42 people.
It fails to reproduce one pattern. You add a mechanism to fix it, and have to
justify it: **a mechanism earns its place only if it explains a pattern the simpler
model can't.**

## What's in this folder

| File | What it is |
|------|-----------|
| `student-guide.md` | The practicals, step by step, with the code |
| `smoking_model.py` | The smoking model, with switchable mechanisms. Read its docstring |
| `cohort.py` | Helpers: load the cohort, simulate every patient, summary statistics |
| `data/synthetic_patients.csv`, `data/synthetic_cells.csv` | The synthetic cohort: 42 people, 301 sequenced cells |
| `tumour_oxygen_model.py`, `viz.py` | Lecture demo: a tumour with an oxygen field and a necrotic core |
| `example_output.png` | What a run of the oxygen demo looks like |

Sessions 4 and 5 import `smoking_model.py` and `cohort.py` from here, so keep this
folder next to theirs.
