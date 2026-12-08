# Session 4 — Student guide

**Fitting a model to data, and what the fit can't tell you**

Python. The notebook, `workshop.ipynb`, has every task and all the code; this
guide tells you what each part is for, what to aim for, and where to look if you're
stuck. Formative, no marks. A PGTA is circulating.

## Open the notebook

**Option A — Google Colab (recommended, nothing to install).**
[**Open `workshop.ipynb` in Colab**](https://colab.research.google.com/github/ucl-respiratory/abm-course-public/blob/main/session-4-calibration/workshop.ipynb).
Then:

1. **File → Save a copy in Drive.** Otherwise your notes are lost when you close the
   tab.
2. Run the first cell (**Shift + Enter**). It installs Mesa and fetches the course
   files: about 30 seconds. If Colab warns that the notebook "was not authored by
   Google", click **Run anyway**.

Colab needs a Google account. If you don't have one or don't want one, work on a
neighbour's screen.

**Option B — your own Python.** Start Jupyter **in this folder**
(`session-4-calibration/`) and open `workshop.ipynb`. The same first cell works.

## What we are doing, and why

Last week's smoking model has two numbers that control how fast mutations build up
in airway cells:

- `clock_rate`: mutations a cell gains per year of life, smoker or not;
- `smoke_mutation_rate`: *extra* mutations it gains per year of smoking.

Last week we guessed them. Today we **work them out from the data** (the synthetic
cohort: 42 people, 1,622 cells). The method: **try lots of values, simulate the
cohort with each, and keep the values whose simulated cohort looks like the real
one.** That is ABC (approximate Bayesian computation). The values you keep are the
answer, and their spread is the uncertainty.

Why bother? A fitted value with uncertainty is a measurement ("smoking adds about
*x* mutations per cell per year"). Fitting also shows what the data *can't* tell
you, and once the parameters are as good as they can be, any remaining mismatch is
the model's fault, not the parameters'.

**You won't write any algorithm code.** Every cell runs as it is. Your job is to
**predict, run, change the values marked `# change me`, and explain what you see.**

| | Practical | Time | Question it answers |
|---|---|---|---|
| P1 | Which summaries are worth comparing? | 10 min | Which numbers can tell us about the smoking rate? |
| P2 | ABC, step by step | 20 min | What values fit the data, and can we trust the method? |
| P3 | Can the data pin both parameters down? | 10 min | What can't the data tell apart? |
| P4 | Is the model itself right? | 5 min | Does the fitted model reproduce *all* the data? |
| P5 | Which model made the data? | 10 min | Can a classifier tell the models apart, and which one does it pick? |

**Predict before you run.** Wherever the notebook shows 🔮, write your prediction in
your dossier's prediction log first.

---

## Before P1: the summaries

The notebook boils the data down to eight numbers (summary statistics), and every
simulation is boiled down the same way. Three kinds:

- **Rate**: a person's average mutations per cell divided by their age, i.e.
  mutations per year. `current_rate` is the average over current smokers.
- **CV** (coefficient of variation): how different one person's cells are from each
  other, as SD ÷ mean. A CV of 0.10 means a typical cell is about 10% away from that
  person's average.
- **Near-normal share**: the fraction of cells that look like a never-smoker's. This
  is last week's ex-smoker pattern.

The picture of six people shows both at once: the height of each bar is the rate,
and the spread of the dots is the CV.

---

## P1 — Which summaries are worth comparing? (10 min)

**What.** Simulate the cohort 4 times at smoking rate 40 and 4 times at 60, and see
which summaries react.

**Why.** ABC learns about a parameter only through the summaries. A summary helps
only if changing the parameter moves it more than simply re-running the model does.

**Reading the plot.** One panel per summary. Grey dots are the individual runs; the
dark point and bar are the average ±2 SD (where a re-run would land). **Bars clearly
apart: the summary picks up the change. Bars overlapping: the change is lost in the
noise.** Each panel has its own vertical scale.

1. 🔮 Predict which summaries will move and which won't.
2. Run the cell (about 20 s) and answer the questions under the plot.
3. **Your turn:** the `my_summary` cell already works (current smokers' rate minus
   never-smokers'). Run it, then change its `return` line to try your own idea.

**You're done when** you can say which summaries respond to smoking, which never
move, and why.

📒 **Dossier §7:** the summaries you would fit on, and why.

---

## P2 — ABC, step by step (20 min)

**What.** Find the values of the two parameters whose simulated cohorts look like
the data.

**(a) The coin (≈5 min).** A coin gives 7 heads in 10 tosses. The cell guesses the
bias *p* 200,000 times, simulates 10 tosses for each guess, and keeps the guesses
that gave 7 heads. The left plot shows the guesses and the heads they produced; the
right plot shows the kept guesses (the posterior). 🔮 Then change the data to 70
heads in 100 tosses: what happens to the spread, and to how many guesses are kept?

**(b) The same idea on the model (≈7 min).** Five short steps, each with its own
cell and picture:

1. the guesses: 2,000 cohorts simulated in advance (`sweep`), each with different
   parameter values;
2. the distance of each simulated cohort from the data, on two summaries;
3. keep the closest 2%;
4. see what was kept: near the data on the left, and the parameter values that made
   them on the right;
5. the answer: the kept values against all the guesses.

Then one cell wraps steps 2–5 into `abc` and `show`, so the rest of the session is
one line per fit. You don't need to edit them.

**(c) Recovery check (≈4 min).** With real data you never know the truth, so test
ABC on fake data made with values you chose. Change `CHOSEN`, run, and see whether
the purple covers your star. 🔮 Which parameter comes back more precisely? Try a
second pair.

📒 **Dossier §7:** the recovery table.

**(d) How close is close enough? (≈4 min)** Keep the closest 5%, 2% and 0.5%.
🔮 What happens to the estimate and its "±"?

**You're done when** you have a fit with uncertainty, a successful recovery check,
and an answer to "why doesn't keeping fewer just keep getting better?"

📒 **Dossier §7:** your fit, with uncertainty and the fraction kept.

---

## P3 — Can the data pin both parameters down? (10 min)

**What.** Fit again on current smokers only (leave out `never_rate`).

**Why.** A fit can look good and still not tell the two parameters apart.

For a smoker, roughly: mutations ≈ clock rate × age + smoking rate × years smoked.

1. 🔮 What shape will the kept guesses make? Write it down, then run.
2. Answer the four questions in the notebook.
3. Add `"never_rate"` back to the list and re-run. What happens?

**You're done when** you can explain the shape in one sentence, and say which data
break it.

📒 **Dossier §7:** identifiability.

---

## P4 — Is the model itself right? (5 min)

**What.** Simulate new cohorts from the fitted parameters and compare with *all*
the data, including the ex-smokers, which we didn't fit on.

**Why.** ABC always returns an answer, even for the wrong model. It finds the best
values *for this model*; whether the model can match the data at all is a separate
question.

1. 🔮 Will the fitted model get the ex-smokers right? Run the check (about 20 s).
2. 🔮 Then count ex-smokers in the fit with weights 0, 1 and 4. What happens to the
   smoking rate?
3. Is the failure a problem with the **parameters** or with the **model**? How do
   you know?

**You're done when** you can say whether the fitted base model is good enough, and
what that means for the fitted values.

📒 **Dossier §7:** model check. Copy the conclusion into the **Session 4 update of
§5**.

---

## P5 — Which model made the data? A classifier (10 min)

**What.** Choose between *models* rather than parameter values. Simulate runs from
each model, so you know which model made each run; train a classifier to guess the
model from the summaries; test it on runs it hasn't seen; and only then ask it about
the data.

**Why.** It's the method of Selway-Clarke et al. (2025), the study we work through
next week. ABC can also choose between models, but with many summaries it needs
huge numbers of runs and you have to choose the weights yourself; a classifier
learns which summaries matter.

**(a) The coin (≈4 min).** Fair coin (*p* = 0.5) or biased (*p* = 0.7)? 🔮 What
probability will the classifier give the biased coin for 7 heads in 10? Compare its
answer with the ABC share printed underneath, then change the data to 70 heads in
100 tosses.

**(b) Our model (≈6 min).** 150 pre-simulated cohorts from each of three models:
**A** is the base model you fitted in P2–P4; **B** and **C** each add one of last
week's recovery mechanisms (which ones is next week's story). 🔮 Run A against B,
then change `PAIR` to A against C.

**Reading the output.** First the **accuracy on runs it hadn't seen** (guessing gives
50%). Only if that is high is the verdict on the data worth anything.

**You're done when** you can say which model the classifier picks for A against B,
and why you shouldn't believe its confident answer for A against C.

📒 **Dossier §7:** which models these summaries can and can't tell apart.

---

## After the session

The lecturer reveals the values that generated the cohort straight after P4.
Compare them with your fit.

📒 **Dossier:** finish §7 (summaries, recovery, fit, identifiability, model check,
model choice), the §5 update, and the prediction log.

**Next week:** the model check says a mechanism is missing, and Session 3 gave
several candidates. You take P5's classifier to a real study, with five models.
