# Agent-Based Modelling for Cancer: student materials

**UCL Computational Cancer MSc · five 2-hour sessions**

Everything you need for the practicals is in this folder. Each session has its own
folder with a `student-guide.md`: what to do in every practical, step by step, with
the code you need.

| # | Session | Tool | Folder |
|---|---|---|---|
| 1 | What agent-based models are, and when to use one | NetLogo Web (browser) | [`session-1-introduction/`](session-1-introduction/student-guide.md) |
| 2 | Specifying a model: ODD, auditing AI code, find-the-bug | NetLogo Web, then Python | [`session-2-first-model/`](session-2-first-model/student-guide.md) |
| 3 | How much complexity should a model have? | Python (Mesa) | [`session-3-microenvironment/`](session-3-microenvironment/student-guide.md) |
| 4 | Fitting a model to data, and learning from it | Python (Mesa) | [`session-4-calibration/`](session-4-calibration/student-guide.md) |
| 5 | One real study, end to end | Python (scikit-learn) | [`session-5-applications/`](session-5-applications/student-guide.md) |

The course follows one question: **smoking fills the airway with mutant clones, so
why does the tissue recover when people stop?** One model grows a step each week,
and you test it against one dataset: a synthetic cohort of 42 people and about
1,600 sequenced cells.

## Your model dossier

[`model-dossier.md`](model-dossier.md) is your running write-up. You add to it every
week, and its eight sections are the sections of the final model proposal. Start it
after Session 1.

## Getting set up

- **Session 1 and most of Session 2** need only a web browser:
  [NetLogo Web](https://www.netlogoweb.org/launch).
- **Python is needed from the last practical of Session 2.** Set it up before
  Session 2, from this folder:

  ```bash
  python -m venv abm-env
  source abm-env/bin/activate        # Windows: abm-env\Scripts\activate
  pip install -r requirements.txt
  python -c "import mesa; print('Mesa', mesa.__version__)"   # expect 3.3.x
  ```

  > **Mesa 3.x note.** We pin `mesa==3.3.*`. Many online tutorials, and many AI
  > assistants, still write the old 2.x API (`mesa.time`, `RandomActivation`), which
  > is removed in 3.x. If generated code throws
  > `AttributeError: module 'mesa' has no attribute 'time'`, that is the reason.

- **From Session 3, you can skip the install.** Each session's student guide links
  to its notebook in Google Colab, which runs in your browser. Your own Python works
  too.

- **Keep the folders where they are.** From Session 3 on, the code in one session
  folder imports the model from `session-3-microenvironment/`. Start Jupyter in the
  folder of the session you are working on.
