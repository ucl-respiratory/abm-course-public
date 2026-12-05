# Session 3 — Student guide

**How much complexity should a model have?**

Last week you built a healthy airway tissue. Today it becomes a smoker's airway and
meets data from 42 people. It will fail. The question is what to add to fix it, and
how much. The rule you'll use: **a mechanism earns its place only if it explains a
pattern the simpler model can't.**

Formative, no marks. A PGTA is circulating.

## Before you arrive (25 min)

1. **Read** Grimm et al. (2005), the first paper in [Reading](#reading) below. It is
   five pages and it is today's method.
2. **Check you can open the notebook** (next section). You don't need to run it
   yet; just make sure it opens.

## Open the notebook

Everything happens in one notebook, `workshop.ipynb`. **You don't write any code
today**: every cell is ready to run. Where you change something, it is one word or
one number, marked ✏️.

**Option A — Google Colab (recommended, nothing to install).**
[**Open `workshop.ipynb` in Colab**](https://colab.research.google.com/github/ucl-respiratory/abm-course-public/blob/main/session-3-microenvironment/workshop.ipynb).
Then:

1. **File → Save a copy in Drive.** Otherwise your notes are lost when you close the
   tab.
2. Run the first cell (**Shift + Enter**). It installs Mesa and fetches the course
   files: about 30 seconds. If Colab warns that the notebook "was not authored by
   Google", click **Run anyway**.

Colab needs a Google account. If you don't have one or don't want one, work on your
partner's screen: you are in pairs anyway.

**Option B — your own Python** (if you set it up for Session 2). Start Jupyter **in
this folder** (`session-3-microenvironment/`) and open `workshop.ipynb`. The same
first cell works.

## How today works

| | Practical | Time | Who with | What you come away with |
|---|---|---|---|---|
| P1 | Meet the data, then test the base model against it | 30 min | **Pairs** | Where each pattern shows in the data; which the model passes and fails, and why |
| P2 | Earn your mechanism | 30 min | **Groups of 3–4** | One added mechanism, re-tested, with its cost in parameters |
| P3 | Complexity budget | 10 min | Whole class | Where your mechanism sits among the class's |

**Pairs (P1).** One **driver** runs the cells; one **navigator** reads the
instructions aloud, keeps time and writes notes. Swap at Step 3. The navigator's
job matters as much as the driver's: most of P1 is deciding what the output means.

**Groups (P2).** Two pairs join up. Your PGTA gives your group one mechanism. Roles:
**driver** (runs the cells), **recorder** (writes the ODD change and the cost),
**reporter** (gives your one-line result in P3), and in a group of four a
**sceptic** (asks "how do we know?" at every step). Swap roles from P1, so the
person who drove then doesn't drive now.

**Predict before you run.** Wherever you see 🔮, write your prediction in your
dossier's prediction log before running the cell.

## What you'll do

The notebook has all the steps. In brief:

**P1 — Meet the data, then test the base model (pairs).**

1. Meet the data: the 42 people's smoking histories, every cell's mutation count,
   one person at a time, and a table you can sort. Then find patterns (a)–(c) in
   three pictures.
2. Sanity check: why does a never-smoker gain about 18 *observed* mutations a year,
   not 20?
3. Run all 42 patients through the model and draw the same three pictures under the
   data's. What looks different?
4. Loss functions: turn each pattern into a number, computed the same way for the
   data and the model, then measure how far the model is from the data. Which
   patterns fail, by how much, and why?
5. Score three ideas from the lecture (protected regions, an immune response,
   both) with the same loss functions.

**P2 — Earn your mechanism (groups).**

1. Read your mechanism's card: the idea, the few lines of code that do it, and its
   new parameters.
2. Change one word to switch it on. Look at one ex-smoker's airway with and without
   it.
3. Re-test the whole cohort: the three pictures again, now with your mechanism's
   row, then its losses (`score`). Optional: turn one dial (a parameter) and re-test.
4. Pair your mechanism with another and score the pair. Does it beat both alone?
5. Count the price, and write your group's line on the board.

**P3 — Complexity budget (whole class).** Each reporter reads out their group's
line. Did more than one mechanism help? Can the patterns tell them apart? What data
would?

**Finished early?** The notebook ends with optional extras: try another group's
mechanism, the lecture's oxygen demo, and, for confident coders, building your own
mechanism.

## The three patterns

You test against these all session:

- **(a)** Smokers' cells carry more mutations, more with longer smoking.
- **(b)** Ex-smokers have a subset of near-normal cells; current smokers have almost
  none.
- **(c)** Cells within one person vary a lot.

## After the session

📒 **Dossier:**

- **Section 4.2** (the ODD changes, after the session) and **4.3** (your mechanism).
- **Section 5:** your columns, plus the other groups' columns from P3.
- **Section 3:** revise your abstraction with the levels table (gene, cell, clone,
  patient, cohort: which does the model simulate, and which does it summarise?).
- **Section 6:** add what you learned today to your verification plan.
- **Prediction log:** today's predictions and outcomes.

Keep your group's mechanism and results. They are one of the competing explanations
in Session 5.

**Next week:** every parameter so far was a guess. You'll fit two of them to the
data and find out what the data can and can't pin down. Read Sunnåker et al. (2013)
before you come (below).

---

## Reading

Most of these are free to read online. For the rest, follow the DOI link while
logged in to UCL Library.

### Before this session (essential, 20 min)

- **Grimm V et al. (2005).** Pattern-oriented modeling of agent-based complex
  systems: lessons from ecology. *Science* 310:987–991.
  [doi:10.1126/science.1116681](https://doi.org/10.1126/science.1116681)
  — *Today's method in five pages. Look closely at Figure 1 (the "Medawar zone") and
  the argument for testing against several patterns at once.*

### After this session (recommended: pick two, about an hour)

- **Sun Z et al. (2016).** Simple or complicated agent-based models? A complicated
  issue. *Environmental Modelling & Software* 86:56–67.
  [doi:10.1016/j.envsoft.2016.09.006](https://doi.org/10.1016/j.envsoft.2016.09.006)
  — *The KISS vs KIDS debate from the lecture, with practical advice on how complex
  to go.*
- **Waclaw B et al. (2015).** A spatial model predicts that dispersal and cell
  turnover limit intratumour heterogeneity. *Nature* 525:261–264.
  [doi:10.1038/nature14971](https://doi.org/10.1038/nature14971)
  — *A deliberately simple cancer ABM that answers a real question.*
- **Clayton E et al. (2007)** and **Mascré G et al. (2012)**, read together. A
  single type of progenitor cell maintains normal epidermis, *Nature* 446:185–189
  ([doi:10.1038/nature05574](https://doi.org/10.1038/nature05574)); Distinct
  contribution of stem and progenitor cells to epidermal maintenance, *Nature*
  489:257–262 ([doi:10.1038/nature11393](https://doi.org/10.1038/nature11393))
  — *The skin example from the end of the lecture: two models, similar data. Read
  the abstracts and the main modelling figure of each.*
- **Gutenkunst RN et al. (2007).** Universally sloppy parameter sensitivities in
  systems biology models. *PLoS Computational Biology* 3:e189.
  [doi:10.1371/journal.pcbi.0030189](https://doi.org/10.1371/journal.pcbi.0030189)
  — *Why big models are hard to fit. The abstract and Figure 1 are enough; it sets
  up Session 4.*

### Going further (optional)

- **Levins R (1966).** The strategy of model building in population biology.
  *American Scientist* 54:421–431. — *The generality / realism / precision
  trade-off.*
- **Edmonds B, Moss S (2005).** From KISS to KIDS: an "anti-simplistic" modelling
  approach. *LNCS* 3415:130–144.
  [doi:10.1007/978-3-540-32243-6_11](https://doi.org/10.1007/978-3-540-32243-6_11)
- **Weisberg M (2006).** Robustness analysis. *Philosophy of Science* 73:730–742.
  [doi:10.1086/518628](https://doi.org/10.1086/518628) — *What it means when several
  different models agree.*
- **Anderson PW (1972).** More is different. *Science* 177:393–396.
  [doi:10.1126/science.177.4047.393](https://doi.org/10.1126/science.177.4047.393)
  — *A classic, four pages: each level of organisation has its own rules.*
- **Simon HA (1962).** The architecture of complexity. *Proceedings of the American
  Philosophical Society* 106:467–482.
- **Thomlinson RH, Gray LH (1955).** The histological structure of some human lung
  cancers and the possible implications for radiotherapy. *British Journal of
  Cancer* 9:539–549. [doi:10.1038/bjc.1955.55](https://doi.org/10.1038/bjc.1955.55)
  — *The oxygen-field demo, observed in real tumours.*
- **Gong C et al. (2017).** A computational multiscale agent-based model for
  simulating spatio-temporal tumour immune response to PD1 and PDL1 inhibition.
  *J R Soc Interface* 14:20170320.
  [doi:10.1098/rsif.2017.0320](https://doi.org/10.1098/rsif.2017.0320) — *A
  deliberately complex cancer ABM, to compare with Waclaw et al.*
- **Ghaffarizadeh A et al. (2018).** PhysiCell: an open source physics-based cell
  simulator for 3-D multicellular systems. *PLoS Computational Biology*
  14:e1005991. [doi:10.1371/journal.pcbi.1005991](https://doi.org/10.1371/journal.pcbi.1005991)

### Save for after Session 5

- **Yoshida K et al. (2020).** Tobacco smoking and somatic mutations in human
  bronchial epithelium. *Nature* 578:266–272.
  [doi:10.1038/s41586-020-1961-1](https://doi.org/10.1038/s41586-020-1961-1)
  — *The source of today's patterns. Its discussion gives the authors' explanation
  for the near-normal cells, which is what Sessions 4 and 5 ask you to work out.
  Read it afterwards and see whether you agree.*

### Before Session 4 (essential, 30 min)

- **Sunnåker M et al. (2013).** Approximate Bayesian computation. *PLoS
  Computational Biology* 9:e1002803.
  [doi:10.1371/journal.pcbi.1002803](https://doi.org/10.1371/journal.pcbi.1002803)
  — *A short tutorial on the fitting method you'll use next week.*
