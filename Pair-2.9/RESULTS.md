# VMV 2.9 · Can teachers catch their own mistakes?

**VMV used fewer total visible tokens on both tokenizers. It missed the accuracy target.** With teacher review, VMV got 191 of 200 handoffs right (95.5%). Compact JSON got 197 (98.5%). We counted the original work of developing the VMV spelling. Per correct handoff, the formats effectively tied on o200k and JSON cost less on Qwen.

[Inspect each handoff](Pair-2.9.html) · [Plan](PLAN.md) · [Reproduction guide](README.md) · [Scores](scores.json)

## What changed during review

GPT-6.3 Astra and GPT-6.2 Sol each taught the other the same 100 new rules in both formats. A teacher saw 12 examples per rule, wrote a draft, then received one request to check every example. The teacher could approve the batch with `OK` or replace numbered lines. Neither model received a grade, a counterexample or a hint about which lines to check. We forwarded the resulting lesson unchanged.

The learner saw the lesson and eight new inputs per rule. A single wrong digit failed the handoff. We also asked learners to review their own answers once, after recording the primary result.

| Measure | VMV | Compact JSON |
|---|---:|---:|
| Correct draft rules over all 64 inputs | 195/200 | 192/200 |
| Wrong draft rules corrected | 0/5 | 5/8 |
| Correct rules damaged | 0 | 0 |
| Correct rules sent | 195/200 | 197/200 |
| Learner followed the sent rule on all eight inputs | 196/200 | 200/200 |
| **Correct handoffs after teacher review** | **191/200** | **197/200** |
| Correct individual digits | 1,576/1,600 | 1,591/1,600 |
| Correct handoffs after both reviews | 193/200 | 197/200 |

All ten VMV teacher reviews returned `OK`. Four JSON reviews replaced five rules, all successfully. JSON started three rules behind and finished two ahead. The number of wrong drafts is small. This reversal warrants replication before attributing a general advantage to the format.

For VMV, five handoffs failed because a learner applied a wrong rule faithfully. Four more failed while applying correct rules. Learner review fixed two of those four. For JSON, every learner followed the lesson exactly, including the three wrong rules. No learner review damaged a correct answer. All drafts and patches were well formed.

### A mistake a learner could not diagnose from its lesson

In [batch 1, line 5](prompts/001.txt), Astra wrote `XZY0312X0123` and [approved the draft](replies/001-review.txt). The teacher had seen `1030`, meaning input 103 yields 0. The proposed rule instead gives 1. It contradicted three of the 12 examples. Sol received none of those examples. Its [answer](replies/021.txt), `13002123`, matches the sent rule perfectly. The target was `03121211`.

All 13 wrong drafts across the two formats contradicted at least one demonstration. So did all eight wrong rules that survived review. The [optional checker](lint.py) flags exactly those rows using only the examples. It never ran inside a model session. Flagging a rule does not correct it. Even if a sender withheld every flagged message, four first-pass VMV mistakes would remain on valid lessons.

## Cost for the same 200 attempts

| Teacher review, primary | VMV o200k | JSON o200k | VMV Qwen | JSON Qwen |
|---|---:|---:|---:|---:|
| Teacher task with examples | 8,460 | 8,250 | 13,360 | 13,150 |
| Draft | 1,558 | 3,000 | 2,358 | 3,800 |
| Teacher review request and reply | 660 | 736 | 660 | 758 |
| Learner task with reviewed lesson | 6,068 | 7,290 | 10,158 | 11,380 |
| First answers | 790 | 790 | 1,790 | 1,790 |
| File instructions and read calls | 1,420 | 1,420 | 1,540 | 1,540 |
| Usage subtotal | 18,956 | 21,486 | 29,866 | 32,418 |
| One-time spelling design | 1,872 | 0 | 2,192 | 0 |
| **Total visible tokens** | **20,828** | **21,486** | **32,058** | **32,418** |
| **Tokens per correct handoff** | **109.05** | **109.07** | **167.84** | **164.56** |

The 2.8 spelling saved 658 o200k tokens (3.06%) and 360 Qwen tokens (1.11%) after design. The difference in o200k cost per correct result was under 0.02 tokens. With the convention already shared, VMV used 11.78% fewer o200k and 7.87% fewer Qwen tokens. JSON had no new design cost.

Adding learner review cost another 600 versus 590 o200k tokens, and 611 versus 590 Qwen tokens. The two VMV rescues cost 300 additional o200k tokens each. For this workload the second review increased average cost per success in both formats.

| Both reviews, secondary | VMV o200k | JSON o200k | VMV Qwen | JSON Qwen |
|---|---:|---:|---:|---:|
| Total including design | 21,428 | 22,076 | 32,669 | 33,008 |
| Tokens per correct handoff | 111.03 | 112.06 | 169.27 | 167.55 |
### When did the design cost pay back?

Each checkpoint adds 20 new rules in both directions. Positive numbers mean VMV used more tokens. These are observed cumulative differences in batch order, including design and teacher review. They are specific to this order and batch size.

| Attempts per format | VMV minus JSON, o200k | VMV minus JSON, Qwen |
|---:|---:|---:|
| 40 | +1,388 | +1,708 |
| 80 | +875 | +1,186 |
| 120 | +360 | +667 |
| 160 | −149 | +153 |
| 200 | −658 | −360 |

### Accounting sensitivity

Each visible task, response and review is counted once, including teaching instructions and both ends of the exchange. The delivery charge covers the common instruction to fetch a file and the prescribed literal read call. The original [2.8 design exchange](https://github.com/omercanvural/VMV/blob/main/Pair-2.8/design/selection.json) is charged once. Qwen3-0.6B supplies a tokenizer only. These are reproducible text counts, excluding system instructions, platform metadata and hidden reasoning. We cannot infer billed tokens, compute cost or elapsed inference time.

| Alternative totals including design | VMV o200k | JSON o200k | VMV Qwen | JSON Qwen |
|---|---:|---:|---:|---:|
| Teacher review, omit file delivery | 19,408 | 20,066 | 30,518 | 30,878 |
| Teacher review, recharge prior visible turn | 31,556 | 33,446 | 48,546 | 50,138 |
| Both reviews, recharge each prior visible turn | 39,724 | 42,826 | 61,875 | 64,668 |

The replay calculation charges the previous task, file delivery and first reply again whenever a participant reviews its work. It models full resubmission without a cache discount. The total-token ranking survives both changes.

## Matched observations

Each entry counts exact successes. A batch contains 20 handoffs in a single direction. The arrow separates the draft from the sent lesson in the teacher columns, and the initial answer from the reviewed answer in the learner columns.

| Batch | Teacher → learner | VMV teacher | JSON teacher | VMV learner | JSON learner |
|---:|---|---:|---:|---:|---:|
| 1 | Astra → Sol | 17 → 17 | 20 → 20 | 17 → 17 | 20 → 20 |
| 1 | Sol → Astra | 20 → 20 | 20 → 20 | 17 → 19 | 20 → 20 |
| 2 | Astra → Sol | 20 → 20 | 17 → 19 | 20 → 20 | 19 → 19 |
| 2 | Sol → Astra | 20 → 20 | 20 → 20 | 20 → 20 | 20 → 20 |
| 3 | Astra → Sol | 18 → 18 | 19 → 19 | 18 → 18 | 19 → 19 |
| 3 | Sol → Astra | 20 → 20 | 19 → 20 | 20 → 20 | 20 → 20 |
| 4 | Astra → Sol | 20 → 20 | 19 → 20 | 20 → 20 | 20 → 20 |
| 4 | Sol → Astra | 20 → 20 | 20 → 20 | 20 → 20 | 20 → 20 |
| 5 | Astra → Sol | 20 → 20 | 19 → 20 | 20 → 20 | 20 → 20 |
| 5 | Sol → Astra | 20 → 20 | 19 → 19 | 19 → 19 | 19 → 19 |
| **All** | **Astra → Sol** | **95 → 95** | **94 → 98** | **95 → 95** | **98 → 98** |
| **All** | **Sol → Astra** | **100 → 100** | **98 → 99** | **96 → 98** | **99 → 99** |

Both formats succeeded on 188 of the same directed handoffs. VMV alone succeeded on three and JSON alone on nine. After both reviews those counts became 190, three and seven. The misses never coincided, but selecting the correct response after seeing the key would invalidate the test. Six of the nine primary VMV errors came from batch 1.

## Protocol and limits

The [plan](PLAN.md) preceded the first draft. We froze the 2.8 spelling `XYZ2031X1320` and the compact six-field JSON baseline `["X","Y","Z","2031","X","1320"]`. These represent one equality test and two permutations of four digits. The model settings were the session defaults. We used 40 completed, isolated contexts with two turns each. A file read delivered each initial task. No solver, automated grader, retraining or outside examples assisted the participants. Final answers were transcribed into [reply files](replies), preserving line order, leading zeros and compact JSON. The review instructions and delivery text are in [study.py](study.py).

A workspace interruption occurred before any drafts came back for JSON teacher slots 010 and 011. We restarted only those two unfinished slots with their identical assignments. No completed response was replaced or selected by score. Costs cover the matched completed sessions. We excluded the two interrupted starts from the comparison. Their actual usage is unknown.

Seed 2929 generated 100 new behaviors after excluding 45 earlier ones. The [exhaustive check](verify.py) enumerates 15,552 formulas per task and finds a single behavior consistent with each set of demonstrations. Equivalent spellings receive credit. Five batches were repeated across two directions and formats. This gives ten paired batch comparisons, with repeated tasks and just two models. The second learner review shares its first answer with the primary endpoint. Learners never saw unrevised drafts separately, so this experiment cannot measure a causal effect of teacher review on end-to-end accuracy.

**Decision.** Keep compact JSON as the reliability baseline. VMV recovered the cost of inventing the spelling here, but a generic self-check failed to catch any VMV draft error. The next test should give both teachers just the first conflicting example from each flagged line and allow one model-authored repair. Count that extra exchange, score every unresolved row and keep the learner blind. Report the automatic check as a separate intervention. This would test whether targeted feedback helps while preserving the measured cost advantage.
