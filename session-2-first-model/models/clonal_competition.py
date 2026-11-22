"""
Session 2 - Clonal competition in a full tissue (Mesa 3.x)
==========================================================
Computational Cancer MSc - Agent-Based Modelling

REFERENCE implementation of the model specified in
`odd/clonal-competition-odd.md`. It is a re-implementation of
`models/2-clonal-competition.nlogo` written from the ODD alone, and it is the
fallback for Block P3 (students generate their own from the ODD with an AI
assistant, audit it, and dock it against NetLogo with `docking.py`).

Every rule below is tagged with the ODD section it implements. That is the
habit to copy: each part of the specification should map to identifiable
code, and each piece of code should map back to the specification.

Mesa 3.x notes: agents take only `model` in the constructor; scheduling is
`self.agents.shuffle_do("step")` (random order every tick, as in NetLogo's
`ask turtles`). If an AI gives you `mesa.time.RandomActivation`, that is the
removed 2.x API.
"""
import mesa


class Cell(mesa.Agent):
    """One epithelial cell. [ODD 2: state variables fitness, clone, age]"""

    def __init__(self, model, fitness=1.0, clone=0):
        super().__init__(model)
        self.fitness = fitness
        self.clone = clone
        self.age = 0

    def step(self):
        m = self.model
        self.age += 1
        # [ODD 7.1] DEATH first: a dead cell does nothing else this tick.
        if self.random.random() < m.death_probability:
            m.grid.remove_agent(self)
            self.remove()
            return
        # [ODD 7.2] DIVISION, probability scaled by fitness, only into an
        # EMPTY Moore neighbour (up to 8; fewer at the edge - the world does
        # NOT wrap).
        if self.random.random() < m.division_probability * self.fitness:
            empties = [pos for pos in m.grid.iter_neighborhood(
                           self.pos, moore=True, include_center=False)
                       if m.grid.is_cell_empty(pos)]
            if empties:
                # [ODD 7.2] the daughter inherits fitness and clone; age 0
                daughter = Cell(m, fitness=self.fitness, clone=self.clone)
                m.grid.place_agent(daughter, self.random.choice(empties))


class ClonalModel(mesa.Model):
    """[ODD 1-5] A 51 x 51 bounded (non-wrapping) tissue, one cell per site."""

    def __init__(self, initial_condition="one mutant", division_probability=0.3,
                 death_probability=0.05, mutant_advantage=0.5, size=51, seed=None):
        super().__init__(seed=seed)
        if initial_condition not in ("one mutant", "neutral mosaic"):
            raise ValueError(initial_condition)
        self.division_probability = division_probability
        self.death_probability = death_probability
        self.grid = mesa.space.SingleGrid(size, size, torus=False)   # [ODD 2] no wrapping

        # [ODD 5] Initialisation
        centre = (size // 2, size // 2)
        for i, pos in enumerate((x, y) for x in range(size) for y in range(size)):
            if initial_condition == "neutral mosaic":
                cell = Cell(self, clone=i)                 # every cell its own clone
            elif pos == centre:
                cell = Cell(self, fitness=1 + mutant_advantage, clone=-1)
            else:
                cell = Cell(self, clone=0)
            self.grid.place_agent(cell, pos)

        self.datacollector = mesa.DataCollector(model_reporters={
            "mutant_fraction": ClonalModel.mutant_fraction,
            "clones_remaining": lambda m: len({a.clone for a in m.agents}),
            "cells": lambda m: len(m.agents),
        })
        self.datacollector.collect(self)

    def mutant_fraction(self):
        n = len(self.agents)
        return sum(1 for a in self.agents if a.clone == -1) / n if n else 0.0

    def step(self):
        # [ODD 3] Schedule: every cell acts once per tick, in random order.
        self.agents.shuffle_do("step")
        self.datacollector.collect(self)


def run(ticks=200, **kwargs):
    model = ClonalModel(**kwargs)
    for _ in range(ticks):
        model.step()
    df = model.datacollector.get_model_vars_dataframe()
    df.index.name = "tick"
    return df.reset_index()


if __name__ == "__main__":
    print(run(ticks=50, seed=1).iloc[::10].to_string(index=False))
