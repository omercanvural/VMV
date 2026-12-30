# VMV 2.4 · Can a model learn when to ask?

**Yes, within the VMV task.** Three small models trained from random weights learned to request missing information and use the replies. Given an unfamiliar speaker, they executed **95.66%** of commands exactly across seven historical generations. The programmed reader remained more accurate and cheaper to run. Charging a modest price for questions saved just **0.11%** of clarification traffic.

## Same operands, different speakers

Open Pair-2.4.html at pair 9 with seed 2401. Both speakers present the same operand values, `232103`. The model starts by requesting `9`. Each two-character group below contains the model's question followed by the speaker's reply.

| Speaker | Dialogue before stopping | Model output | Expected |
|---|---|---|---|
| A | `9W 7K 8B` | `032123` | `032123` |
| B | `9Z 7f 8N` | `321032` | `321032` |

With the high price, the same executor's decision policy skips every question and produces `111111` for both. The choice of price matters even when the ability to interpret replies is unchanged.

## What the learner had to discover

The model had 19,897 parameters, including one cross-attention block. No pretrained weights or English examples were used. The environment provided the boundaries between words, the current focus and the question alphabet. A speaker answered questions about the active word's behavior and which words control the six output positions. The model chose which question to ask and when to stop in each focus. It received no dictionary, decoded route or examples of an optimal question order.

Training proceeded in stages. The executor got one yes/no judgment per sampled output digit. Decision networks then trained against exact output reward minus the cost of clarification. The training simulator could try all subsequent actions on partially filled conversations. Each new evaluation started empty with frozen weights. The framing, feedback and protocol were engineered. This experiment measures learned behavior within them. It does not establish spontaneous language invention, an internal language of thought or general reasoning gains.

## Primary comparison on the same 144 commands

Each of 72 pairs uses the same operands twice. The second speaker changes the assignment so every correct output digit changes. Both commands must pass for the pair to count. Here word effects were supplied, isolating grammar. The 144 tasks are shared by all models.

| Receiver | Exact with complete replies | Both sides correct | Exact when choosing questions |
|---|---:|---:|---:|
| Programmed decoder | 144/144 | 72/72 | Fixed procedure |
| VMV seed 2401 | 118/144 | 46/72 | 118/144 |
| VMV seed 2402 | 136/144 | 64/72 | 136/144 |
| VMV seed 2403 | 130/144 | 58/72 | 130/144 |
| Qwen3 0.6B Q4_K_M | 0/144 | 0/72 | Separate subset below |
| Qwen3 0.6B Q8_0 | 0/144 | 0/72 | Not measured here |

All three standard VMV policies requested exactly the full set of legal grammar replies on these cases and stopped, averaging two exchanges or four clarification tokens. **384/432 commands** and **168/216 pairs** passed across the three seeds. Removing the evidence or giving the other speaker's replies produced **0/432** exact outputs in each control. The responses affected execution. Collecting every reply did not guarantee accurate interpretation.

The Qwen numbers come from **archived VMV 2.3 local inference**, with matching targets verified. No Qwen inference was repeated for 2.4. Qwen received instructions in English, two demonstrations and compact replies. The VMV learners received extensive task-specific training and structured inputs. The gap is specific to these setups. Each archived Qwen run used 27,024 logical prompt and output tokens. These include instructions and output, so they cannot be compared directly to VMV clarification payloads.

### Matched online question test · exploratory

In the 108-command subset where Qwen Q4 actually chose its own questions, the archived model completed 55/108 dialogues, including both members of 12/54 pairs. A programmed decoder executed the complete ones. All three standard VMV learners completed 108/108 dialogues, or 54/54 pairs each. Their own executors then got 89, 102 and 99 commands correct, respectively. Qwen saw raw demonstrations of the question policy in this condition. The online comparison and direct execution comparison measure different abilities.

## Generations and efficiency

We replayed eight VMV 2.1 lineages with evolving vocabulary and rules. Each generation used the same 756 programs per lineage and 16 starting states per program. We tested one frozen reader per seed across all generations, with no retained translations between commands. This tests compatibility with archived speakers. It does not measure improvement by successive generations of learners.

| Generation | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Exact across seeds | 96.18% | 95.49% | 95.55% | 95.57% | 95.22% | 95.21% | 96.42% |

The models executed 1,943,962 of 2,032,128 runs correctly, with all 7,451,136 individual word uses correct. The remaining failures occurred during grammar execution. These counts include repeated programs and shared tests across seeds. They are not independent observations.

| Generation 6 policy | Exact commands | Mean clarification tokens |
|---|---:|---:|
| Programmed, ask everything | 100% | 18.67 |
| Learned, free | 96.42% | 18.57 |
| Learned, 0.04 per exchange | 96.42% | 18.55 |
| Learned, 0.35 per exchange | 73.97% | 17.07 |

The standard price saved 0.11% of traffic versus free and 0.64% versus asking everything. The high price saved 8.05% versus free at a cost of 22.45 percentage points. Token counts include both sides of clarification only. Command, output, scope, local stop, transport and training are excluded. In a separate control where every operand agreed, the standard models correctly stopped without any grammar question on 6,982, 8,192 and 2,750 of 8,192 examples each. Their willingness to skip needless questions varied widely.

## How well does it transfer?

The split excluded all 59 distinct historical and paired routes. Of 4,623 remaining routes, 3,700 went to training, 461 to development and 462 to testing. Of 256 possible word functions, the corresponding counts were 192, 16 and 48. Historical meanings can overlap training. A separate challenge combined only the 48 held-out meanings with the 462 held-out routes, 32 draws each.

| Seed | Fresh commands correct | Exact rate |
|---|---:|---:|
| 2401 | 13,573/14,784 | 91.81% |
| 2402 | 14,722/14,784 | 99.58% |
| 2403 | 14,678/14,784 | 99.28% |

All three resolved every word in this challenge. Seed 2401 issued two invalid requests. An exploratory breakdown found that three possible grammar reply characters, `k`, `s` and `y`, never appeared in training. With familiar characters the models passed **42,960/44,160** trials (97.28%). With an unseen character they passed **13/192** (6.77%). Only two fresh route patterns produced that subgroup. On the paired benchmark, every model failed all eight commands containing an unfamiliar reply. A model can combine familiar symbols while still lacking a reliable way to interpret a new symbol.

### Shorter commands · exploratory

We kept the weights fixed and aligned shorter masks with the rightmost output positions. For every legal route of length two through five we drew 32 examples from the withheld meanings. Combined exact scores were 192/192 at two positions, 1,152/1,152 at three, 7,104/7,104 at four and 51,132/51,840 at five (98.63%). All 708 failures, including 31 invalid requests, came from seed 2401. These shorter masks only used familiar characters. Six remains the maximum width.

## Training and computation

The development pilot used seed 101. The planned runs use final weights, with no selection among the three seeds. Each standard model trained on 921,600 sampled focus examples across four loops. Word execution first reached 95% in the recorded development checks at 19,200 examples in every run. Grammar execution reached that threshold at 38,400, 76,800 and 76,800 examples. The autonomous grammar policy of seed 2401 never reached 95% on its development checks.

Measured process CPU time for the four primary loops was 44.25, 47.55 and 43.46 seconds. These include development checks and exclude setup, other prices and final tests. Across seeds, median single-command CPU times for the grammar benchmark were 1.22–2.02 ms with dialogue, 0.149–0.205 ms given replies and 0.015–0.016 ms for the programmed decoder given replies. Each median covers 432 calls after warmup on one CPU thread. Speaker generation and transport are excluded. This is a local implementation comparison. No matched Qwen training or speed comparison was performed.

## Next experiment

Keep the five questions and the same training budget. Compare a single arbitrary character per reply with a representation built from reusable smaller symbols. Hold out entire combinations, rotate which symbols are withheld, and charge for every payload token. The useful target is reliable transfer to new replies without losing the current communication budget.

See README.md for reproduction, PLAN.md for the primary design, EXTENSION.md for the follow-up and runs/ for all checkpoints, learning curves, aggregate tables and trial records.
