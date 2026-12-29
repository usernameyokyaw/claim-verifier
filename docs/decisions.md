# Decisions and failures log

| Date | What happened | What we changed |
| --- | --- | --- |
| 2026-11-29 | Project started. Chose a deterministic citation checker as the core idea. | Checker written before any agent, with unit tests. |
| 2026-11-29 | Agents written. Safety rule added: the synthesiser can never say supported/contradicted when no citation survived the code checker. | Enforced in code, not in the prompt, with a unit test. |
| 2026-11-29 | arXiv rejects rapid-fire requests; a full eval makes hundreds. | Client now waits 3 s between calls and caches papers it has already fetched. |
| 2026-11-29 | API access costs extra although a Claude subscription is already paid. | Added a second backend that calls the local Claude Code CLI; the API is only needed for the hosted demo. |
| 2026-11-29 | The system found 4 real papers outside our 15-paper pool that contradict claim c28, which we had labelled no_evidence | Relabelled c28 as contradicted; "no evidence" claims must be checked against all of arXiv, not only our pool. |
| 2026-12-29 | The citation checker matched parts of words and numbers: "safe" was found inside "unsafe", and "5 percent" inside "1.5 percent". | The checker and the demo now compare whole words and keep signs, decimal points and thousands separators. Regression tests added. Rechecking the 93 recorded quotes gave the same verdicts, so the published numbers stay as they were. A shortened quote that drops a preceding "not" can still match. Symbols such as "<", ">" and "%" are still ignored. |
| 2026-12-29 | AI-assisted review of c22, c25 and c26, where the agents said contradicted. The quotes are real but indirect: the c22 abstracts do not mention temperature, the c25 paper does not measure a hallucination rate, and the c26 paper summarises single novels, not multiple documents. For c22 and c26 the last quote arrived in the final round, which the critic does not review. | All three labels stay no_evidence. This is not an independent human review, so `needs_review` stays true. For c25, [2512.08213v1](https://arxiv.org/abs/2512.08213v1) reports more hallucinated package names at 4-bit in Qwen models, but not a general doubling. |
