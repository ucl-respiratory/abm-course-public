# Session 5 — One real study, end to end

**ABM for Cancer · UCL Computational Cancer MSc · Session 5 of 5**

Python with scikit-learn; the same environment as Sessions 3 and 4. Start Jupyter
**in this folder**, open a new notebook, and follow
[`student-guide.md`](student-guide.md): all the code you need is there.

## The big idea

You take one published study, Selway-Clarke et al. (2025), round the whole modelling
cycle: why they built the model they did, how they chose between competing
hypotheses, what the evidence supports, and how you would review it. At each step
you do the same thing to our own smoking model.

## What's in this folder

| File | What it is | Used in |
|------|-----------|---------|
| `student-guide.md` | The practicals, step by step, with the code | All |
| `odd/selway-clarke-odd.md` | The paper's model, written as an ODD | P1 |
| `data/distance_library.npz` | Distances between 750 simulated cohorts and the observed one, for seven distance functions | P2 |
| `data/library_runs.csv` | Which mechanisms and parameters made each simulated cohort, in the same order | P2 |
| `data/selection_runs.csv`, `data/observed_features.csv` | Summary statistics of the same runs and of the observed cohort | P2 stretch |
| `data/qi_sweep.csv` | 1000 more cohorts of one mechanism set, with their parameters | P3 |

Nothing heavy runs on your laptop: every simulation is pre-computed.

Bring your model dossier. Practical 4 and the take-home model proposal use its eight
sections.
