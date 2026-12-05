"""
Smoking, clones and recovery in the airway (Mesa 3.x)
======================================================
Computational Cancer MSc - Agent-Based Modelling - Sessions 3-5

The running model of the course. It extends the Session-2 clonal-competition
model (a full tissue that turns over) with smoking, mutation burden, and an
observation model, so that simulated patients can be compared with sequenced
cells from real (or synthetic) patients.

One tick = one year of a person's life. One run = one person's airway, from
birth (age 0) to the age at which their cells were sampled.

BASE MODEL (always on)
----------------------
* A full 2-D tissue of basal cells (one cell per site, wrapping edges).
* Each year every cell:
    1. MUTATES  - gains Poisson(clock_rate) "clock-like" mutations, plus
                  Poisson(smoke_mutation_rate) more if the person smokes.
    2. MAY DIE  - with probability death_rate; while smoking, non-driver
                  cells die smoke_toxicity times more often.
    3. MAY DIVIDE into an EMPTY neighbour (contact inhibition), with
                  probability division_rate. The daughter inherits the parent's
                  mutations. While smoking, a daughter may acquire a DRIVER
                  (probability driver_prob): driver cells resist smoke toxicity,
                  so driver clones expand while the person smokes.

OPTIONAL MECHANISMS (switch on with `mechanisms=`; the Session-3 candidates)
------------------------------------------------------------------------
* "fitness_cost" - driver cells divide less well when NOT smoking
                   (division_rate * (1 - fitness_cost)).
* "reservoir"    - a fraction of sites hold slow-cycling, protected stem cells.
                   They receive only `reservoir_exposure` of the smoking
                   mutations, are not killed by smoke, never die, and divide
                   rarely (reservoir_division_rate), producing ordinary
                   daughters that carry the reservoir's low mutation burden.
* "immune"       - immune surveillance: every non-reservoir cell is removed
                   each year with probability immune_rate * burden / 1000
                   (more mutations -> more neoantigens -> more visible).
                   While smoking, that probability is multiplied by
                   smoking_immune_coeff (default 1: smoking makes no
                   difference; 0: smoking switches surveillance off, as in
                   Selway-Clarke et al. 2025, where smoking suppresses it).
* "protected"    - protected regions: a few square patches of the tissue
                   (protected_fraction of the sites, in patches of
                   protected_patch_size x protected_patch_size) feel only
                   protected_exposure of smoking's effects: fewer smoking
                   mutations and less smoke toxicity. Protection belongs to
                   the SITE, not the cell: a daughter that lands outside a
                   patch is fully exposed from then on. Like a field, it makes
                   a cell's fate depend on where it sits.

OBSERVATION MODEL
-----------------
`sample_cells()` picks n cells at random at the sampling age and reports each
cell's mutation count as seen by sequencing: each true mutation is detected
with probability `detection_sensitivity`. Simulated and real data must pass
through the SAME observation model, or the comparison is meaningless.

All rates are ILLUSTRATIVE, chosen so the toy behaves sensibly; they are not
calibrated to any real dataset. (Session 4 is about calibrating them.)

Mesa 3.x notes: agents take only `model` in the constructor; scheduling is
`self.agents.shuffle_do("step")`; `self.rng` is the model's NumPy generator.
"""
import numpy as np
import mesa

MECHANISMS = ("fitness_cost", "reservoir", "immune", "protected")

DEFAULT_PARAMS = dict(
    # tissue turnover (per year)
    death_rate=0.10,
    division_rate=0.90,
    # mutation accumulation (mutations per cell per year)
    clock_rate=20.0,
    smoke_mutation_rate=60.0,
    # smoking selection
    smoke_toxicity=2.0,
    driver_prob=0.01,
    # mechanism: fitness_cost
    fitness_cost=0.5,
    # mechanism: reservoir
    reservoir_fraction=0.05,
    reservoir_exposure=0.05,
    reservoir_division_rate=0.20,
    # mechanism: immune
    immune_rate=0.05,
    smoking_immune_coeff=1.0,
    # mechanism: protected
    protected_fraction=0.10,
    protected_exposure=0.05,
    protected_patch_size=4,
    # observation model
    detection_sensitivity=0.9,
)


class BasalCell(mesa.Agent):
    """One airway basal cell. `burden` = number of somatic mutations it carries."""

    def __init__(self, model, burden=0, driver=False, reservoir=False):
        super().__init__(model)
        self.burden = burden
        self.driver = driver
        self.reservoir = reservoir

    # --- the yearly rules -------------------------------------------------
    def step(self):
        m = self.model
        p = m.p

        # RULE 1 - MUTATE (clock-like + smoking)
        smoke_rate = p["smoke_mutation_rate"] if m.smoking else 0.0
        if self.reservoir:
            smoke_rate *= p["reservoir_exposure"]
        sheltered = m.smoking and self.pos in m.protected_sites
        if sheltered:
            smoke_rate *= p["protected_exposure"]
        self.burden += int(m.rng.poisson(p["clock_rate"] + smoke_rate))

        # RULE 2 - DIE (reservoir stem cells are long-lived and protected)
        if not self.reservoir:
            death = p["death_rate"]
            if m.smoking and not self.driver:
                toxicity = p["smoke_toxicity"]
                if sheltered:
                    toxicity = 1.0 + (toxicity - 1.0) * p["protected_exposure"]
                death *= toxicity
            if "immune" in m.mechanisms:
                immune = p["immune_rate"] * self.burden / 1000.0
                if m.smoking:
                    immune *= p["smoking_immune_coeff"]
                death += immune
            if self.random.random() < death:
                m.grid.remove_agent(self)
                self.remove()
                return

        # RULE 3 - DIVIDE into an empty neighbour, if there is one
        if self.random.random() < self.division_probability():
            empties = [pos for pos in m.grid.iter_neighborhood(
                           self.pos, moore=True, include_center=False)
                       if m.grid.is_cell_empty(pos)]
            if empties:
                daughter = BasalCell(m, burden=self.burden, driver=self.driver)
                if m.smoking and not daughter.driver and \
                        self.random.random() < p["driver_prob"]:
                    daughter.driver = True
                m.grid.place_agent(daughter, self.random.choice(empties))

    def division_probability(self):
        p = self.model.p
        if self.reservoir:
            return p["reservoir_division_rate"]
        rate = p["division_rate"]
        if self.driver and "fitness_cost" in self.model.mechanisms \
                and not self.model.smoking:
            rate *= 1.0 - p["fitness_cost"]
        return rate


class AirwayModel(mesa.Model):
    """One person's airway from birth to sampling.

    start_age / quit_age: smoking runs over ages [start_age, quit_age).
    Use start_age=None for a never-smoker and quit_age=None for a current smoker.
    """

    def __init__(self, start_age=None, quit_age=None, width=20, height=20,
                 mechanisms=(), seed=None, **params):
        super().__init__(seed=seed)
        unknown = set(mechanisms) - set(MECHANISMS)
        if unknown:
            raise ValueError(f"unknown mechanism(s): {unknown}")
        bad = set(params) - set(DEFAULT_PARAMS)
        if bad:
            raise ValueError(f"unknown parameter(s): {bad}")
        self.p = {**DEFAULT_PARAMS, **params}
        self.mechanisms = frozenset(mechanisms)
        self.start_age = start_age
        self.quit_age = quit_age
        self.age = 0

        self.grid = mesa.space.SingleGrid(width, height, torus=True)
        self.protected_sites = (self._place_patches(width, height)
                                if "protected" in self.mechanisms else frozenset())
        for x in range(width):
            for y in range(height):
                is_res = ("reservoir" in self.mechanisms and
                          self.random.random() < self.p["reservoir_fraction"])
                self.grid.place_agent(BasalCell(self, reservoir=is_res), (x, y))

        self.datacollector = mesa.DataCollector(model_reporters={
            "age": "age",
            "smoking": "smoking",
            "cells": lambda m: len(m.agents),
            "driver_fraction": lambda m: m.fraction(lambda a: a.driver),
            "near_normal_fraction": lambda m: m.near_normal_fraction(),
            "mean_burden": lambda m: float(np.mean([a.burden for a in m.agents])),
        })

    def _place_patches(self, width, height):
        """Square patches at random, not overlapping, covering about
        protected_fraction of the sites. Returns the set of protected sites."""
        size = int(self.p["protected_patch_size"])
        n_patches = max(1, round(self.p["protected_fraction"] * width * height
                                 / size ** 2))
        sites = set()
        for _ in range(1000 * n_patches):
            if len(sites) >= n_patches * size ** 2:
                break
            x0, y0 = self.random.randrange(width), self.random.randrange(height)
            patch = {((x0 + dx) % width, (y0 + dy) % height)
                     for dx in range(size) for dy in range(size)}
            if not patch & sites:
                sites |= patch
        return frozenset(sites)

    # --- smoking history ---------------------------------------------------
    @property
    def smoking(self):
        if self.start_age is None or self.age < self.start_age:
            return False
        return self.quit_age is None or self.age < self.quit_age

    # --- yearly step ---------------------------------------------------------
    def step(self):
        self.datacollector.collect(self)
        self.agents.shuffle_do("step")
        self.age += 1

    def run_to(self, age):
        while self.age < age:
            self.step()
        self.datacollector.collect(self)
        return self

    # --- observables -------------------------------------------------------
    def fraction(self, predicate):
        n = len(self.agents)
        return sum(1 for a in self.agents if predicate(a)) / n if n else 0.0

    def near_normal_fraction(self, smoking_years_tolerance=5):
        """Fraction of cells whose burden is no more than ~N years of smoking
        above what clock-like mutation alone would give at this age."""
        limit = self.p["clock_rate"] * self.age + \
            smoking_years_tolerance * self.p["smoke_mutation_rate"]
        return self.fraction(lambda a: a.burden <= limit)

    def sample_cells(self, n):
        """OBSERVATION MODEL: sequence n random cells. Each true mutation is
        detected with probability detection_sensitivity."""
        cells = self.random.sample(list(self.agents), k=min(n, len(self.agents)))
        sens = self.p["detection_sensitivity"]
        return [int(self.rng.binomial(c.burden, sens)) for c in cells]


def simulate_patient(sample_age, n_cells, start_age=None, quit_age=None,
                     mechanisms=(), seed=None, **kwargs):
    """Simulate one person and return the observed mutation counts of n_cells
    sampled cells at sample_age (plus the model, for inspection)."""
    model = AirwayModel(start_age=start_age, quit_age=quit_age,
                        mechanisms=mechanisms, seed=seed, **kwargs)
    model.run_to(sample_age)
    return model.sample_cells(n_cells), model


if __name__ == "__main__":
    import time
    for mech in [(), ("fitness_cost",), ("reservoir",), ("immune",),
                 ("reservoir", "immune")]:
        t = time.time()
        counts, m = simulate_patient(70, 10, start_age=18, quit_age=50,
                                     mechanisms=mech, seed=1)
        print(f"{'+'.join(mech) or 'base':18s} ex-smoker at 70: "
              f"near-normal={m.near_normal_fraction():.2f} "
              f"drivers={m.fraction(lambda a: a.driver):.2f} "
              f"sampled={sorted(counts)}  ({time.time() - t:.1f}s)")
