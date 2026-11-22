# ODD — Selway-Clarke et al. (2025): lifetime somatic evolution in the airway

**Model:** Selway-Clarke H, …, Pennycuick A (2025). *Recovery of human upper
airway epithelium after smoking cessation is driven by a slow-cycling stem cell
population and immune surveillance.* bioRxiv 2025.08.26.672394.
**Code:** <https://github.com/hughselway/SmokingSomaticEvolutionModel>
(Julia 1.9 simulator in `ClonesModelling/FastSimulation/`; Python inference).

**Student version.** This is the model's specification only: how the model was used
and what it found are left out, because working those out is today's practical. The
course model (`smoking_model.py`) is a teaching-scale version of this one.

**Sources.** This ODD was written from the preprint main text and the public code
(read November 2026). It describes the spatial model, which is the one used for
all the inference. The paper's Supplementary Text and Table S3 were not available
when this was written. Parameter values are from the code's
`parameters/hypothesis_module_parameters.json`, where defaults equal the prior
means. Statements marked **[code]** come only from the code. Statements marked
**[gap]** are things neither source pins down.

*Later check (November 2026), against the revised manuscript's Supplementary
Text:* the protected-region radius (7.5 and the parameter table) was corrected. The
sampling description confirms there is no sequencing-sensitivity step. Other
**[code]** and **[gap]** items have not been checked against it.

---

## OVERVIEW

### 1. Purpose and patterns
**Purpose:** to decide which combination of four candidate mechanisms
(*hypotheses*) best explains how the airway basal-cell population is mutated by
smoking and recovers after quitting. Each combination is a *paradigm*. The model
is a means of model selection, not of prediction.

**Patterns** (single-cell-derived WGS of bronchial basal cells; Yoshida et al.
2020, Huang et al. 2022):
- P1. Mutational burden rises with age, and faster in smokers. The excess is
  mostly smoking signatures (SBS4, SBS92, DBS2, ID3).
- P2. In many ever-smokers the within-patient burden distribution is
  **bimodal**: some cells are near-normal, others are heavily mutated.
- P3. The near-normal fraction is **higher in ex-smokers** than in current
  smokers.
- P4. Phylogeny shape (branch-length distribution, J¹ tree balance) varies with
  smoking status (Yoshida cohort only).

### 2. Entities, state variables and scales
| Entity | State variable | Meaning |
|---|---|---|
| Basal stem cell (one per site) | mutation counts ×4 | driver/passenger × smoking/non-smoking signature; burden = the sum |
| | `fitness` f | sum of the fitness effects of its mutations |
| | `smoking_fitness` | fitness used while smoking (only if hypothesis **S** is on) |
| | mutation-rate multiplier M | scales mutation supply; inherited **[code]**; starting value **[gap]** (assumed 1) |
| | compartment | `main` or `protected` (fixed by site) |
| Quiescent gland (hypothesis **Q**) | mutation counts, fitness | one gland stands for k cells sharing one genotype |
| Site | protected?, has gland? | fixed at initialisation |
| Global | smoking (on/off), f̄ | f̄ = mean basal fitness under the current smoking state |

- **Space:** 40 × 40 lattice of basal sites, **toroidal** (no edges). Glands
  form a coarser sub-lattice beneath it.
- **Neighbourhood:** von Neumann (4 sites), plus the gland directly beneath, if
  there is one.
- **Time:** continuous, in **years** (Gillespie algorithm). A run goes from
  birth (age 0) to the patient's sampling age.
- **Run:** one simulated airway per patient. A **cohort** is one run for every
  patient in the dataset.

### 3. Process overview and scheduling
An event-driven (Gillespie) loop. At each step the next event's waiting time
is exponential with the total rate, and its type is drawn in proportion to these
rates (N = 1600 cells; λ = divisions per cell per year; r = symmetric-division
probability):

| Event | Total rate | Cell chosen | Effect |
|---|---|---|---|
| Asymmetric division | λ(1 − 2r)N | uniformly* | cell gains mutations (7.1); one daughter leaves the basal layer |
| Symmetric differentiation | λrN | ∝ 1 − tanh((fᵢ − f̄)/2)* | cell removed, site refilled (7.4) |
| Immune death (**I**) | μ × Σ burdens | ∝ burden | cell removed, site refilled (7.4) |
| Ambient gland division (**Q**) | ≈ a·k per gland | gland, uniformly | gland may fix new mutations (7.6) |

\* While smoking, cells in protected regions are chosen less often (7.5).

After each event the age is advanced and the smoking state is updated from the
patient's record. f̄ is updated incrementally, and recomputed exactly whenever
smoking switches on or off and every 10 years **[code]**. Population size is
constant: every removal is immediately followed by replacement.

## DESIGN CONCEPTS

### 4. Design concepts
- **Basic principles:** the single-progenitor model of airway homeostasis
  (Clayton 2007; Teixeira 2013). Each division is asymmetric or symmetric, and
  fitness biases a cell's fate.
- **Emergence:** burden distributions, bimodality, recovery after quitting,
  clone sizes and spatial patches, phylogeny shape. No rule mentions any of them.
- **Fitness:** not an objective. It is a fate bias: fitter cells differentiate
  less and win more replacement contests.
- **Sensing:** cells "know" only their own state and f̄. Replacement is local
  (neighbours only).
- **Interaction:** competition for vacated sites. Immune killing depends on
  each cell's own burden, with no cell–cell interaction.
- **Stochasticity:** event times and types, cell choice, mutation numbers
  (Poisson), fitness effects, gland fixation.
- **Collectives:** clones; protected regions; glands.
- **Observation:** see 6.2.

## DETAILS

### 5. Initialisation
For each patient: 1600 basal cells, every one with no mutations, fitness 0 and
M = 1 (assumed, see above). Protected regions and glands are placed
deterministically on regular grids (7.5, 7.6), and the same layout is used for
every patient in a run.

### 6. Input data and observation
**6.1 Input.** Per patient: smoking start age, stop age (if any), sampling age,
and number of sequenced cells. Smoking is on/off; dose is not modelled.

**6.2 Observation.** At the sampling age, draw a random subsample of as many
cells as were sequenced from that patient. For each cell, record the total burden
and the smoking-signature burden. Reconstruct the subsample's phylogeny from
shared mutations. The paper describes no sequencing-sensitivity or
false-negative step **[gap]**.

### 7. Submodels
Notation: subscripts ns/s = not smoking/smoking.

**7.1 Mutation on division.** The dividing cell gains
Poisson(M·m_ns/λ_ns) non-smoking-signature mutations. While smoking it gains
**also** Poisson(M·(m_s/λ_s − m_ns/λ_ns)) smoking-signature mutations, where
m_s = m_ns(1 + a_m) and λ_s = λ_ns(1 + a_λ). Smoking therefore raises both the
mutations per division and the number of divisions. Every new mutation also adds
Exp(1)/κ to M **[code]**.

**7.2 Fitness effect of a mutation.** With probability p_fc = 0.1 **[code]** a
mutation changes fitness. If it does, it is beneficial (a "driver") with
probability p_d and deleterious otherwise. The size is Exp(scale σ) either way.
p_d is derived from the fraction of the genome in known driver genes
(`get_mutation_driver_probability` **[code]**). Effects add to f.

**7.3 Turnover.** λ_ns = 33 divisions/yr. r = 1/(2λ_ns), which fixes basal-cell
turnover at 1 per cell per year in a non-smoker (Teixeira 2013). The same r is
used while smoking, so turnover rises with λ_s.

**7.4 Replacement.** When a cell is removed, each von Neumann neighbour j has
weight 1 + tanh((f_j − f̄)/2). With **Q**, a gland under the site also competes
(7.6). The winner divides symmetrically: it gains new mutations (7.1), and its
daughter, which carries the same genotype, fills the vacated site.

**7.5 Protected (P).** Diamond-shaped regions (Manhattan radius R = 7, so 113
cells each) centred on a regular grid, with spacing chosen so that they cover a fraction `protected_fraction`
of sites. While smoking, the division rate and mutations per division in protected
cells are interpolated: x = x_ns + c_p(x_s − x_ns), with c_p = `protection_coefficient`.
Their differentiation and replacement weights are scaled by the same reduction.

**7.6 Quiescent (Q).** Glands sit beneath every s-th site in both directions,
s = ⌈1/√(q/k)⌉ (capped at 0.8 × 40), with q = `quiescent_fraction` and k =
`quiescent_gland_cell_count`. A gland competes only to refill the site directly
above it, with weight 4·d_q/λ_ns × (1 + tanh((f_g − f̄)/2)), where d_q =
`quiescent_divisions_per_year`. While smoking that weight is multiplied by
λ_s/λ_ns. Between replacements a gland has *ambient* divisions (rate a per
gland-cell). Each new mutation from an ambient division fixes in the gland with
the Moran fixation probability: 1/k if neutral, otherwise
e^{δ(k−1)}(e^δ − 1)/(e^{δk} − 1) for effect δ (Ewens 1979). Glands are not
targeted by immune death **[code]**. A variant, *quiescent-protected*, scales
smoking's effect on glands by its own coefficient. It is in the 24-paradigm
identifiability set but not in the main figures.

**7.7 Immune response (I).** Each basal cell dies at rate μ × burden. μ_ns =
`immune_death_rate`, and μ_s = μ_ns × `smoking_immune_coeff`, so smoking
suppresses killing.

**7.8 Smoking-addicted drivers (S).** While smoking, every beneficial effect
(acquired at any time) counts (1 + a_d) times. The factor is scaled by c_p in
protected regions. Cells carry two fitness values, and the one used switches
with smoking status.

### Parameters (prior mean ± sd; defaults = prior means)
| Name | Module | Prior | Meaning |
|---|---|---|---|
| `non_smoking_mutations_per_year` m_ns | base | 25 ± 20 (log) | clock-like mutations / cell / yr |
| `smoking_mutation_rate_augmentation` a_m | base | 3 ± 2 (log) | m_s = m_ns(1 + a_m) |
| `non_smoking_divisions_per_year` λ_ns | base | 33 ± 15 (log) | divisions / cell / yr |
| `smoking_division_rate_augmentation` a_λ | base | 0.8 ± 0.4 (log) | λ_s = λ_ns(1 + a_λ) |
| `fitness_change_scale` σ | base | {0, 0.05, 0.1} w.p. {½, ¼, ¼} | size of fitness effects (0 = neutral) |
| `mutation_rate_multiplier_shape` κ | base | 800 ± 200 (log) | drift of M per mutation |
| `quiescent_fraction` q | Q | 0.10 ± 0.08 (logit) | quiescent cells / basal cells |
| `quiescent_divisions_per_year` d_q | Q | 4 ± 3.5 (log) | gland replacement rate |
| `ambient_quiescent_divisions_per_year` a | Q | 16.5 ± 16.5 (log) | within-gland divisions |
| `quiescent_gland_cell_count` k | Q | {1, 5, 30} equiprobable | cells per gland |
| `protected_fraction` | P | 0.25 ± 0.2 (logit) | fraction of sites protected |
| `protection_coefficient` c_p | P | 0.5 ± 0.4 (logit) | fraction of smoking effect felt |
| `protected_region_radius` R | P | fixed at 7 (5 and 9 in a robustness check) | region size; the code's file lists {4, 5, 6, 7} |
| `immune_death_rate` μ_ns | I | 2.5e-4 ± 2.5e-4 (log) | deaths / cell / yr / mutation |
| `smoking_immune_coeff` | I | 0.005 ± 0.004 (log) | μ_s/μ_ns |
| `smoking_driver_fitness_augmentation` a_d | S | 3 ± 2 (log) | extra driver effect while smoking |
