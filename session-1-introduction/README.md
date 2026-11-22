# Session 1 — What is an agent-based model, and when should you use one?

**Agent-Based Modelling for Cancer** · UCL Computational Cancer MSc · Session 1 of 5

Nothing to install: everything runs in your browser. Follow
[`student-guide.md`](student-guide.md).

## The big idea

An **agent-based model (ABM)** describes a system as many individual agents (here,
single cells), each following simple local rules. You never program the big-picture
behaviour, such as the size and shape of a tumour. It **emerges** from the rules.

## How to run a model

Everything runs in **NetLogo Web**: go to <https://www.netlogoweb.org/launch>.

- **A library model:** pick it from the model list on that page.
- **Our tumour model:** click **Upload a Model** and choose
  `models/tumour-growth-basic.nlogo`. Click **setup**, then **go**.

If a model misbehaves, refresh the page and load it again.

## What's in this folder

| File | What it is |
|------|-----------|
| `student-guide.md` | What to do in each practical, step by step |
| `models/tumour-growth-basic.nlogo` | The course's tumour model |

## The tumour model in one paragraph

Each cell follows three rules per time-step: **die** (with probability
`death-probability`), **divide** into an empty neighbouring space (with probability
`division-probability`), or do nothing. Because division needs empty space, growth
slows as the tumour crowds, without any rule that sets a maximum size.
