# Decisions and failures log

| Date | What happened | What we changed |
| --- | --- | --- |
| 2026-11-29 | Project started. Chose a deterministic citation checker as the core idea. | Checker written before any agent, with unit tests. |
| 2026-11-29 | Agents written. Safety rule added: the synthesiser can never say supported/contradicted when no citation survived the code checker. | Enforced in code, not in the prompt, with a unit test. |
