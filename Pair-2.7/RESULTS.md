# VMV 2.7 · Can models teach one another new rules?

**Compact JSON delivered the most correct rules per 1,000 tokens in this pilot.** VMV had the lowest total token count at the tested batch size. It also lost three of 24 handoffs. The 100% result belongs to a separate symbolic system whose behavior is completely reproducible with ordinary code.

[Inspect the handoffs offline](Pair-2.7.html) · [Methods and reproduction](README.md) · [Model study plan](handoff/PLAN.md) · [Symbolic study plan](PLAN.md)

## 1. Two language models, four ways to teach

GPT-6.3 Astra and GPT-6.2 Sol each taught the other the same 12 rules under four formats. Each role and format used a fresh session, 16 in total. Nobody updated weights. The teacher saw 12 examples per rule. The learner saw the teacher's literal final answer and eight new triples per rule, without the examples or any target outputs. All 12 rules shared one prompt per role. A successful handoff requires all eight answers to match.

| Format | Astra teaches Sol | Sol teaches Astra | Exact handoffs | Correct digits | o200k tokens | Exact per 1k | Qwen3 tokens | Exact per 1k |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Compact JSON | 12/12 | 12/12 | **24/24** | 192/192 | 2,522 | **9.52** | 3,838 | **6.25** |
| Python | 11/12 | 12/12 | 23/24 | 188/192 | 2,622 | 8.77 | 3,938 | 5.84 |
| Terse English | 11/12 | 12/12 | 23/24 | 191/192 | 2,624 | 8.77 | 3,940 | 5.84 |
| VMV | 11/12 | 10/12 | **21/24** | 186/192 | **2,408** | 8.72 | **3,580** | 5.87 |

JSON had more successes at lower cost than both English and Python. Against VMV there is a tradeoff. VMV used 114 fewer o200k tokens (4.5%) and 258 fewer Qwen3 tokens (6.7%) across both directions. With the same totals, VMV would need 23 successful handoffs to beat JSON on exact rules per 1,000 tokens on both tokenizers.

This is a small paired study. The 24 handoffs reuse 12 tasks in opposite directions. The 192 digit decisions share rules, prompts and sessions. There was one batch per direction and format. The sample cannot establish a stable ranking, and the format effect is confounded with sampling variation. The models were asked to use no tools. There were no retries or corrections. Scoring is reproducible from the messages. Regenerating those messages may give different outcomes.

### A failure traced to the teacher

In rule 4 the correct VMV text is `XZYdiXklC`. When X equals Z, the result should use Y through the map 0312. The Astra teacher instead sent `XZXpiXklC`, using X through 3012. On input 131, the right answer is 2 and the transmitted rule says 0. The Sol learner correctly followed that incorrect lesson on all eight queries.

| Format | Teacher correct over all 64 triples | Learner matched the transmitted rule on all 8 tests |
|---|---:|---:|
| VMV | 23/24 | 22/24 |
| Terse English | 24/24 | 23/24 |
| Compact JSON | 24/24 | 24/24 |
| Python | 23/24 | 24/24 |

The reverse VMV handoff failed on rules 3 and 9 at the learner. The English error was at the learner on rule 2. The Python teacher sent an incorrect rule 11. The complete [case records](handoff/scores.json) show the transmitted expression, its outputs, the learner's outputs and the reference. [Prompts](handoff/prompts) and [final answers](handoff/responses) are archived.

### Where VMV saved tokens

Each rule compares two distinct variables for equality, then applies one of two permutations to a digit. All formats received that same family and a matched worked example. VMV also needed a 16-letter mapping at both ends. We verified by enumerating compatible branches that the 12 examples uniquely determine each rule's behavior in the stated family, though equivalent spellings can exist. This tests inference and teaching within a supplied grammar. No model had to discover the grammar.

| Per direction on o200k | Teacher prompt | Lesson generated | Learner prompt including lesson | Learner reply | Total |
|---|---:|---:|---:|---:|---:|
| VMV | 616 | 80 | 461 | 47 | 1,204 |
| JSON | 545 | 180 | 489 | 47 | 1,261 |
| Python | 546 | 204 | 514 | 47 | 1,311 |
| English | 547 | 203 | 515 | 47 | 1,312 |

The teacher's VMV output used 55.6% fewer tokens than JSON. Teaching the format consumed most of that saving. With ideal correct messages for the first rule alone, VMV would cost **440** versus **315** for JSON. Recounting the first N correctly spelled rules, VMV first became cheaper at **9 rules on o200k** and **7 on Qwen3**. Only N = 12 was actually run through the models. See the [raw counts](handoff/tokens.json).

Counts sum the four experimental texts above, including both sides of delivering the lesson. They omit platform scaffolding, hidden reasoning and transport overhead. These are visible text counts from two external tokenizers, not billed usage, measured model compute or latency. Qwen3 was a tokenizer only. One English teacher also sent the experiment coordinator an unsolicited progress note with a duplicate solution. It was not forwarded to the learner. Including its text adds 251 o200k or 302 Qwen3 tokens to English, for totals of 2,875 or 4,242. The ranking of the top two on efficiency is unchanged.

### Arbitrary functions are a different problem

For the [1,024 random tables](runs/arbitrary.json) from the earlier construction, the 123-character VMV expression averaged 67.62 o200k tokens versus 18.60 for a hexadecimal table. Encoding the same table directly using the 16 VMV roots averaged 14.95. On Qwen3 the three means were 77.87, 28.32 and 15.39. This exploratory comparison counts representations alone. A compact structured rule is useful when the function has structure to exploit. For random tables, storing the outputs directly won.

## 2. Symbolic invention without retraining

**The learned components made no measurable difference here.** The three 2.6 readers predict exactly the same primitive tables. Substituting direct arithmetic for those predictions reproduced nine result files byte for byte, including the invented spellings, questions, replies, faults and stress cases. Both recipients asked identical questions on each rule. We therefore have 192 distinct main tasks and two repeated transfers per task. The [replacement check](ablation.py) is part of the release.

The symbolic agents searched an explicit space of equality conditions and transformed variables. They retained definitions in session memory, with no changes to the 2.6 weight files. The model pilot above never received the symbolic solver.

- **Inference.** On 96 tasks, three sensors used different hidden permutations and at most one sensor was faulty. The search recovered all 1,152 held-out single-fault answers from 28 examples per task. A single sensor and the four-clean-example baseline each got 768. The 24 configurations per task where all three decoded values differ have no target. Matching a teacher there measures agreement only.
- **Invention.** Each of 96 problems forbade one output on 24 random triples. No target rule was supplied. A valid new rule had to obey the restrictions, use every coordinate, produce each digit at least eight times and differ from named ancestors. All 96 succeeded. In 12 conversations of eight turns, the teacher rotated and used the preceding name in 74 of 84 eligible definitions. Reuse here means a reference in the spelling.
- **Teaching.** Both a direct definition and active questions gave exact behavior for all 192 rules. The latter matched all 20,342 unqueried cells across the 384 transfers, counting repeats. The mean was 11.03 questions rather than 38.75 in fixed order. A guess after four questions was correct on only 6 of 192 rules. Both methods got every step right in 6,528 streamed calls per method across recipients. Each rule had 16 six-step messages and one 257-step message per recipient.

### Efficiency and failures

A direct definition and acknowledgment averaged **7.64 o200k tokens**. Active questioning averaged 24.05, including announcement and acknowledgment. Checking the proposed spelling cost 30.61 including the dialogue. The direct method took a median 0.18 ms of process CPU time per installation, active inference 21.04 ms, and invention 6.59 ms on this run. These timings describe Python operations only.

| Full traffic per recipient, o200k | One call | Four calls | Sixteen calls |
|---|---:|---:|---:|
| Resend the short expression each time, with previous names available | **15.54** | 62.02 | 247.91 |
| Send definition and acknowledgment before use | 18.33 | 50.24 | 177.88 |
| Define on the first call, then use its name | 16.33 | **48.24** | **175.88** |
| Infer by active queries | 34.74 | 66.65 | 194.29 |

Every call includes six inputs and six results. Combining definition with first use is an exploratory variant. It saved 29.1% at 16 calls versus resending the same short rule. These costs assume shared protocol knowledge. They cannot be compared directly to the LLM token totals.

**Newcomers.** A fresh reader lacked an earlier name in 148 of 384 sessions. Sending the shortest by character count of an expanded expression, dependency chain or packed table restored all 384 transfers. The introductory lesson and acknowledgment averaged 11.43 o200k tokens.

**One changed answer.** Question-only inference missed the exact table in all 96 random one-cell changes and all 96 changes deliberately placed at an unqueried input. Ten random cases had no surviving candidate. The others returned wrong proposals. When the teacher checked the proposed spelling against all 64 outputs, it repaired all 192. A follow-up used 169 short updates and 23 complete tables. This requires the teacher to know the entire intended rule. It cannot repair a teacher's own misunderstanding of the task.

**Harder invention.** With a forbidden result on every input, the original one-choice search solved **0/96**. One fixed-coordinate split solved **37/96**. A later bounded search that chose successive equality tests solved 96/96 on those tasks and 96/96 on a fresh seed. On the fresh batch, 58 used two tests and 38 used three. Both recipients executed every definition correctly. This shows what expanding a programmed search can achieve. It provides no evidence the LLMs invented a new grammar.

[Main records](runs/summary.json) · [Costs](runs/cost.json) · [Newcomers and repairs](runs/extra.json) · [Dense tasks](runs/depth.json) · [Reproduction steps](README.md)

## Decision

Use compact JSON as the baseline for current general models on this task. Keep VMV as an experimental encoding for repeated communication. The next useful test is a larger, predeclared set of fresh, independently batched handoffs at several batch sizes with a short native code baseline and metered model usage. The present sample does not show a general reasoning or compute advantage.
