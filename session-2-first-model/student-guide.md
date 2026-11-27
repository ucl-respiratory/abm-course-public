# Session 2 — Student guide

**Specify a model, audit code you didn't write, rebuild it on a new platform**

P1 and P2 run in **NetLogo Web** (https://www.netlogoweb.org/launch → "Upload a
file"). P3 runs in **Python**. Check before the session that this prints 3.3 or
higher:

```bash
python -c "import mesa; print(mesa.__version__)"
```

Formative, no marks. A PGTA is circulating.

**Why today matters.** An AI will write a model for you in seconds. It will run, it
will look plausible, and it may be wrong. In the lecture you saw one vague prompt
give three different "smoking models". The defence is a **specification** precise
enough to check code against. The standard one for ABMs is the **ODD protocol**
(Overview, Design concepts, Details). Today you write one, use one to catch bugs,
and use one to get a model rebuilt in Python. That Python model is the tissue that
next week's smoking model is built on.

|     | Practical                | Time   | What you come away with                                  |
| --- | ------------------------ | ------ | -------------------------------------------------------- |
| P1  | Write an ODD, then swap  | 20 min | An ODD, and a list of the places it was vague            |
| P2  | Find the bug             | 25 min | Bugs found in six models, and the tests that showed them |
| P3  | Same model, new platform | 20 min | A Python model, checked against NetLogo                  |

**Predict before you run.** Each practical opens with a 🔮. Write your prediction
down first.

---

## Practical 1 — Write an ODD, then swap (20 min)

**Why.** You can't check code against a description that is vague. Writing an ODD
for a model you already know shows you how many decisions a casual description
hides.

**You need.** `models/1-tumour-growth.nlogo` (last week's tumour model) and
`odd-template.md`.

**🔮 Predict.** Which part of your ODD will your neighbour find hardest to rebuild
from?

**Steps**

1. **Write (≈13 min).** Fill in `odd-template.md` for the tumour model. Open the
   model's **Code** tab to check details, but write for someone who will never see
   the code and has to rebuild the model tomorrow.
   - Under _Purpose and patterns_, name one pattern the model should reproduce.
   - Under _Emergence_, name one thing the model does that no rule states.
2. **Swap (≈7 min).** Read your neighbour's ODD as if you had to code it. List every
   place where you would have had to **guess**. Check at least:
   - Which neighbours count: 4 or 8?
   - Does the world wrap at the edges?
   - Within a tick, does a cell try to die before dividing, or after?
   - Do cells act in a fixed or random order?
   - Where do the starting cells go?
   - What does one tick mean biologically?
3. **Count the guesses.** Each one is a place where two careful programmers could
   build different models from the same ODD.

**Stuck?** Read the code top to bottom and ask, for each line, "which ODD element
says this?" Also compare the comment at the top of the code with what the code
actually does.

**You're done when** you have a complete ODD and a list of guesses from your
neighbour.

---

## Practical 2 — Find the bug (25 min)

**Why.** Code that crashes is easy. The dangerous bugs run, give plausible output,
and are wrong. You will audit six versions of a model, each "written by an AI" from
the same ODD, using the ODD as your checklist and tests to make bugs visible.

**You need.**

- The spec: `odd/clonal-competition-odd.md`. Read it first (5 min). It describes a
  **full tissue**: every site holds a cell, and a cell can divide only when a
  neighbour has died. Clones drift by chance, and a fitter mutant biases the drift.
- The models: `models/find-the-bug/variant-1.nlogo` … `variant-6.nlogo`.

Each variant has **zero, one or two** faults. You aren't told which.

**🔮 Predict.** Will you find more bugs by reading the code or by running it?

**Steps.** For each variant:

1. **Read it against the ODD**, one numbered element at a time.
2. **Run a test** that shows the bug (toolkit below).
3. **Classify it.** A **code bug**: the code does something the ODD says it
   shouldn't. A **spec gap**: the ODD never said, so the code had to guess.

| Variant | ODD element checked | What looks wrong | Test you ran | Result | Code bug or spec gap? |
| ------- | ------------------- | ---------------- | ------------ | ------ | --------------------- |
| 1       |                     |                  |              |        |                       |
| 2       |                     |                  |              |        |                       |
| 3       |                     |                  |              |        |                       |
| 4       |                     |                  |              |        |                       |
| 5       |                     |                  |              |        |                       |
| 6       |                     |                  |              |        |                       |

**The verification toolkit.** Use at least one test per variant.

- **Read against the spec:** for every ODD element, find the code that does it.
  Read the code, not the comments.
- **Extreme parameters:** division 0 (does everything die?); death 0 (does the
  tissue stay full?).
- **Known results:** in the neutral mosaic, clones are lost steadily. With one
  mutant, a fitter mutant should survive more often than a neutral one would, but
  not always.
- **Invariants:** never two cells on one site. Type in the command centre:
  `max [count turtles-here] of patches` (should be 1) and `count turtles` (never
  more than 2601).
- **Trace one agent:** for example `[fitness] of turtles with [clone = -1]` shows
  the mutant clone's fitness values.
- **Compare distributions, not runs:** one run is an anecdote. Run several.

"I found no bug" is a fine answer **if you can show the tests you ran**.

**Debrief.** Which of your findings came from reading, and which needed a test?

**You're done when** every row has at least one test, and you have an answer for
the debrief question.

---

## Practical 3 — Same model, new platform (20 min)

**Why.** Next week the model has to run once for each of 42 patients, with each
person's own smoking history, many times over. That needs Python. You'll get an AI
to write the Python version **from the ODD alone**, check it against the ODD, and
then check it against NetLogo by comparing output **distributions**. This
comparison is called **docking**.

**You need.** `odd/ai-prompt-template.md`, `odd/clonal-competition-odd.md`, an AI
assistant, and a terminal open in the `session-2-first-model` folder.

**🔮 Predict.** Will the AI's model agree with NetLogo first time?

**Steps**

0. **Install the environment**

```bash
python -m venv abm-env
source abm-env/bin/activate # Windows: abm-env\Scripts\activate
pip install -r requirements.txt
python -c "import mesa; print('Mesa', mesa.__version__)" # expect 3.3.x
```

1. **Generate (≈5 min).** Paste the prompt from `odd/ai-prompt-template.md` into
   your AI assistant, then the whole of `odd/clonal-competition-odd.md` under it.
   Nothing else: no NetLogo code, no hints. Save the answer as
   `models/my_model.py`.
2. **Run**

```bash
python models/clonal_competition.py
```

3. **Visualise** Runs the same model, with a visualisation

```bash
python models/clonal_competition_look.py
```

2. **Audit (≈5 min).** Go through the ODD element by element, as in P2.
   - Does every ODD element map to code, and every piece of code to an element?
   - Read the AI's `# SPEC GAP` list. Did it flag every gap, or fill some silently?
   - Look for the old Mesa 2 API (`mesa.time`, `RandomActivation`). It no longer
     exists.
3. **Dock it (≈10 min).** Compares output to previous netlogo model.

   ```bash
   python models/docking.py --model models/my_model.py
   ```

   It runs your model 30 times per starting condition (about a minute) and compares
   three outputs at tick 200 with 100 NetLogo runs: how often the mutant survives,
   how many clones remain, and how many cells there are. It saves a figure,
   `models/docking.png`.
   - Small p-values (below 0.01) mean the two platforms disagree.
   - On which output do they disagree first?
   - If they disagree: code bug or spec gap?

**No working model, or out of time?** Dock the course's reference version instead,
so you still see what agreement looks like:

```bash
python models/docking.py
```

**You're done when** you have a docking report, and can say whether the two
platforms agree and how you know.

---

## After the session

📒 **Dossier** (`model-dossier.md`):

- **4.1 The tissue:** the clonal-competition tissue, described as the base layer of
  your smoking model, plus your docking result.
- **6 Verification plan:** the tests you would run on next week's smoking model.
- **Prediction log:** today's three predictions and what happened.

**Read** the docstring at the top of `session-3-microenvironment/smoking_model.py`.
Next week's model is this tissue plus smoking.
