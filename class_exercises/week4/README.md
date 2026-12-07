# Week 4 exercises (not part of Dugout)

The Week 4 work that counts for Deliverable 4 is in the repository itself: `tests/`,
`dugout/twist.py`, `README.md`, `AI_NOTES.md` and `docs/DEMO_SCRIPT.md`. This folder
holds the in-class practice around it.

| File | Session | What it is |
|---|---|---|
| `session13_break_a_rule.md` | 13 | "Before the break": the fifty bonus changed to 20, the suite run, the result |
| `session14_three_tests/three_tests.py` | 14 | Three AI-style tests: one right, one wrong and failing, one that can never fail |
| `session14_three_tests/ANSWERS.md` | 14 | Which of the four questions each one fails, and what happened when the rule was broken |
| `session14_prompts.md` | 14 | The five-part prompts (tests, API tests, twist scaffold, explain an error), the fixed prompt, the prompt that writes prompts, and the scorecard |

Run the three tests from the repository root:

```
pytest class_exercises/week4/session14_three_tests/three_tests.py -v
```

One of them is meant to fail. That is why the Deliverable 4 command is always
`pytest -q tests`, with `tests` on the end.

Things only you can do, live, in class or with your own AI tool: the warm-up question, the
lazy-versus-aimed prompts in three tools (fill in the scorecard), the stranger test with a
partner, and the demo.
