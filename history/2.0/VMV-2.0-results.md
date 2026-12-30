# VMV 2.0 · Can older readers understand it?

**Only partly.** When 48 frozen VMV 1.9 readers saw the same 2.0 spelling within their lineage, they executed **49.61%** of commands correctly. Just **3 of 48** cleared 95%. A sender that already knows the reader’s version can reach **99.985%** by using that reader’s original spelling. Neither test changed a reader’s weights.

For new lineages, protecting earlier spellings at every handoff worked much better. All 48 frozen readers in a separate six-generation experiment cleared 95%. The price was little vocabulary change and no measurable token saving over the founder.

## What the reader actually saw

The first example in the offline lab starts with six digits of 3. The intended result is `010000`. All four spellings below express that intention in their own dialect of line 1800.

| Generation | Native spelling | Prediction on the same 2.0 text, `m130` |
|---|---|---|
| G0 | `155130` | `111111` |
| G1 and G2 | `m130v` | `111001` |
| G3 and G4 | `m130` | `010000` |
| G5 and G6 | `b130` | `010000` |

The example uses seven independently saved full-budget readers. A different spelling can work for one starting state and fail on another. In the main panel, all six readers in a lineage executed the same 2.0 text correctly for every possible starting state on only **289 of 6,048** program and lineage combinations.

## Frozen historical readers

Each case requires an exact match on all six outputs. Each reader faced 756 held-out programs with 16 starting vectors per program. The main panel has six archived readers per lineage across eight lineages at each vocabulary size. G0 is the founder dialect. G6 is the final dialect from VMV 1.9.

| Delivery to the 256-operation main panel | Exact | Readers ≥95% | Mean of each line’s lowest score |
|---|---:|---:|---:|
| Final dialect G6 | 36.30% | 1/48 | 8.58% |
| One historical dialect selected by spelling agreement | 59.37% | 17/48 | 12.87% |
| One VMV 2.0 spelling per lineage | 49.61% | 3/48 | 22.30% |
| Sender uses each reader’s own version | 99.985% | 48/48 | 99.94% |

The selected historical dialect beat VMV 2.0 on average. VMV 2.0 did better for each line’s weakest reader on average, which the search prioritized. Direct 2.0 delivery passed 288,043 of 580,608 cases. Version matching still produced 86 errors. The original readers occasionally misapply their own language.

| Independent checks | Readers | Same 2.0 text | Version matched |
|---|---:|---:|---:|
| VMV 1.7 | 8 | 0.11% | 100% |
| VMV 1.8 | 16 | 22.97% | 100% |
| VMV 1.9, independently trained G0–G6 in line 1800 | 7 | 35.42% | 100% |
| VMV 1.9, other lines receiving line 1800’s text | 42 | 0.18% | — |

The last row reuses part of the main panel. Different lineages assign words independently. Even a known generation is insufficient without the lineage and vocabulary size.

## How much can the language evolve?

The seven historical generations shared a canonical spelling for only 197 of 6,048 commands. VMV 2.0 retained all 197. A sender can group readers by matching spellings, which would reduce 42,336 individual deliveries to **20,395 distinct messages** if each group could share one transmission. This excludes routing, handshakes and metadata.

In a separate experiment we restarted each lineage at G0. Every proposed edit had to preserve at least 97% of sampled training spellings and 96% of development spellings against **every** earlier generation. The final B6 spelling went to the six preceding frozen readers per line.

- Mean exact accuracy reached **98.97%**. The weakest reader scored **96.69%**. Eight original archived G0 readers scored 98.37% on B6.
- Ten of 48 handoffs adopted vocabulary swaps across seven lines. No word-order or ending change passed selection. Just 119 of 6,048 held-out messages changed.
- The new branch averaged 4.070 tokens, equal to its founder. It cannot repair the historical G1–G6 readers retroactively.

## How quickly did newcomers learn?

Every learner began with random weights. It saw a message and six starting digits, guessed six results, and received six correctness bits. Each format had 64 starts paired across the eight lines. The target was at least 95% exact validation accuracy for three consecutive checks, one every 432 examples.

| 256 operations | Tokens per message | By 4,320 | Median trials | 90th percentile | Slowest |
|---|---:|---:|---:|---:|---:|
| Founder G0 | 4.070 | 64/64 | 3,456 | 3,888 | 3,888 |
| Previous G6 | 3.603 | 63/64 | 3,456 | 3,888 | 6,912 |
| VMV 2.0 | 3.687 | 59/64 | 3,456 | 3,888 | 6,912 |
| Protected B6 | 4.070 | 64/64 | 3,456 | 3,888 | 4,320 |
| Six explicit words | 5.151 | 64/64 | 3,456 | 3,456 | 3,888 |

All 64 VMV 2.0 learners reached the target by 6,912 trials. At the full 12,960-trial budget they missed six of 774,144 test cases. The explicit control learned more consistently. VMV 2.0 used 28.4% fewer isolated o200k_base tokens than explicit commands and 2.3% more than G6. Its native symbol count stayed at 4.11.

**Practice schedule.** In a separate confirmation, prioritizing rare operations from the first example and updating twice per batch reduced the VMV 2.0 median from 3,456 to **3,024** trials. The 90th percentile fell from 3,888 to 3,456. The number reaching the deadline fell from 61 to 60 of 64. Median sending and training CPU rose from 70.2 to 83.4 ms. Preparing the complete practice schedule took another 79.9 or 83.0 ms respectively, shared across formats. These timings exclude evaluation and are hardware dependent. Keep the standard schedule when computation or consistency matters.

**Smaller vocabulary.** With 21 operations the main panel averaged 47.17% on the same 2.0 text and 100% with version matching. At 1,728 trials, 41 of 64 VMV 2.0 newcomers qualified versus 28 for G6, 46 for G0 and 64 for explicit commands. The protected branch accepted no edits at this size, so its perfect score shows the effect of leaving the language unchanged.

## How to use the result

Agree on vocabulary size, lineage and generation before exchanging commands. If the generation is unknown, the sender can refuse to emit a command unless the archived versions agree on its spelling. For future generations, preserve the core and measure each proposed change against all supported readers.

The task measures a specialized neural reader executing six independent operations. It cannot show what language an LLM thinks in or whether general reasoning improves. The 64 starts share eight lineages. Treat these as descriptive measurements of this benchmark.

**Run history.** The temporary workspace containing an earlier exploratory trial was cleared before packaging. This report uses only the rebuilt run from the saved archives. The earlier trial gave 46.12% direct accuracy, 99.25% on its protected branch and 62/64 newcomers by the deadline. Candidate choices and learner seeds differ. Both trials led to the same recommendation.
