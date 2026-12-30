# VMV 2.6 · Can accuracy survive longer messages?

**Three readers got every output right on the million-step tests.** The useful finding is why this can extend to other lengths. Every local operation has a small enough input space to check exhaustively. Once those checks pass, an explicit interpreter can compose the operations and preserve the links between uncertain values. For this grammar, expression length and memory depth have no fixed mathematical limit. The four-digit local vocabulary is finite and the computer still needs enough memory.

[Run the lab and reproduce the measurements](README.md) · [Exactness argument and limits](THEORY.md) · [Plan written before scoring](PLAN.md)

## The error that matters

The message `YYaaXXZXaaXhhCC0dbbcc` starts with an unknown digit, either 0 or 1. The first step saves the digit and leaves it unchanged. The second step compares it with the saved copy, returning 0 for equality and 1 otherwise. Both copies refer to the same unknown, so the only possible final answer is 0.

| Method | First output | Final output | Wire reply |
|---|---|---|---|
| Enumerate every concrete history | {0,1} | {0} | db |
| Preserve the link in a 4 × 4 relation | {0,1} | {0} | db |
| Remember two separate sets | {0,1} | {0,1} | dd |

The third method invents a possibility. It pairs a current 0 with a saved 1 even though that history never occurred. This happened on **2,870 of 209,475** exhaustive short messages and **229 of 1,920** mixed trials. The linked reader made zero such errors.

## What was learned

Each frozen VMV 2.5 reader supplied the outputs of all 256 two-letter unary words, plus the first output of two existing grammar routes, ab and eb, for each pair of candidate digits. All three recovered 1,024/1,024 unary outputs and 32/32 route outputs.

A new 50-parameter network chooses which of those two routes to use. It embeds the comparison digits with shared weights, squares their coordinate differences and scores the two choices. This structure makes operand order irrelevant. A flat 3,364-parameter control instead sees all four digits as one-hot vectors and predicts an output digit directly.

Each learner saw the same 600 batches of 64 draws with replacement from 144 training tuples per seed. Training provided a binary judgment on the sampled result. Equal candidate outputs carried zero weight for the comparator. No full expressions or streams entered training. Final weights were used throughout. The 112 withheld tuples include 64 with an unseen ordered comparison. Their reversed pairs were represented in training, so the comparator's symmetry helps directly.

| Seed | Comparator on 112 held out | Flat control on 112 held out | Comparator on all 256 | Flat control on all 256 |
|---|---:|---:|---:|---:|
| 2601 | 112 | 71 | 256 | 215 |
| 2602 | 112 | 76 | 256 | 220 |
| 2603 | 112 | 78 | 256 | 222 |

The two approaches have different structures, targets and parameter counts. These results show the benefit of the supplied structure on this task. They cannot isolate a general advantage of VMV training. Comparator training used 0.62–1.07 process CPU seconds per seed, excluding prior training, loading and setup. A fresh fit reproduced the stored weights, predictions and scores for both models on all three seeds.

Python stores each network's hard predictions and reuses them as tables. The browser recomputes the comparison decisions from the learned weights and checks them against those tables. Parsing, table composition, input framing, save and return operations, and exact propagation of possibilities are programmed. The networks did not learn to implement a stack. This release does not test autonomous rule invention or a general model's internal language.

[Training curves and checkpoint hashes](runs/training.json) · [Local checks](runs/local.json) · [Training code](train.py)

## Whole-message accuracy

An exact trial requires the correct set of digits at **every** step, including intermediate answers. The independent [reference interpreter](oracle.py) keeps concrete digits and entire stacks. The compact reader groups current digits by the saved digit for the active level. All three readers produced the same correct local rules, so these are replications on shared examples.

| Test | Linked reader | Control with separate sets |
|---|---:|---:|
| One comparison rule, all valid patterns and supports at lengths 1–3 | 209,475 / 209,475 | 206,605 / 209,475 |
| 320 distinct expressions × 6 lengths | 1,920 / 1,920 | 1,691 / 1,920 |
| Individual prefixes in the mixed tests | 117,120 / 117,120 | — |

The short test covers seven balanced frame patterns with all 15 possible nonempty sets at each position and at initialization. It checks 621,225 prefixes. The identical compiled tables were checked once for this test. Mixed programs have 1, 2, 4, 8 or 16 conditionals and randomly chosen unary words. Mixed streams have up to four open saves and 1 to 257 steps. The flat control with linked memory got 670, 698 and 700 whole mixed trials right respectively. The browser reproduced all 5,760 mixed reader traces and rejected all 23 malformed examples. Python rejected the same cases.

[Short test and counterexamples](runs/short.json) · [Mixed summary](runs/mixed.json) · [Every mixed trial](runs/mixed.csv) · [Controls](runs/controls.json)

## How far the tests went

All 72 planned runs matched their independently generated targets. The total covers three tasks, eight sizes per task and three readers. The largest cases for each task are shown below. CPU times cover Python input decoding, execution and output construction after compilation. They exclude training and test generation.

| Task at 1,000,000 steps | Maximum saved levels | Saved relation payload | Process CPU time |
|---|---:|---:|---:|
| Read data and retain the previous digit on a marker | 0 | 0 bytes | 0.81–0.88 s |
| Return 500,000 stored trits in reverse order | 500,000 | 1,000,000 bytes | 2.03–2.64 s |
| Compare linked unknowns after nested saves | 500,000 | 1,000,000 bytes | 1.85–2.27 s |

A saved level uses two bytes on this machine. These figures omit array capacity, interpreter objects, input and output buffers. They measure the compact interpreter, not the speed of an LLM. Two separate compilation tests chained one million unary transformations and nested 100,000 conditional expressions. Every reader returned all 64 local outputs correctly in each test.

Additional checks covered 1,048,576 images of a set under a relation and 393,216 packed comparisons. A further million-step reversal used 375,001 independently uncertain trits with two possible values each and 124,999 with three. The possible saved strings number 2^375001 × 3^124999. The interpreter recovered every expected set without enumerating those strings. This checks individual output sets, without recovering a joint distribution over entire replies.

[Timing and output digests](runs/stress.csv) · [Expression depth](runs/depth.csv) · [Additional checks](runs/additional.json) · [Environment](runs/machine.json)

## Can new spellings express genuinely different rules?

An exploratory follow-up constructed 1,024 different random functions of three digits. Each was expressed with the existing words and 15 conditionals, with no new symbols or training. All three readers matched **1,024/1,024 functions on all 64 inputs**. The same construction covers all 2¹²⁸ possible local functions. This is a count of representable tables, not a count of concepts learned.

A second test used six sequences whose values jointly identify each of 729 positions. All three readers returned 4,374/4,374 complete traces correctly and distinguished all 729 positions. For any larger finite sequence, the sender can mark a different position using the same save and return operations. The position is supplied in the message. The [construction](THEORY.md) also shows why reversal requires memory that grows with length.

[Exploratory code](expansion.py) · [Results](runs/expansion.json)

## Token cost

Each entry is the average combined input and output token count per step on 320 programs. The contiguous input includes the complete expression, delimiter, initial support and all frames. The reply is encoded separately. The framed column sends each expression operation, delimiter, initial support, two-letter frame and single-letter reply separately. All 277 possible individual payloads cost one token on both tested tokenizers. Chat templates, instructions and transport overhead are excluded.

| Steps | o200k_base | Qwen3-0.6B | Individually framed, both |
|---:|---:|---:|---:|
| 1 | 38.72 | 40.06 | 46.47 |
| 6 | 7.48 | 7.76 | 9.41 |
| 7 | 6.59 | 6.84 | 8.35 |
| 31 | 2.43 | 2.58 | 3.43 |
| 64 | 1.81 | 1.92 | 2.69 |
| 257 | 1.36 | 1.46 | 2.17 |

Longer streams amortize the program. A short instruction can be expensive. Qwen was used for tokenization only. No Qwen inference, comparison against natural language or model latency measurement was performed here.

[Token totals](runs/token_summary.json) · [Per-message counts](runs/tokens.csv) · [Counting code](cost.py)

## Where accuracy breaks

Changing just one output of the identity word from 0 to 1 made **4,096 of 4,096** outputs wrong on a deliberately persistent sequence. This is a counterexample to tolerating even a small primitive error universally. It does not estimate the average impact of a random fault.

The useful next test is to have an independent speaker construct a correct short rule from examples, then give it to a reader without a dictionary update. Score unseen inputs and charge for all teaching and clarification messages. That would measure the step from reliable execution to creating and transmitting a new meaning.
