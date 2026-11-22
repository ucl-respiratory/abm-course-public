# Prompt template — implementing a model from its ODD (Session 2, P3)

Paste this into your AI assistant, then paste the **entire**
`clonal-competition-odd.md` underneath it. Give it nothing else: no NetLogo
code and no hints. The point is to find out whether the ODD alone is enough.

---

> You are implementing an agent-based model from its ODD specification.
>
> - Use Python 3.10+ and **Mesa 3.3** (current API: agents take only `model`
>   in their constructor; schedule with `self.agents.shuffle_do("step")`; do
>   **not** use `mesa.time` or `RandomActivation`, which were removed in Mesa 3).
> - Implement exactly what the ODD specifies. **Do not add, simplify or
>   "improve" anything.**
> - Where the ODD is ambiguous or silent, do **not** guess silently. Make a
>   choice, mark it in the code with a comment starting `# SPEC GAP:`, and list
>   every such choice at the end of your answer.
> - Tag each rule in the code with the ODD section it implements, e.g.
>   `# [ODD 7.2]`.
> - Provide a function `run(ticks, initial_condition, seed)` that returns a
>   pandas DataFrame with columns `tick, mutant_fraction, clones_remaining,
>   cells`, one row per tick, including tick 0.
>
> [paste the ODD here]

---

## Then, before you trust it

1. **Audit** the code against the ODD, element by element, as in P2. Does
   every ODD element map to code? Does every piece of code map back to the ODD?
2. **Read the `# SPEC GAP` list.** Did the AI flag every gap, or fill some
   silently? Compare notes with a neighbour who used a different tool.
3. **Dock it:** save it as `models/my_model.py` and run
   `python models/docking.py --model models/my_model.py` from the
   `session-2-first-model` folder.
