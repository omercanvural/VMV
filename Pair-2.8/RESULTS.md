# VMV 2.8 · Two models chose the same spelling

**Keep compact JSON as the default for now.** VMV 2.8 got 45 of 48 transfers right, one more than JSON. Once the spelling was agreed, VMV used 8.0% fewer o200k tokens. Including the work of inventing and testing the spelling, VMV cost 153.33 tokens per correct transfer versus 124.23 for JSON. Neither reached 100%.

[Explore each handoff](Pair-2.8.html) · [Study plan](PLAN.md) · [Reproduce the comparisons](README.md) · [Full scores](scores.json)

## What the models chose

GPT-6.3 Astra and GPT-6.2 Sol independently turned the same four practice rules into identical 12-character messages. They kept the six fields of the JSON input in order, removed punctuation, and left the permutations as digits. The meaning and allowed operations were frozen from the 2.7 handoff study.

| Representation | Same example rule |
|---|---|
| Compact JSON | `["X","Y","Z","2031","X","1320"]` |
| VMV 2.7 | `XYZlrXklC` |
| Model-selected VMV 2.8 | `XYZ2031X1320` |

Read `XY` as the comparison. If X equals Y, use Z to index 2031. Otherwise use X to index 1320. Indexing starts at zero. With input 112, the two ones match, so take position 2 of 2031. The answer is 3.

In each direction the partner decoded four rules, kept or revised the convention, and sent four new ones back. All four candidate lessons decoded perfectly on their four practice rules. Sol’s shorter guide was retained verbatim by Astra. It won the preset tie-break on guide plus practice messages. The one-token difference between the two copies of that guide came from the different examples.

The models chose the spelling and the guide. The researchers supplied a fixed rule family and ordered JSON tuples for practice, a strong cue to retain field order. Agents used fresh contexts, with previous messages relayed explicitly. The byte-level agreement shows that both independently chose the same compression of this prompt. It does not establish autonomous grammar invention, a persistent learned language or internal reasoning in VMV.

[Original proposals and exchanges](design) · [Selection and development cost](design/selection.json)

## Fresh model-to-model transfers

We generated 24 new rules and split them into batches of 4, 8 and 12. We excluded the practice rules, worked example and 2.7 targets. Both models taught each batch to the other in each format. That gives six matched pairs of batches and 48 directed handoffs per format. The experiment used 30 isolated model sessions, six for design and 24 for evaluation.

The teacher saw 12 labeled examples per rule. The learner received the literal teacher answer, format guide and eight unseen triples per rule. Neither saw a solution key. No retries, weight updates or external decoder entered the scored exchange. All eight answers had to be right. An independent exhaustive check tried all 15,552 candidate formulas per task. Each demonstration set identified exactly one behavior over all 64 input triples.

| Batch size | VMV exact | JSON exact | VMV o200k | JSON o200k | VMV Qwen3 | JSON Qwen3 |
|---|---:|---:|---:|---:|---:|---:|
| 4 | 7/8 | 6/8 | 1,104 | 1,134 | 1,564 | 1,594 |
| 8 | 15/16 | 16/16 | 1,672 | 1,822 | 2,556 | 2,706 |
| 12 | 23/24 | 22/24 | 2,252 | 2,510 | 3,560 | 3,818 |
| **Total after design** | **45/48** | **44/48** | **5,028** | **5,466** | **7,680** | **8,118** |

The two formats both succeeded 42 times. VMV alone succeeded three times, JSON alone twice, and both failed once. Astra teaching Sol scored 22/24 in VMV and 21/24 in JSON. Sol teaching Astra scored 23/24 in both. VMV got 377/384 individual answers right, JSON 373/384.

**The accuracy difference is one handoff.** The two directions share tasks and each batch shares one prompt. There were no repeat draws on the same prompts. Different batch sizes had different rules. The observations do not establish that the new notation improves underlying accuracy or that a particular batch size makes models reason better. The tasks changed since 2.7, so comparing the headline accuracy percentages across releases would confound format and difficulty.

[Cases](cases.json) · [Exact experimental prompts](prompts) · [Final model responses](replies)

## Why the seven misses happened

| Diagnostic | VMV | JSON |
|---|---:|---:|
| Valid rule spelling | 48/48 | 48/48 |
| Teacher correct on all 64 inputs | 46/48 | 45/48 |
| Learner faithful to the sent rule on eight inputs | 47/48 | 47/48 |
| End-to-end success | 45/48 | 44/48 |

Five failures came from teachers sending an incorrect rule. The learners followed all five faithfully. For instance, on the first four-rule task Astra sent `XZY3021Y3102`. The first permutation should have been 3201. An example already in the teacher prompt, `1210`, means input 121 must produce 0. Because X and Z match and Y is 2, the sent rule predicts 2.

The other two failures came from a learner applying a correct rule incorrectly in the 12-rule batch. One occurred in each format. No answer was corrected before scoring.

An exploratory check compared every teacher message to the 12 examples it received. It flagged all five incorrect rules and zero correct ones. This follows from the unique-behavior constraint used to generate these tasks. Rejection alone would leave VMV with 45 correct, two rejected and one wrong handoff. It would leave JSON with 44 correct, three rejected and one wrong handoff. Actual retries and their costs remain untested.

[Contradictory examples and encoding controls](controls.json)

## How much did the spelling cost?

All model prompts and final replies in the study count, once per endpoint. A generated lesson appears in the teacher response and the learner input. JSON is the existing baseline. It incurs the usual prompt costs but no research and development charge. VMV incurs the whole two-direction design exercise once, including the unsuccessful alternatives. The four independent texts in each handoff were encoded separately.

| Stage | VMV o200k | JSON o200k | VMV Qwen3 | JSON Qwen3 |
|---|---:|---:|---:|---:|
| Teacher prompts and examples | 2,514 | 2,388 | 3,720 | 3,594 |
| Teacher replies | 372 | 720 | 564 | 912 |
| Learner prompts including lessons | 1,956 | 2,172 | 2,970 | 3,186 |
| Learner replies | 186 | 186 | 426 | 426 |
| Design | 1,872 | 0 | 2,192 | 0 |
| **Total** | **6,900** | **5,466** | **9,872** | **8,118** |
| Tokens per correct transfer after design | 111.73 | 124.23 | 170.67 | 184.50 |
| **Tokens per correct transfer including design** | **153.33** | **124.23** | **219.38** | **184.50** |

These are visible experimental text counts. They exclude hidden reasoning, platform messages and any billing or infrastructure overhead. Qwen3 was used as a second tokenizer only. Neither count measures latency or compute. [Per-message counts](tokens.json) are included.

### Conditional estimate for repeated use

If a future workload repeated the exact six-batch mix, token volumes and success rates, a single design expense would be spread across more successes. Under those assumptions VMV first costs less **per correct transfer** at four complete repetitions, or 192 attempted transfers per format. At that point the projected o200k costs are 122.13 versus 124.23 per success.

Only one repetition was measured. If the accuracy advantage disappears and both formats deliver equal numbers of successes, VMV would need five repetitions on o200k and six on Qwen3 to spend fewer tokens in total. Neither projection is a measured crossover.

## Was the spelling itself the best compression?

We also encoded the same 24 correct targets in one direction, preserving the three batch boundaries. This exploratory control measures lesson text only. It does not rerun the models or count instruction cost.

| Encoding | o200k | Qwen3 |
|---|---:|---:|
| VMV 2.7 letter pairs | 161 | 161 |
| VMV 2.8 model-selected spelling | 186 | 282 |
| VMV 2.8 as one JSON string per line | 213 | 309 |
| Three-field JSON array | 264 | 368 |
| Six-field JSON array used in the test | 360 | 456 |

The older VMV spelling was shorter on these particular tokenizers. The models chose to expose the digits directly. A JSON string carrying that same body narrows the gap to 27 tokens. We have no measured decoding accuracy for the two alternative JSON layouts here. A claim about all JSON formats would go beyond the comparison.

## Decision and next test

The predeclared rule required at least as many correct handoffs and lower total tokens per success on both tokenizers, including design. VMV met the accuracy requirement and missed the cost requirement. Keep the existing JSON baseline.

A useful follow-up is to let each teacher check its own rule against the examples before sending it, allow one revision and charge for every checking and repair message. Keep rejected or unanswered tasks in the denominator. The principal question is whether the five preventable teaching errors can be caught by the models themselves at a lower total cost than JSON with the same option.
