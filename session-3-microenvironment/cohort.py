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
STATUS_COLOURS = {"never": "#2a9d8f", "current": "#e76f51", "ex": "#3d5a99"}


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
# The course's version of a mechanism, where it differs from the model's defaults.
# Session 3 (lecture and notebook) uses these; the hidden cohort and Session 5 use
# the model's defaults, in which the immune response is never switched off.
COURSE_SETTINGS = {
    # stronger, and switched off while smoking (smoking suppresses immunity)
    "immune": {"immune_rate": 0.10, "smoking_immune_coeff": 0.0},
}


def course_params(mechanisms, **params):
    """Parameters for these mechanisms: the course settings (COURSE_SETTINGS),
    then any params given, which win. Pass the result on to simulate_cohort or
    simulate_patient."""
    out = {}
    for m in mechanisms:
        out.update(COURSE_SETTINGS.get(m, {}))
    out.update(params)
    return out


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


# --------------------------------------------------------------------------
# Exploring a cohort, and the three patterns as pictures
# --------------------------------------------------------------------------
# Every function below takes a patients table and a cells table, so the SAME
# picture can be drawn for the real data and for a model's output. That is
# the point: compare like with like.
_INK, _MUTED, _RULE = "#2B2B2B", "#6B6F76", "#D5D7DB"
STATUS_LABELS = {"never": "never-smokers", "current": "current smokers",
                 "ex": "ex-smokers"}


def near_normal_limit(df):
    """The near-normal limit, in mutations per cell per year of age: the
    fastest 5% of never-smokers' cells (95th percentile). Defined from the
    cohort itself, so it is computed the same way for data and model."""
    return float(np.quantile(df.loc[df.smoking_status == "never", "rate"], 0.95))


def clock_rate_estimate(df):
    """Mutations per cell per year of age in never-smokers: what age alone gives."""
    never = df[df.smoking_status == "never"]
    return float((never.mutation_count / never.sample_age).mean())


def _ordered(table, status_col="smoking_status", age_col="sample_age"):
    """Sort never -> current -> ex, then by age."""
    key = table[status_col].map({s: i for i, s in enumerate(STATUS_ORDER)})
    return table.assign(_k=key).sort_values(["_k", age_col]).drop(columns="_k")


def patient_table(patients, cells):
    """One row per patient: smoking history plus a summary of their cells.

    Columns: status, age, years_smoked, years_since_quit, cells, mean_mutations,
    per_year (mean / age), extra_mutations (mean minus what age alone gives),
    spread (SD / mean of their cells), near_normal_share (blank for
    never-smokers, since the near-normal limit is defined from them)."""
    return _patient_frame(patients, cells).round(
        {"mean_mutations": 0, "per_year": 1, "extra_mutations": 0,
         "spread": 3, "near_normal_share": 2})


def _patient_frame(patients, cells):
    """patient_table without the rounding (used for the pattern measures)."""
    df = per_cell_table(patients, cells)
    df["near_normal"] = df["rate"] <= near_normal_limit(df)
    clock = clock_rate_estimate(df)
    t = df.groupby("patient_id").agg(
        status=("smoking_status", "first"), age=("sample_age", "first"),
        years_smoked=("smoking_years", "first"), quit_age=("quit_age", "first"),
        cells=("mutation_count", "size"), mean_mutations=("mutation_count", "mean"),
        sd=("mutation_count", "std"), near_normal_share=("near_normal", "mean"))
    t["years_since_quit"] = t["age"] - t["quit_age"]
    t["per_year"] = t["mean_mutations"] / t["age"]
    t["extra_mutations"] = t["mean_mutations"] - clock * t["age"]
    t["spread"] = t["sd"] / t["mean_mutations"]
    # the limit is defined from never-smokers, so their share says nothing
    t.loc[t.status == "never", "near_normal_share"] = np.nan
    t = _ordered(t.reset_index(), "status", "age").set_index("patient_id")
    cols = ["status", "age", "years_smoked", "years_since_quit", "cells",
            "mean_mutations", "per_year", "extra_mutations", "spread",
            "near_normal_share"]
    return t[cols]


# --------------------------------------------------------------------------
# Loss functions: one number per pattern, then how far the model is from the data
# --------------------------------------------------------------------------
# Each pattern picture is reduced to the number(s) that capture it, computed in
# exactly the same way for the data and for a model:
#   (a) correlation between years smoked and extra mutations, over smokers
#       (current and ex) in panel (a). Never-smokers all sit at (0, 0), which
#       would push every model's correlation towards 1. Not "the higher the
#       better": the model should match the data's value, and a model whose dots
#       lie on a perfect line (1.00) is too clean.
#   (b) the mean near-normal share of ex-smokers minus that of current smokers
#       (the gap between the two black lines in panel (b)).
#   (c) spread within a person (SD / mean of their cells), averaged over the
#       people in each group: never, current and ex. Three numbers for one
#       pattern. Never-smokers are the control: their spread is measurement noise.
MEASURES = [
    ("a_correlation", "(a)", "correlation: years smoked vs extra mutations"),
    ("b_ex_minus_current", "(b)", "near-normal share: ex minus current smokers"),
    ("c_spread_never", "(c)", "spread within a person: never-smokers"),
    ("c_spread_current", "(c)", "spread within a person: current smokers"),
    ("c_spread_ex", "(c)", "spread within a person: ex-smokers"),
]


def pattern_measures(patients, cells):
    """The numbers that capture patterns (a), (b) and (c), as a pandas Series
    (see MEASURES). Computed from observable quantities only."""
    t = _patient_frame(patients, cells)
    smokers = t[t.status != "never"]
    s = {"a_correlation": float(np.corrcoef(smokers.years_smoked,
                                            smokers.extra_mutations)[0, 1])}
    share = t.groupby("status").near_normal_share.mean()
    s["b_ex_minus_current"] = float(share["ex"] - share["current"])
    spread = t.groupby("status").spread.mean()
    for status in STATUS_ORDER:
        s[f"c_spread_{status}"] = float(spread[status])
    return pd.Series(s)


def pattern_losses(measures):
    """How far each model is from the data, one loss per pattern.

    `measures` is a DataFrame of pattern_measures with a "data" column and one
    column per model. Each measure's loss is its distance from the data as a
    fraction of the data's value, |model - data| / |data|: 0 is a perfect match,
    1 is "off by the whole size of the data's value". A pattern with several
    measures, like (c), gets the mean of their losses."""
    models = [c for c in measures.columns if c != "data"]
    each = measures[models].sub(measures["data"], axis=0).abs() \
        .div(measures["data"].abs(), axis=0)
    pattern = pd.Series({key: pat for key, pat, _ in MEASURES})
    return each.groupby(pattern.reindex(each.index)).mean()


def measures_table(measures):
    """pattern_measures with readable row labels, for printing."""
    labels = {key: f"{pat} {label}" for key, pat, label in MEASURES}
    return measures.rename(index=labels)


def _tidy(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(_MUTED)
    ax.tick_params(colors=_MUTED, labelcolor=_INK, labelsize=8)
    ax.grid(axis="y", color=_RULE, lw=0.6)
    ax.set_axisbelow(True)


def _status_legend(fig, y=1.0):
    import matplotlib.pyplot as plt
    handles = [plt.Line2D([], [], ls="", marker="o", ms=7,
                          color=STATUS_COLOURS[s], label=STATUS_LABELS[s])
               for s in STATUS_ORDER]
    fig.legend(handles=handles, loc="upper center", ncol=3, frameon=False,
               fontsize=9, bbox_to_anchor=(0.5, y))


def plot_histories(patients, ax=None):
    """Each patient's life as a line: thin from birth, thick while smoking,
    a dot at the age the cells were sampled (number of cells written beside it)."""
    import matplotlib.pyplot as plt
    if ax is None:
        _, ax = plt.subplots(figsize=(7, 0.17 * len(patients) + 1))
    pts = _ordered(patients).reset_index(drop=True)
    for i, pt in pts.iterrows():
        colour = STATUS_COLOURS[pt.smoking_status]
        ax.plot([0, pt.sample_age], [i, i], color=_RULE, lw=1.5,
                solid_capstyle="round")
        if pt.smoking_status != "never":
            stop = pt.sample_age if pd.isna(pt.quit_age) else pt.quit_age
            ax.plot([pt.start_age, stop], [i, i], color=colour, lw=4,
                    solid_capstyle="round")
        ax.plot(pt.sample_age, i, "o", ms=6, color=colour, mec="white", mew=1)
        ax.text(pt.sample_age + 1.5, i, f"{int(pt.n_cells)} cells", va="center",
                fontsize=6.5, color=_MUTED)
    ax.set_yticks(range(len(pts)), pts.patient_id, fontsize=6.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 92)
    ax.set_xlabel("age (years)   |   thick = smoking   ·   dot = cells sampled",
                  fontsize=9, color=_INK)
    _tidy(ax)
    ax.grid(False)
    _status_legend(ax.figure)
    return ax


def plot_cell_distributions(patients, cells, title=None):
    """Histogram of every cell's mutations per year of age, one panel per
    smoking status, with the near-normal limit marked."""
    import matplotlib.pyplot as plt
    df = per_cell_table(patients, cells)
    limit = near_normal_limit(df)
    bins = np.linspace(0, df["rate"].max() * 1.05, 45)
    fig, axes = plt.subplots(3, 1, figsize=(7, 5.2), sharex=True)
    for ax, status in zip(axes, STATUS_ORDER):
        g = df[df.smoking_status == status]
        ax.hist(g["rate"], bins=bins, color=STATUS_COLOURS[status],
                edgecolor="white", linewidth=0.8)
        ax.axvline(limit, color=_INK, ls="--", lw=1.2)
        ax.text(0.01, 0.9, f"{STATUS_LABELS[status]}\n{len(g)} cells, "
                f"{g.patient_id.nunique()} people", transform=ax.transAxes,
                ha="left", va="top", fontsize=9, color=_INK)
        ax.set_ylabel("cells", fontsize=9, color=_INK)
        _tidy(ax)
    axes[0].text(limit, axes[0].get_ylim()[1] * 0.95, "  near-normal limit",
                 fontsize=8, color=_INK, va="top")
    axes[-1].set_xlabel("mutations per cell, per year of age", fontsize=9,
                        color=_INK)
    if title:
        fig.suptitle(title, fontsize=11, color=_INK)
    fig.tight_layout()
    return fig


def _panel_a(ax, df, table):
    """(a) extra mutations (beyond age) against years smoked, one dot per person."""
    for status in STATUS_ORDER:
        g = table[table.status == status]
        ax.scatter(g.years_smoked, g.extra_mutations, s=34,
                   color=STATUS_COLOURS[status], edgecolor="white", linewidth=0.8,
                   zorder=3)
    ax.axhline(0, color=_MUTED, lw=0.8)
    ax.set_xlabel("years smoked", fontsize=9, color=_INK)
    ax.set_ylabel("extra mutations per cell\n(beyond what age gives)", fontsize=9,
                  color=_INK)


def _panel_b(ax, df, table, rng):
    """(b) each smoker's share of near-normal cells, current vs ex."""
    for x, status in enumerate(("current", "ex")):
        g = table[table.status == status].near_normal_share
        jitter = rng.uniform(-0.18, 0.18, len(g))
        ax.scatter(x + jitter, g, s=34, color=STATUS_COLOURS[status],
                   edgecolor="white", linewidth=0.8, zorder=3)
        ax.plot([x - 0.3, x + 0.3], [g.mean()] * 2, color=_INK, lw=2, zorder=4)
    ax.set_xticks([0, 1], ["current", "ex"])
    ax.set_xlim(-0.6, 1.6)
    ax.set_ylabel("share of a person's cells\nthat are near-normal", fontsize=9,
                  color=_INK)


def _panel_c(ax, df, table, rng):
    """(c) every cell of every person: one column per person."""
    limit = near_normal_limit(df)
    order = {pid: i for i, pid in enumerate(table.index)}
    x = df.patient_id.map(order) + rng.uniform(-0.25, 0.25, len(df))
    ax.scatter(x, df["rate"], s=6, alpha=0.6, linewidths=0,
               c=df.smoking_status.map(STATUS_COLOURS))
    ax.axhline(limit, color=_INK, ls="--", lw=1)
    statuses = table.status.tolist()
    for i in range(1, len(statuses)):
        if statuses[i] != statuses[i - 1]:
            ax.axvline(i - 0.5, color=_RULE, lw=1)
    ax.set_xticks([])
    ax.set_xlim(-1, len(table))
    ax.set_xlabel("one column per person (ordered by age within each group)",
                  fontsize=9, color=_INK)
    ax.set_ylabel("mutations per cell,\nper year of age", fontsize=9, color=_INK)


PATTERN_TITLES = {
    "a": "(a) more smoking, more mutations",
    "b": "(b) near-normal cells",
    "c": "(c) cells within one person vary",
}


def plot_pattern_pictures(patients, cohorts, seed=0, figsize=None):
    """The three patterns as pictures, one row per cohort.

    `cohorts` is a cells table, or a dict {name: cells table}, e.g.
    {"real data": observed, "base model": sim}. Rows share their axes, so a
    model can be compared with the data by eye. In (b) and (c) the dashed
    line / bar is computed from that row's own never-smokers."""
    import matplotlib.pyplot as plt
    if isinstance(cohorts, pd.DataFrame):
        cohorts = {"": cohorts}
    n = len(cohorts)
    fig, axes = plt.subplots(n, 3, figsize=figsize or (14, 3.2 * n + 0.6),
                             squeeze=False,
                             sharex="col", sharey="col",
                             gridspec_kw={"width_ratios": [1, 0.75, 2.1]})
    for r, (name, cells) in enumerate(cohorts.items()):
        rng = np.random.default_rng(seed)
        df = per_cell_table(patients, cells)
        table = patient_table(patients, cells)
        _panel_a(axes[r, 0], df, table)
        _panel_b(axes[r, 1], df, table, rng)
        _panel_c(axes[r, 2], df, table, rng)
        for ax in axes[r]:
            _tidy(ax)
        if name:
            label_x = -0.42 * 14 / fig.get_figwidth()    # clear of the y label
            axes[r, 0].annotate(name, xy=(label_x, 0.5), xycoords="axes fraction",
                                rotation=90, va="center", ha="center",
                                fontsize=12, fontweight="bold", color=_INK)
    for ax, key in zip(axes[0], "abc"):
        ax.set_title(PATTERN_TITLES[key], fontsize=10, color=_INK, loc="left")
    for ax in axes[:, 1]:
        ax.set_ylim(bottom=0)
    fig.tight_layout(rect=(0.02, 0, 1, 1 - 0.45 / fig.get_figheight()))
    _status_legend(fig)
    return fig


def plot_patient(patients, cells, patient_id):
    """Look at one person: their smoking history and every one of their cells."""
    import matplotlib.pyplot as plt
    df = per_cell_table(patients, cells)
    limit, clock = near_normal_limit(df), clock_rate_estimate(df)
    if patient_id not in set(df.patient_id):
        raise ValueError(f"no patient {patient_id!r}: IDs run "
                         f"{patients.patient_id.iloc[0]} to {patients.patient_id.iloc[-1]}")
    g = df[df.patient_id == patient_id]
    pt = patients.set_index("patient_id").loc[patient_id]
    colour = STATUS_COLOURS[pt.smoking_status]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 3.2),
                                   gridspec_kw={"width_ratios": [1, 1.4]})
    # life line
    ax1.plot([0, pt.sample_age], [0, 0], color=_RULE, lw=3, solid_capstyle="round")
    if pt.smoking_status != "never":
        stop = pt.sample_age if pd.isna(pt.quit_age) else pt.quit_age
        ax1.plot([pt.start_age, stop], [0, 0], color=colour, lw=8,
                 solid_capstyle="round")
        ax1.text((pt.start_age + stop) / 2, 0.25, f"smoked {pt.start_age:.0f}–{stop:.0f}",
                 ha="center", fontsize=9, color=_INK)
    ax1.plot(pt.sample_age, 0, "o", ms=11, color=colour, mec="white", mew=1.5)
    ax1.text(pt.sample_age, -0.3, f"sampled at {pt.sample_age:.0f}",
             ha="center", fontsize=9, color=_INK)
    ax1.set_xlim(-2, 92)
    ax1.set_ylim(-0.8, 0.8)
    ax1.set_yticks([])
    ax1.set_xlabel("age (years)", fontsize=9, color=_INK)
    _tidy(ax1)
    ax1.grid(False)
    ax1.spines["left"].set_visible(False)
    ax1.set_title(f"{patient_id}: {STATUS_LABELS[pt.smoking_status][:-1]}",
                  fontsize=10, color=_INK, loc="left")
    # cells
    top = max(g.mutation_count.max(), limit * pt.sample_age) * 1.08
    ax2.hist(g.mutation_count, bins=np.linspace(0, top, 50), color=colour,
             edgecolor="white", linewidth=0.8)
    ax2.set_xlim(0, top)
    ax2.axvline(clock * pt.sample_age, color=_MUTED, lw=1.5)
    ax2.axvline(limit * pt.sample_age, color=_INK, ls="--", lw=1.2)
    ymax = ax2.get_ylim()[1]
    ax2.text(clock * pt.sample_age, ymax * 0.97, "age alone  ", ha="right",
             va="top", fontsize=8, color=_MUTED)
    ax2.text(limit * pt.sample_age, ymax * 0.85, "  near-normal limit", ha="left",
             va="top", fontsize=8, color=_INK)
    near = (g.rate <= limit).mean()
    ax2.set_title(f"{len(g)} cells · mean {g.mutation_count.mean():.0f} · "
                  f"spread {g.mutation_count.std() / g.mutation_count.mean():.2f} · "
                  f"near-normal {near:.0%}", fontsize=10, color=_INK, loc="left")
    ax2.set_xlabel("mutations per cell", fontsize=9, color=_INK)
    ax2.set_ylabel("cells", fontsize=9, color=_INK)
    _tidy(ax2)
    fig.tight_layout()
    return fig


_DATA_INK, _BASE_GREY = "#361A54", "#8A8F98"
_MODEL_COLOURS = ["#993AFF", "#D9622B", "#009E8A", "#3A7BD5"]   # fixed order


def _model_colours(models):
    """Base model grey (the reference), then the fixed categorical order. With
    more models than colours, every non-base bar gets the first colour (never
    cycled): the axis labels say which bar is which."""
    others = [m for m in models if m != "base"]
    if len(others) > len(_MODEL_COLOURS):
        return [_BASE_GREY if m == "base" else _MODEL_COLOURS[0] for m in models]
    colours, k = [], 0
    for m in models:
        if m == "base":
            colours.append(_BASE_GREY)
        else:
            colours.append(_MODEL_COLOURS[k % len(_MODEL_COLOURS)])
            k += 1
    return colours


def _bars(ax, models, values, colours, title):
    ax.bar(range(len(models)), values, color=colours, width=0.6, zorder=3)
    ax.set_xlim(-0.7, max(len(models), 3) - 0.3)        # keep bars narrow
    ax.set_xticks(range(len(models)), models, rotation=30, ha="right")
    ax.set_title(title, fontsize=10, color=_INK)
    _tidy(ax)


def plot_patterns(measures):
    """Data against each model, one small panel per pattern measure.

    `measures` is a DataFrame of pattern_measures with a "data" column and one
    column per model (e.g. "base", "mine"). The dark dashed line in each panel
    is the data: a model matches when its bar reaches the line, no further."""
    import matplotlib.pyplot as plt
    models = [c for c in measures.columns if c != "data"]
    colours = _model_colours(models)
    fig, axes = plt.subplots(1, len(MEASURES), figsize=(3.0 * len(MEASURES), 3.5))
    for ax, (row, pat, label) in zip(axes, MEASURES):
        target = measures.loc[row, "data"]
        values = [measures.loc[row, m] for m in models]
        _bars(ax, models, values, colours, f"{pat} " + label.replace(": ", ":\n"))
        ax.axhline(target, color=_DATA_INK, ls="--", lw=2, label="real data", zorder=4)
        ax.set_ylim(0, max(values + [target]) * 1.25 or 1)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper right",
               frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0, 0.94, 1))
    return fig


def plot_losses(losses):
    """One panel per pattern: each model's loss. Lower is better; 0 = matches."""
    import matplotlib.pyplot as plt
    models = list(losses.columns)
    colours = _model_colours(models)
    width = max(3.4, 0.55 * len(models) + 1.2)
    if len(models) <= 6:                    # side by side
        fig, axes = plt.subplots(1, len(losses), figsize=(width * len(losses), 3.5),
                                 sharey=True)
    else:                                   # many models: one row per pattern
        fig, axes = plt.subplots(len(losses), 1, figsize=(width, 3.0 * len(losses)),
                                 sharey=True)
    titles = {"(a)": "(a) more smoking, more mutations",
              "(b)": "(b) near-normal cells after quitting",
              "(c)": "(c) cells within one person vary"}
    for ax, pat in zip(axes, losses.index):
        values = losses.loc[pat].tolist()
        _bars(ax, models, values, colours, titles.get(pat, pat))
        for x, v in enumerate(values):
            ax.text(x, v, f"{v:.2f}", ha="center", va="bottom", fontsize=8, color=_INK)
    for ax in (axes if len(models) > 6 else axes[:1]):
        ax.set_ylabel("loss: |model - data| / data\n(0 = matches the data)",
                      fontsize=9, color=_INK)
    axes[0].set_ylim(0, max(1.05, float(np.nanmax(losses.values)) * 1.15))
    fig.tight_layout()
    return fig


def plot_tissue(model, ax=None, title=None, vmax=None):
    """Picture of one simulated airway at the end of a run: each square is a
    site, coloured by the true mutation count of the cell on it (white = empty).
    Near-normal cells are marked with a white dot; reservoir stem cells (if
    the mechanism is on) with a black square outline; protected regions (if
    that mechanism is on) with a teal border."""
    import matplotlib.pyplot as plt
    ax = ax or plt.gca()
    w, h = model.grid.width, model.grid.height
    burden = np.full((h, w), np.nan)
    limit = model.p["clock_rate"] * model.age + 5 * model.p["smoke_mutation_rate"]
    for a in model.agents:
        x, y = a.pos
        burden[y, x] = a.burden
    cmap = plt.get_cmap("Oranges").copy()
    cmap.set_bad("white")
    im = ax.imshow(burden, cmap=cmap, vmin=0, vmax=vmax or np.nanmax(burden),
                   origin="lower")
    for a in model.agents:
        x, y = a.pos
        if a.burden <= limit:
            ax.plot(x, y, "o", ms=3.5, mfc="white", mec=_DATA_INK, mew=0.6)
        if a.reservoir:
            ax.add_patch(plt.Rectangle((x - 0.5, y - 0.5), 1, 1, fill=False,
                                       ec="black", lw=1.5))
    protected = getattr(model, "protected_sites", frozenset())
    for x, y in protected:                  # draw only the patches' outer edges
        for dx, dy, seg in [(-1, 0, ([x - .5, x - .5], [y - .5, y + .5])),
                            (1, 0, ([x + .5, x + .5], [y - .5, y + .5])),
                            (0, -1, ([x - .5, x + .5], [y - .5, y - .5])),
                            (0, 1, ([x - .5, x + .5], [y + .5, y + .5]))]:
            if (x + dx, y + dy) not in protected:
                ax.plot(*seg, color=STATUS_COLOURS["never"], lw=2.2,
                        solid_capstyle="round")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(title or f"near-normal share {model.near_normal_fraction():.2f}",
                 fontsize=10)
    return im


if __name__ == "__main__":
    patients, observed = load_cohort()
    print(summary_statistics(patients, observed).round(3).to_string())
    for mech in [(), ("reservoir",)]:
        sim = simulate_cohort(patients, mechanisms=mech, seed=1)
        print("\n", "+".join(mech) or "base")
        print(wasserstein_by_status(patients, observed, sim).round(1).to_string())
