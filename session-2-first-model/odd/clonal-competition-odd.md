# ODD — Clonal competition in a full tissue

Reference specification for `models/2-clonal-competition.nlogo` (NetLogo) and
`models/clonal_competition.py` (Mesa). Uses the ODD structure of Grimm et al.
(2020). Use it in three ways in Session 2:

- **P2, find-the-bug:** audit each `models/find-the-bug/variant-*.nlogo`
  against this document, one numbered element at a time.
- **P3, AI implementation:** give this document, and nothing else, to an AI
  assistant and ask for a Mesa 3.3 implementation.
- **P3, docking:** compare your implementation with the NetLogo model using
  `models/docking.py`.

If two correct implementations of this document can disagree, the document
has a gap. Write the gap down.

---

## OVERVIEW

### 1. Purpose and patterns
**Purpose:** to show how clones compete for space in a tissue that is full
and turns over. Specifically: (a) under neutral drift, clones are lost by chance
until few remain; (b) a single cell with a division advantage sometimes, but not
always, founds a growing clone.

**Patterns the model should reproduce:**
- P1. The tissue stays almost full (cell count fluctuates just below the number
  of sites).
- P2. Neutral mosaic: the number of surviving clones falls steadily over time.
- P3. One mutant: the mutant lineage is often lost early by chance even though
  it is fitter. For a Moran-like process its long-run survival probability is
  about s/(1+s), where s is the advantage.

### 2. Entities, state variables and scales
| Entity | State variable | Type / range | Meaning |
|---|---|---|---|
| Cell | `fitness` | real ≥ 0 | multiplies division probability; 1 = normal |
| Cell | `clone` | integer | lineage label, inherited by daughters; −1 = the mutant lineage |
| Cell | `age` | integer ≥ 0 | ticks since the cell was born (recorded, not used by any rule) |
| Site (patch) | occupied? | 0 or 1 cell | **at most one cell per site** |

- **Space:** a square lattice of 51 × 51 sites. **The world does not wrap.** A
  site at an edge or corner has fewer neighbours (5 or 3).
- **Neighbourhood:** Moore, i.e. the 8 surrounding sites (fewer at edges).
- **Time:** discrete ticks. One tick is one round of cell decisions. No
  biological unit is implied.

### 3. Process overview and scheduling
Each tick, **every cell alive at the start of the tick** acts exactly once, in
a **new random order every tick**. Cells born during a tick do not act until
the next tick. When a cell acts it:

1. increments `age`;
2. applies the **death** submodel (7.1). If it dies it does nothing else;
3. applies the **division** submodel (7.2).

State changes take effect immediately (asynchronous updating): a site freed by
a death earlier in the tick can be filled later in the same tick.

## DESIGN CONCEPTS

### 4. Design concepts
- **Emergence:** clone sizes, clone loss and mutant takeover. No rule
  mentions clones competing.
- **Adaptation / objectives / learning / prediction / sensing:** none. Cells
  sense only whether neighbouring sites are empty.
- **Interaction:** indirect, through competition for empty sites.
- **Stochasticity:** death, the division attempt, the choice of empty
  neighbour and the update order are all random. The initial mosaic colours are
  random but have no effect on behaviour.
- **Collectives:** clones (sets of cells sharing a `clone` label).
- **Observation:** each tick, record the mutant fraction (cells with
  `clone = −1` divided by all cells), the number of distinct `clone` values
  still present, and the total number of cells.

## DETAILS

### 5. Initialisation
Every site holds exactly one cell with `age = 0` and `fitness = 1`. Then, by
`initial-condition`:
- **"neutral mosaic":** every cell gets its own unique `clone` label.
- **"one mutant":** every cell has `clone = 0`, except the cell at the centre
  site (0, 0), which has `clone = −1` and `fitness = 1 + mutant-advantage`.

### 6. Input data
None.

### 7. Submodels
**7.1 Death.** With probability `death-probability` the cell is removed and its
site becomes empty.

**7.2 Division.** With probability `division-probability × fitness` the cell
attempts to divide. If at least one neighbouring site is empty, choose one empty
neighbour uniformly at random and place a daughter there. The daughter inherits
the parent's `fitness` and `clone`, and has `age = 0`. If no neighbour is empty,
nothing happens. (This is contact inhibition.)

### Parameters
| Name | Default | Range | Meaning |
|---|---|---|---|
| `division-probability` | 0.3 | 0–1 | per-tick probability of a division attempt (before fitness scaling) |
| `death-probability` | 0.05 | 0–1 | per-tick probability of death |
| `mutant-advantage` | 0.5 | 0–2 | s: the mutant's fitness is 1 + s |
| `initial-condition` | "neutral mosaic" | "neutral mosaic" / "one mutant" | see 5 |
