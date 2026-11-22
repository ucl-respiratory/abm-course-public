"""
Session 2 - Docking: does the Python model behave like the NetLogo model?
=========================================================================
Computational Cancer MSc - Agent-Based Modelling

"Docking" (Axtell et al. 1996) = checking that two independent
implementations of the same specification produce the same behaviour.
Because both models are stochastic we compare DISTRIBUTIONS of outputs over
many runs, never single runs ("reproducible in distribution, not in
realisation" - Session 1).

The NetLogo side is pre-computed (data/netlogo_clonal_ensemble.csv: 100 runs
of each initial condition, 200 ticks). This script runs the Python model the
same number of times and compares three outputs:

  * one mutant     - P(mutant still present at tick 200)
                     (theory for a Moran-like process: about s / (1 + s) = 0.33
                     for mutant-advantage s = 0.5)
  * neutral mosaic - number of clones remaining at tick 200
  * both           - number of cells (the tissue should stay ~full)

Usage:
    python docking.py                          # reference model, 30 runs
    python docking.py --runs 100
    python docking.py --model my_ai_model.py   # dock YOUR implementation
      (your file must define run(ticks=..., initial_condition=..., seed=...)
       returning a DataFrame with columns tick, mutant_fraction,
       clones_remaining, cells - like clonal_competition.run)
"""
import argparse
import importlib.util
from pathlib import Path

import pandas as pd
from scipy.stats import fisher_exact, mannwhitneyu

HERE = Path(__file__).resolve().parent
NETLOGO_CSV = HERE.parent / "data" / "netlogo_clonal_ensemble.csv"
TICKS = 200


def load_model(path):
    spec = importlib.util.spec_from_file_location("candidate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def python_ensemble(mod, runs):
    parts = []
    for condition in ("one mutant", "neutral mosaic"):
        for r in range(runs):
            df = mod.run(ticks=TICKS, initial_condition=condition, seed=1000 + r)
            df = df[df.tick % 10 == 0].assign(platform="python",
                                              condition=condition, run=r + 1)
            parts.append(df)
            print(f"\r{condition}: run {r + 1}/{runs}", end="", flush=True)
        print()
    return pd.concat(parts, ignore_index=True)


def compare(netlogo, python):
    nl = netlogo[netlogo.tick == TICKS]
    py = python[python.tick == TICKS]
    print(f"\nDocking report at tick {TICKS}\n" + "-" * 60)

    a, b = (d[d.condition == "one mutant"].mutant_fraction > 0 for d in (nl, py))
    p = fisher_exact([[a.sum(), (~a).sum()], [b.sum(), (~b).sum()]]).pvalue
    print(f"mutant survives        NetLogo {a.mean():.2f}   Python {b.mean():.2f}"
          f"   (Fisher p = {p:.2f})")

    for label, cond, col in [("clones remaining", "neutral mosaic", "clones_remaining"),
                             ("cells (one mutant)", "one mutant", "cells")]:
        x = nl.loc[nl.condition == cond, col]
        y = py.loc[py.condition == cond, col]
        p = mannwhitneyu(x, y).pvalue
        print(f"{label:22s} NetLogo {x.mean():7.1f} ± {x.std():5.1f}   "
              f"Python {y.mean():7.1f} ± {y.std():5.1f}   (Mann-Whitney p = {p:.2f})")
    print("-" * 60 + "\nSmall p-values (< 0.01) mean the two implementations "
          "differ: go back to the ODD and find out why.")


def plot(netlogo, python, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    both = pd.concat([netlogo, python])
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, cond, col in [(axes[0], "neutral mosaic", "clones_remaining"),
                          (axes[1], "one mutant", "mutant_fraction")]:
        for platform, colour in [("netlogo", "#457b9d"), ("python", "#e76f51")]:
            d = both[(both.condition == cond) & (both.platform == platform)]
            q = d.groupby("tick")[col].quantile([0.1, 0.5, 0.9]).unstack()
            ax.fill_between(q.index, q[0.1], q[0.9], color=colour, alpha=0.2)
            ax.plot(q.index, q[0.5], color=colour, label=platform)
        ax.set(title=cond, xlabel="tick", ylabel=col.replace("_", " "))
        ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    print(f"figure -> {path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=str(HERE / "clonal_competition.py"))
    ap.add_argument("--runs", type=int, default=30)
    args = ap.parse_args()
    netlogo = pd.read_csv(NETLOGO_CSV)
    python = python_ensemble(load_model(args.model), args.runs)
    compare(netlogo, python)
    plot(netlogo, python, HERE / "docking.png")
