"""
Cohort helpers: run the airway model for every patient in a table, and
compare simulated cells with observed cells.
=========================================================================
Computational Cancer MSc - Agent-Based Modelling - Sessions 3-5

Data format (both real and simulated data use exactly this format):

  patients table - one row per person
      patient_id, smoking_status ("never" / "current" / "ex"),
      start_age, quit_age (blank if not applicable), sample_age, n_cells

  cells table - one row per sequenced cell
      patient_id, cell_id, mutation_count

This is the reason we moved to Python: the model is driven by a data table
(each simulated person gets that patient's smoking history), and its output
is compared with data using the scientific Python stack.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import wasserstein_distance

from smoking_model import simulate_patient

DATA_DIR = Path(__file__).resolve().parent / "data"
STATUS_ORDER = ["never", "current", "ex"]
STATUS_COLOURS = {"never": "#2a9d8f", "current": "#e76f51", "ex": "#6c757d"}


# --------------------------------------------------------------------------
# Loading data
# --------------------------------------------------------------------------
def load_cohort(prefix="synthetic"):
    """Load <prefix>_patients.csv and <prefix>_cells.csv from data/."""
    patients = pd.read_csv(DATA_DIR / f"{prefix}_patients.csv")
    cells = pd.read_csv(DATA_DIR / f"{prefix}_cells.csv")
    return patients, cells


def _age_or_none(x):
    return None if pd.isna(x) else float(x)


# --------------------------------------------------------------------------
# Simulating a cohort
# --------------------------------------------------------------------------
def simulate_cohort(patients, mechanisms=(), seed=0, **params):
    """Simulate every patient once, with their own smoking history and the
    same number of sampled cells. Returns a cells table in the data format."""
    rng = np.random.default_rng(seed)
    rows = []
    for pt in patients.itertuples():
        counts, _ = simulate_patient(
            sample_age=int(pt.sample_age), n_cells=int(pt.n_cells),
            start_age=_age_or_none(pt.start_age),
            quit_age=_age_or_none(pt.quit_age),
            mechanisms=mechanisms, seed=int(rng.integers(2**31)), **params)
        rows += [(pt.patient_id, i, c) for i, c in enumerate(counts)]
    return pd.DataFrame(rows, columns=["patient_id", "cell_id", "mutation_count"])


# --------------------------------------------------------------------------
# Summarising a cohort (used identically on simulated and observed data)
# --------------------------------------------------------------------------
def per_cell_table(patients, cells):
    """Join cells to patients and add per-cell rate = mutations per year of age."""
    df = cells.merge(patients, on="patient_id")
    df["rate"] = df["mutation_count"] / df["sample_age"]
    df["smoking_years"] = np.where(
        df["smoking_status"] == "never", 0.0,
        df["quit_age"].fillna(df["sample_age"]) - df["start_age"])
    return df


def summary_statistics(patients, cells):
    """A small set of summary statistics of a cohort (a pandas Series).

    Every statistic is computed from observable quantities only, so it can be
    computed in the same way for real data and for simulations.
    """
    df = per_cell_table(patients, cells)
    pmean = df.groupby("patient_id").agg(
        burden=("mutation_count", "mean"), sd=("mutation_count", "std"),
        status=("smoking_status", "first"), age=("sample_age", "first"),
        years=("smoking_years", "first"))
    s = {}
    for status in STATUS_ORDER:
        g = pmean[pmean.status == status]
        s[f"{status}_rate"] = float((g.burden / g.age).mean())
        s[f"{status}_within_cv"] = float((g.sd / g.burden).mean())

    # "near-normal" cells: per-cell rate no higher than the 95th percentile
    # of never-smokers' cells. A purely data-defined threshold.
    threshold = np.quantile(df.loc[df.smoking_status == "never", "rate"], 0.95)
    for status in ("current", "ex"):
        r = df.loc[df.smoking_status == status, "rate"]
        s[f"{status}_near_normal"] = float((r <= threshold).mean())
    return pd.Series(s)


def wasserstein_by_status(patients, cells_a, cells_b):
    """1-Wasserstein (earth-mover) distance between two cohorts' per-cell
    mutation-rate distributions, separately for each smoking status."""
    a = per_cell_table(patients, cells_a)
    b = per_cell_table(patients, cells_b)
    return pd.Series({
        f"w_{st}": wasserstein_distance(a.loc[a.smoking_status == st, "rate"],
                                        b.loc[b.smoking_status == st, "rate"])
        for st in STATUS_ORDER})


# --------------------------------------------------------------------------
# Plotting
# --------------------------------------------------------------------------
def plot_burden_vs_age(patients, cells, ax=None, title=None):
    """Every sequenced cell as a dot: mutation count against sample age."""
    import matplotlib.pyplot as plt
    ax = ax or plt.gca()
    df = per_cell_table(patients, cells)
    for status in STATUS_ORDER:
        g = df[df.smoking_status == status]
        ax.scatter(g.sample_age, g.mutation_count, s=12, alpha=0.7,
                   color=STATUS_COLOURS[status], label=f"{status} smoker")
    ax.set_xlabel("age at sampling (years)")
    ax.set_ylabel("mutations per cell")
    ax.legend(frameon=False)
    if title:
        ax.set_title(title)
    return ax


def plot_observed_vs_simulated(patients, observed, simulated, titles=None):
    """Side-by-side burden-vs-age plots with shared axes."""
    import matplotlib.pyplot as plt
    sims = simulated if isinstance(simulated, (list, tuple)) else [simulated]
    titles = titles or ["observed"] + [f"simulated {i + 1}" for i in range(len(sims))]
    fig, axes = plt.subplots(1, 1 + len(sims), figsize=(5 * (1 + len(sims)), 4),
                             sharex=True, sharey=True)
    for ax, cells, t in zip(axes, [observed] + list(sims), titles):
        plot_burden_vs_age(patients, cells, ax=ax, title=t)
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    patients, observed = load_cohort()
    print(summary_statistics(patients, observed).round(3).to_string())
    for mech in [(), ("reservoir",)]:
        sim = simulate_cohort(patients, mechanisms=mech, seed=1)
        print("\n", "+".join(mech) or "base")
        print(wasserstein_by_status(patients, observed, sim).round(1).to_string())
