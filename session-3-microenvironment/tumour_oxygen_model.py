"""
Session 3 - Tumour growth in an oxygen microenvironment (Mesa 3.x)
=================================================================
Computational Cancer MSc - Agent-Based Modelling

This is the SOLUTION module. In the workshop notebook you build this up
step by step; here is the finished, heavily-commented version.

The model rebuilds the Session-1/2 NetLogo tumour (divide / die / wait)
in Python, then adds an OXYGEN FIELD. Tissue is perfused with oxygen
everywhere by (implicit) microvasculature; living tumour cells consume it.
Where the tumour is dense enough that consumption outpaces resupply -- its
interior -- cells run out of oxygen and turn NECROTIC. Crucially, necrotic
cells do NOT disappear: dead cell material stays in place (that is what a
necrotic core physically is). So the tumour grows as a solid mass with a
living, dividing VIABLE RIM around a growing NECROTIC CORE -- the classic
Greenspan spheroid picture, here in 2-D.

Each cell has a STATE: "alive" or "necrotic". This one extra state variable
is what turns a messy, porous cluster into a clean solid tumour.

Mesa 3.x notes (many online tutorials still use the old 2.x API):
  * No `mesa.time` scheduler. We iterate agents with the AgentSet API:
    `self.agents.shuffle_do("step")`.
  * Agents get a `unique_id` automatically; the constructor takes only
    the model (Mesa >= 3.1).
"""
import numpy as np
import mesa


class TumourCell(mesa.Agent):
    """A single tumour cell. state is "alive" or "necrotic"."""

    def __init__(self, model):
        super().__init__(model)          # Mesa 3.x: pass only the model
        self.age = 0
        self.state = "alive"

    def step(self):
        # Necrotic cells are dead material: they occupy space but do nothing.
        if self.state == "necrotic":
            return

        x, y = self.pos
        local_oxygen = self.model.oxygen[x, y]

        # --- RULE 1: hypoxia -> necrosis ---------------------------------
        # If local oxygen is below threshold, the cell may become necrotic.
        # It STAYS on the grid (dead cell material forms the necrotic core).
        if local_oxygen < self.model.hypoxia_threshold:
            if self.random.random() < self.model.necrosis_prob:
                self.state = "necrotic"
                return

        # --- RULE 2: background (random) death ---------------------------
        # A living cell may die and be cleared (distinct from necrosis).
        if self.random.random() < self.model.death_prob:
            self.model.grid.remove_agent(self)
            self.remove()
            return

        # --- RULE 3: division into an empty neighbour --------------------
        # Needs a division roll, an empty neighbour (contact inhibition),
        # and enough local oxygen.
        if local_oxygen >= self.model.hypoxia_threshold:
            if self.random.random() < self.model.division_prob:
                empties = [c for c in self.model.grid.iter_neighborhood(
                               self.pos, moore=True, include_center=False)
                           if self.model.grid.is_cell_empty(c)]
                if empties:
                    new_pos = self.random.choice(empties)
                    daughter = TumourCell(self.model)
                    self.model.grid.place_agent(daughter, new_pos)
        self.age += 1


class TumourModel(mesa.Model):
    """Tumour growing on a grid with a diffusing, vascularised oxygen field."""

    def __init__(self, width=151, height=151, initial_cells=1,
                 division_prob=0.50, death_prob=0.005,
                 hypoxia_threshold=0.10, necrosis_prob=0.50,
                 oxygen_uptake=0.15, diffusion_rate=0.20,
                 vascular_supply=0.05, necrotic_uptake_frac=0.5, seed=None):
        super().__init__(seed=seed)
        self.width, self.height = width, height
        self.division_prob = division_prob
        self.death_prob = death_prob
        self.hypoxia_threshold = hypoxia_threshold
        self.necrosis_prob = necrosis_prob
        self.oxygen_uptake = oxygen_uptake
        self.diffusion_rate = diffusion_rate
        self.vascular_supply = vascular_supply
        self.necrotic_uptake_frac = necrotic_uptake_frac

        self.grid = mesa.space.SingleGrid(width, height, torus=False)
        self.oxygen = np.ones((width, height), dtype=float)

        cx, cy = width // 2, height // 2
        if initial_cells == 1:
            cell = TumourCell(self)
            self.grid.place_agent(cell, (cx, cy))
        else:
            # Seed a filled disc of living cells (radius set so its area ~=
            # initial_cells). Starting compact avoids the point-source growth
            # instability and gives a solid tumour with a clean necrotic core.
            r_seed = max(1, int(np.sqrt(initial_cells / np.pi)))
            placed = 0
            for dx in range(-r_seed, r_seed + 1):
                for dy in range(-r_seed, r_seed + 1):
                    if dx * dx + dy * dy <= r_seed * r_seed:
                        pos = (cx + dx, cy + dy)
                        if self.grid.is_cell_empty(pos):
                            cell = TumourCell(self)
                            self.grid.place_agent(cell, pos)
                            placed += 1
            self._n_seeded = placed

        self.datacollector = mesa.DataCollector(
            model_reporters={
                "cell_count": lambda m: len(m.agents),
                "living": lambda m: sum(1 for a in m.agents if a.state == "alive"),
                "necrotic": lambda m: sum(1 for a in m.agents if a.state == "necrotic"),
                "mean_oxygen": lambda m: float(m.oxygen.mean()),
            }
        )

    def _occupancy(self):
        """Two boolean arrays: (living cells, any tumour cell).

        Living cells consume oxygen. Any tumour cell (living OR necrotic)
        marks tissue that has NO functioning blood supply -- the tumour mass
        is avascular, so oxygen only reaches it by diffusion from outside.
        """
        living = np.zeros((self.width, self.height), dtype=bool)
        tumour = np.zeros((self.width, self.height), dtype=bool)
        for a in self.agents:
            x, y = a.pos
            tumour[x, y] = True
            if a.state == "alive":
                living[x, y] = True
        return living, tumour

    def diffuse_oxygen(self):
        """Diffusion + vascular resupply (healthy tissue only) - uptake.

        * Diffusion: 5-point Laplacian (oxygen spreads across the grid).
        * Vascular supply: oxygen relaxes toward 1 at rate `vascular_supply`
          ONLY in healthy tissue (grid cells with no tumour). The tumour mass
          is avascular -- it has out-grown its blood supply -- so it receives
          oxygen only by diffusion inward from the surrounding tissue.
        * Uptake: each LIVING cell removes `oxygen_uptake` locally (necrotic
          cells are dead and consume nothing).
        The consequence: the living rim consumes oxygen faster than it can
        diffuse to the centre, so the core is starved -> hypoxic -> necrotic.
        This is the diffusion-limited mechanism behind a necrotic core.
        """
        ox = self.oxygen
        living, tumour = self._occupancy()
        lap = (
            np.roll(ox, 1, 0) + np.roll(ox, -1, 0) +
            np.roll(ox, 1, 1) + np.roll(ox, -1, 1) - 4 * ox
        )
        ox += self.diffusion_rate * lap
        ox += self.vascular_supply * (1.0 - ox) * (~tumour)   # supply: healthy tissue only
        # Consumption: living cells at full rate; necrotic tissue at a reduced
        # rate (residual demand + it acts as a diffusion barrier). Together the
        # tumour mass is an oxygen sink, so oxygen only penetrates a rim-depth
        # inward -> the interior is permanently starved.
        ox -= self.oxygen_uptake * living
        ox -= self.oxygen_uptake * self.necrotic_uptake_frac * (tumour & ~living)
        np.clip(ox, 0.0, 1.0, out=ox)

    def step(self):
        for _ in range(5):
            self.diffuse_oxygen()
        self.datacollector.collect(self)
        self.agents.shuffle_do("step")   # Mesa 3.x AgentSet scheduling


def run_model(steps=150, **kwargs):
    """Convenience: run a model and return (model, dataframe)."""
    model = TumourModel(**kwargs)
    for _ in range(steps):
        model.step()
    return model, model.datacollector.get_model_vars_dataframe()


if __name__ == "__main__":
    m, df = run_model(steps=200, seed=42)
    print(df.tail())
