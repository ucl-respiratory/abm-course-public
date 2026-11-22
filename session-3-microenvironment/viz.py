"""Plotting helpers for the Session-3 tumour/oxygen model."""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib


def snapshot(model, ax_ox=None, ax_state=None):
    """Draw the oxygen field and the cell-state map for a run-so-far model."""
    w, h = model.width, model.height
    state = np.full((w, h), np.nan)
    for a in model.agents:
        state[a.pos[0], a.pos[1]] = 0 if a.state == "alive" else 1
    occ = [a.pos for a in model.agents]
    if occ:
        xs = [p[0] for p in occ]; ys = [p[1] for p in occ]
        x0, x1 = max(0, min(xs)-3), min(w, max(xs)+4)
        y0, y1 = max(0, min(ys)-3), min(h, max(ys)+4)
    else:
        x0, y0, x1, y1 = 0, 0, w, h
    if ax_ox is not None:
        im = ax_ox.imshow(model.oxygen[x0:x1, y0:y1].T, origin="lower",
                          cmap="viridis", vmin=0, vmax=1)
        ax_ox.set_title("Oxygen field")
        plt.colorbar(im, ax=ax_ox, fraction=0.046)
    if ax_state is not None:
        cmap = matplotlib.colors.ListedColormap(["#2ca02c", "#4d4d4d"])
        ax_state.imshow(state[x0:x1, y0:y1].T, origin="lower",
                        cmap=cmap, vmin=0, vmax=1)
        ax_state.set_title("Living rim (green) + necrotic core (grey)")


def growth_curve(df, ax):
    ax.plot(df.index, df["living"], color="#2ca02c", label="living (viable rim)")
    ax.plot(df.index, df["necrotic"], color="#4d4d4d", label="necrotic (core)")
    ax.set_xlabel("time (ticks)"); ax.set_ylabel("cell count"); ax.legend()
