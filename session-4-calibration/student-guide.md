# Session 4 — Student guide

**Fitting a model to data, and what the fit can't tell you**

Python. Open `workshop.ipynb` in this folder. The notebook has every task and the
code; this guide tells you what each part is for, what to aim for, and where to look
if you're stuck. Formative, no marks. A PGTA is circulating.

**Why today matters.** Last week every parameter of the smoking model was a guess.
Today you fit two of them to the synthetic cohort:

- `clock_rate`: mutations per cell per year, for everyone;
- `smoke_mutation_rate`: extra mutations per cell per year while smoking.

The model has no likelihood (no formula for "the probability of these data given
these parameters"), so you'll use **ABC** (approximate Bayesian computation): run the
model many times, and keep the parameter values whose output looks like the data.
Then you'll find what the fit can't tell you.

**Why a pre-computed sweep?** One simulated cohort takes about 2 seconds, and ABC
needs thousands. `data/smoking_sweep.csv` holds 2,000 cohorts already simulated,
with parameters spread over the prior (clock 10–35, smoking 20–110).

| | Practical | Time | What you come away with |
|---|---|---|---|
| P1 | Which summaries carry information? | 10 min | The numbers worth fitting on, and why |
| P2 | ABC by hand | 20 min | A fit with uncertainty, and evidence the method works |
| P3 | The identifiability ridge | 10 min | What the data can't tell apart, and what would fix it |
| P4 | Check the model, not just the fit | 5 min | Whether the fitted model actually reproduces the data |

**Predict before you run.** Wherever the notebook shows 🔮, write your prediction in
your dossier's prediction log first.

**Run the first code cell** (imports and data). It prints the observed summaries,
which you met last week.

---

## P1 — Which summaries carry information? (10 min)

**Why.** ABC compares data and simulation through a few summary numbers. A summary
is only useful if it changes **more when the parameters change** than when you just
re-run the model.

**Steps**

1. 🔮 Predict which summary has the best signal-to-noise for the smoking rate, and
   which the worst.
2. Run the comparison cell (about 15 s). It simulates the cohort three times at
   smoking 60 and three times at smoking 40, and compares **signal** (how far apart
   the two settings are) with **noise** (spread between re-runs).
3. Answer the questions under the table.
4. **Your turn:** write `my_summary`, one number for *how much does smoking add?*,
   using only smoking status, ages and mutation counts. `per_cell_table` gives you a
   table with one row per cell, including `rate` (mutations per year of age) and
   `smoking_years`.

**Stuck on `my_summary`?** Start simple: the mean `rate` of current smokers minus
the mean `rate` of never-smokers. It must return a single number.

**You're done when** you can say which summaries respond to smoking, which never
move, and why.

📒 **Dossier §7:** the summaries you would fit on, and why.

---

## P2 — ABC by hand (20 min)

**Why.** You'll build ABC from scratch on a coin, where you know the answer, then use
the same idea on the model. And before trusting it on the real data, you'll check it
can recover parameters you chose yourself.

### (0) The coin (≈5 min)

A coin gives 7 heads in 10 tosses. What is its bias? Fill in the three lines:

- draw *p* many times from the prior (uniform between 0 and 1);
- for each *p*, simulate 10 tosses (how many heads?);
- keep the *p* values that gave exactly 7.

**Stuck?** `rng.uniform`, `rng.binomial`, and boolean indexing (`p[heads == 7]`).

🔮 Then change it to 70 heads in 100 tosses. What happens to the posterior, and to
how many draws are kept?

### (1) Write `abc` (≈5 min)

Three changes from the coin: compare **summaries**, not raw data; keep runs
**within a tolerance**, not exactly equal; and use the sweep instead of simulating
on the spot. Three TODOs:

1. Standardised differences: for each summary, (sweep − target) ÷ that summary's
   standard deviation across the sweep. This stops a summary dominating just because
   its numbers are bigger.
2. Distance: the square root of the weighted sum of squares, one number per run.
3. Keep the runs whose distance is within the closest `keep` fraction
   (`distance.quantile(keep)`).

### (2) Recovery check (≈3 min)

Make fake data at values you choose, fit it, and see whether you get them back.

🔮 How close will you get? Which parameter will be recovered better?

Try a second pair of values. **This is how you earn the right to trust a method.**

📒 **Dossier §7:** the recovery table.

### (3) Fit the synthetic cohort (≈3 min)

Same function, real target. Compare each posterior with its prior: if they look
alike, the data said nothing about that parameter.

### (4) Tolerance (≈4 min)

🔮 What happens to the estimate and its uncertainty as you keep fewer runs?

**You're done when** you have a fit with uncertainty, a successful recovery check,
and an answer to "why doesn't a smaller tolerance just keep getting better?"

📒 **Dossier §7:** your fit, with uncertainty and the tolerance used.

---

## P3 — The identifiability ridge (10 min)

**Why.** A fit can look precise and still not pin down the parameters separately.
Seeing it happen in your own model is the best way to learn to look for it.

For a smoker, roughly: burden ≈ clock × age + smoking rate × years smoked.

1. 🔮 Fit on **current smokers only**. What shape will the accepted runs make in
   parameter space? Write it down, then run.
2. Answer the four questions in the notebook.
3. Put `never_rate` back. What happens?

**You're done when** you can explain the shape in one sentence, and say which data
break it.

📒 **Dossier §7:** identifiability.

---

## P4 — Check the model, not just the fit (5 min)

**Why.** ABC always returns an answer, even for the wrong model. A **posterior
predictive check** simulates from the fitted parameters and compares *everything*
with the data, including what you didn't fit on.

1. 🔮 The fit used never- and current smokers. Will the fitted model reproduce the
   ex-smokers? Run the check (about 20 s).
2. 🔮 Then add ex-smokers to the fit with weights 0, 1 and 4. What happens to the
   smoking rate?
3. Is the failure a problem with the **parameters** or with the **model**? How do
   you know?

**You're done when** you can say whether the fitted base model is good enough, and
what that means for the parameter estimates.

📒 **Dossier §7:** model check. Copy the conclusion into the **Session 4 update of
§5**.

---

## After the session

The lecturer will reveal the values that generated the cohort. Compare them with
your fit.

📒 **Dossier:** finish §7 (summaries, recovery, fit, identifiability, model check),
the §5 update, and the prediction log.

**Next week:** the model check says a mechanism is missing, and Session 3 gave
several candidates. How do you choose between them?
