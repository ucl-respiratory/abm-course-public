import matplotlib.pyplot as plt
import numpy as np
from clonal_competition import ClonalModel

model = ClonalModel(initial_condition="one mutant", seed=1)
for tick in range(500):
    model.step()

df = model.datacollector.get_model_vars_dataframe()
print(df.tail())

grid = np.zeros((51, 51))                         # 0 = empty site
for cell in model.agents:
    x, y = cell.pos
    grid[y, x] = 2 if cell.clone == -1 else 1     # 2 = mutant, 1 = normal

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
ax1.imshow(grid, origin="lower")
ax1.set_title("tissue at tick 500 (yellow = mutant)")
df["mutant_fraction"].plot(ax=ax2)
ax2.set(xlabel="tick", ylabel="mutant fraction")
plt.show()