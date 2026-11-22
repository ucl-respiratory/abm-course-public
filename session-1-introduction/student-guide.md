# Session 1 — Student guide

**What ABMs are, when to use them, and what to leave out**

Today you need only a web browser. Everything runs in **NetLogo Web**
(https://www.netlogoweb.org/launch). Formative, no marks. A teaching assistant
(PGTA) is circulating, so ask.

**The course question.** Smoking fills the cells lining your airways with mutations.
Yet when people stop smoking, some of those cells look almost normal again, and
mutations can't be undone. *Why does the airway recover after someone stops
smoking?* Over five sessions you will build, check, fit and compare models that try
to answer it. Today is about the first two decisions: whether to use an agent-based
model at all, and what to leave out of it.

**One habit for the whole course: predict before you run.** Write your prediction
down first. A wrong prediction teaches you more than a right one.

| | Activity | Time | What you come away with |
|---|---|---|---|
| P1 | Emergence you can watch | 15 min | A pattern no rule asked for, and two runs that differ |
| TPS | Think-pair-share: what to leave out | 5 min | Your first sketch of the smoking model |
| P2 | A tumour from three rules | 22 min | A threshold where the model's behaviour flips, and why one run is never enough |

---

## Practical 1 — Emergence you can watch (15 min)

**Why.** An agent-based model gives rules to individuals and watches what the
population does. The interesting results are the ones nobody wrote a rule for. Ants
are a famous example, and you can watch it happen.

**You need.** NetLogo Web → **Models Library** → Sample Models → Biology → **Ants**.

**How the model works.** Ants wander out of the nest. An ant that finds food carries
it home and drops a chemical (pheromone) on the way. The pheromone spreads out
(*diffusion*) and fades (*evaporation*). Ants that smell pheromone tend to follow it
uphill.

**🔮 Predict.** Before you press anything: will the ants empty the three food piles
one at a time or all together? Which pile first?

**Steps**

1. Press **setup**, then **go**. Watch for a minute. Did your prediction hold?
2. Set **evaporation-rate** very high, then very low. Run each. What happens to the
   trails, and to how fast the food goes?
3. Change **diffusion-rate** the same way.
4. **Run the same settings twice.** Press setup and go again without changing
   anything. Are the two runs the same? Are they the same *kind* of run?

**Questions for the debrief**

- Who decided where the trail went?
- The ants change their environment (pheromone), and the environment then steers the
  ants. Where else might that happen in a tissue?
- Your two runs differed in detail. What stayed the same?

**You're done when** you can describe one pattern that no single ant's rule
mentions, and say what was the same and what differed between your two runs.

---

## Think-pair-share — What would you leave out? (5 min, during the lecture)

**Why.** Every model is a caricature. The question you ask decides which details
stay. Deciding what to leave out is the part of modelling an AI can't do for you.

The question: *"Why do mutant clones shrink after someone stops smoking?"*

1. **Think (2 min).** On your own, write down:
   - What is an **agent**? (What are the individuals that follow rules?)
   - What is the **environment**? (What do agents live in or respond to?)
   - One thing you would **deliberately leave out**, and why it is safe to leave out
     for *this* question.
2. **Pair (2 min).** Compare with your neighbour. Did you choose the same agent?
3. **Share (1 min).** A few pairs tell the room.

📒 **Dossier:** this is section 3, version 1 (Abstraction). Write it up after the
session.

---

## Practical 2 — A tumour from three rules (22 min)

**Why.** This is the simplest model of a tumour that still behaves like one. You will
see a realistic feature emerge that nobody programmed, then find a threshold where
the model becomes unpredictable. That threshold is why every result in this course
comes from many runs, not one.

**You need.** The file `models/tumour-growth-basic.nlogo` from this folder. In
NetLogo Web: **Upload a file** (top right) and choose it.

**The model.** Each tick, in random order, every cell:

1. **dies** with probability `death-probability`; otherwise
2. **divides** with probability `division-probability`, placing a daughter in an
   **empty** neighbouring square (if there is none, it can't divide);
3. otherwise waits.

That is all. Nothing in the code says how big the tumour should get.

### Part 1 — Where does the tumour grow? (≈8 min)

**🔮 Predict.** With the default settings, where in the tumour will new cells appear:
everywhere, at the centre, or at the edge?

1. Press **setup**, then **go**. Watch the tumour and the plot.
2. Where are new cells being made? To see it, type this into the **command centre**
   at the bottom (observer) while the model is paused, then press go again. Young
   cells turn yellow:

   ```
   ask turtles [ set color ifelse-value age < 5 [yellow] [red] ]
   ```

   (It colours only the cells alive now. Re-type it to refresh.)
3. Look at the plot. Early on, the tumour roughly doubles every few ticks. Does that
   continue? There is no rule that sets a maximum size, so why does growth slow
   down?

**You're done when** you can explain, in one sentence, why a cell in the middle of
the tumour almost never divides.

### Part 2 — Find where growth stops (≈14 min)

**🔮 Predict.** Keep `division-probability` at **0.30**. Roughly what death
probability will stop the tumour growing: 0.05, 0.15, 0.30?

1. Raise `death-probability` in steps (0.05, 0.10, 0.15, …). At each value press
   setup and go, and let it run for about 200 ticks. Note whether the tumour grows
   large, stays small, or dies out.
2. Find the value where it stops growing reliably. Call it the **threshold**.
3. **At the threshold, run three times.** Then run three times at a death rate well
   below it (e.g. 0.05). Write down the final size each time.

| death-probability | run 1 | run 2 | run 3 |
|---|---|---|---|
| well below (0.05) | | | |
| near the threshold | | | |

**Questions**

- Which setting gave more varied results?
- Even at 0.05, a tumour that starts from one cell sometimes dies out early. Why
  only early?
- If you ran the model once near the threshold and reported the result, what would
  you be getting wrong?

**You're done when** you have the table filled in and can say which regime is more
variable, and why that means a model must be run many times.

---

## After the session

📒 **Start your model dossier** (`model-dossier.md`, top of the repo). Read Part A
first: it explains what the course model is and why. Then fill in:

- **Section 1, Question:** the course question in your own words.
- **Section 2, Why an ABM?:** which items on today's checklist apply (individual
  differences, space, rare events, history)?
- **Section 3, Abstraction (v1):** your think-pair-share answers.
- **Prediction log:** your first two predictions from today, and what happened.

**Install Python before Session 2.** The last practical next week uses it. From the
top of the repo:

```bash
pip install -r requirements.txt
```

Then check that this prints 3.3 or higher:

```bash
python -c "import mesa; print(mesa.__version__)"
```
