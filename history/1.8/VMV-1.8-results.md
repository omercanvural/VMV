# VMV 1.8 · Can a stranger learn the dialect?

**Yes, when feedback identifies individual mistakes.** Eight founding pairs developed different dialects at the 256-operation scale. Each sender then worked with two new, randomly initialized neural receivers. All 16 replacements learned to execute the commands from six yes-or-no answers per attempt. They received no dictionary, grammar, translations or weights from the original pair.

The behavior depends on feedback. A single bit judging the entire six-part answer left every replacement below the learning target. In a follow-up, a single bit judging one known position allowed 10 of 16 to reach it. This comparison holds the number of feedback bits constant and changes what the bit refers to.

## What actually came out of the experiment

The input `333333` and the following two messages illustrate the same previously unseen six-operation program. The first replacement in each pair was trained with six checks.

| Sender | Message | Receiver | Prediction | Correct result |
|---|---|---|---|---|
| Pair 1800 | `239097v` | 1800 | `222002` | `222002` |
| Pair 1801 | `027235` | 1800 | `232222` | `222002` |
| Pair 1801 | `027235` | 1801 | `222002` | `222002` |

For pair 1800, `239` and `097` are single operation symbols. Here the suffix `v` assigns the first operation to positions 4 and 5 and the other operation to the remaining positions. Pair 1801 left this form unmarked. Its two-symbol convention expresses the same program with different words and order.

The eight full-vocabulary pairs produced eight different dictionaries, six different sets of argument orders and four different choices of which patterns need endings. All settled on four marked forms out of nine. All 16 founding receivers across the two vocabulary sizes passed their held-out tests. The construction assumes a known message boundary, one word per distinct operation, and at most one suffix. With two two-word patterns, two three-word patterns and three four-word patterns, this family needs at least four markers across the nine forms to resolve the competing bare patterns. The 4.11 average reflects this constraint. A simple hand-shortened control also achieved it.

## Feedback experiment

Each row below uses 256 operations, eight independently developed dialects, and two replacements per dialect. The budget was 43,200 attempts per receiver. The target was 95% exact accuracy on three consecutive validation checks, measured every 432 attempts. The median includes successful runs only. Final accuracy includes every run.

| Feedback per attempt | Bits | Target hits | Median attempts | Correct final tests | Accuracy |
|---|---:|---:|---:|---:|---:|
| Six correct answers | 12 | 16/16 | 3,024 | 193,536 / 193,536 | 100% |
| Six position checks | 6 | 16/16 | 4,320 | 193,536 / 193,536 | 100% |
| One known position, follow-up | 1 | 10/16 | 16,632 | 184,472 / 193,536 | 95.32% |
| Whole-command verdict | 1 | 0/16 | — | 163 / 193,536 | 0.084% |

The known position cycles from 1 through 6 on an agreed schedule. This requires a shared counter. With a whole-command verdict, one negative response gives no indication which positions failed. A uniform independent guess has a 1 in 4,096 chance of matching all six outputs. The experiment establishes the effect within this learner and budget. A different training algorithm might make better use of sparse feedback.

For 21 operations, six checks and full answers each yielded 16/16 successful replacements and perfect final accuracy. The known-position follow-up reached 9/16 and 96.67% final accuracy. The whole-command condition reached 0/16 and 0.196% final accuracy. The smaller task also exposed long delays in some runs.

## Does the learner need the actual message?

For the 256-operation six-check receivers, accuracy before learning was 0.081%. Giving the trained model a different message from the same structural pattern reduced accuracy to 0.138%. Switching to the next pair's dialect, with the intended computation unchanged, gave 0.091%. Restoring its learned dialect gave 100%. These controls show that the receiver depends on specific learned words and conventions.

All 16 also completed two sequential held-out commands with both intermediate and final states correct. This reuses the same task and operations. At the validation threshold the receivers were still imperfect, with 98.61% pooled test accuracy. They reached 100% by the end of training.

The numerical bound checks every operation and starting value, plus routing across all permitted final symbols for each of the nine learned patterns. The minimum correct operation probability times the minimum correct routing mass was at least 0.98889 across these 16 final networks. A product above 0.5 suffices for a unique winner in this model. This is a floating-point check for valid commands in this family. Malformed strings, different architectures and other tasks lie outside it.

## Is it faster?

All five comparisons below used the same 256-operation training streams, six binary checks, model family and initializations. CPU times are for the observed local implementation, including sending and learning. The 1.7 rows were retrained on the 1.8 schedule.

| Spelling | Symbols | Hits | Median attempts | Mean attempts | Slowest success | Median CPU | Final accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|
| VMV 1.8 | 4.11 | 16/16 | 4,320 | 5,751 | 24,624 | 81.3 ms | 100% |
| VMV 1.7 | 4.33 | 16/16 | 4,752 | 4,698 | 5,184 | 90.4 ms | 100% |
| Renamed 1.7 | 4.33 | 14/16 | 4,752 | 4,659 | 5,616 | 90.9 ms | 98.99% |
| Short 1.7 | 4.11 | 16/16 | 4,752 | 7,101 | 28,080 | 88.9 ms | 100% |
| Six explicit words | 6.00 | 16/16 | 3,888 | 4,158 | 4,752 | 75.8 ms | 100% |

The 1.8 median beat 1.7 by one validation interval. In paired runs, 1.8 reached the target earlier eight times, tied five times and took longer three times. One slow run lifted the mean by enough to reverse the comparison. Mean training CPU was 108.0 ms versus 95.4 ms. The explicit format had the lowest median and mean. With only eight dialects and paired replacements, the evidence does not support a general speed advantage.

## Communication and startup costs

Forming each 256-operation dialect used 55,728 messages, including 10,368 probes, and 254,952 command symbols. Median CPU time was 1.00 s per pair. These costs precede any replacement training. The fixed controls assume their conventions already exist. Their original development costs are outside this comparison.

The median six-check replacement needed 17,760 command symbols for 1.8, 20,592 for 1.7 and 23,328 for explicit. Under a fixed-width accounting convention this gives 250,560, 285,120 and 256,608 total bits respectively. Each compact symbol costs 9 bits, with 3 framing bits per message. Explicit commands use six 8-bit symbols and fixed framing. Each attempt adds 12 answer bits and 6 feedback bits. Starting states are public. This is an estimate of communication, with no packet headers or network latency. Formation alone costs another 4,009,176 bits per full-size dialect under the convention documented in the code.

## Text tokenization

The protocol treats a three-digit code as one symbol. Ordinary text tokenizers charge differently. These figures average the 756 isolated 256-operation test messages per seed, excluding framing, initial states and any agreement on spellings.

| Representation | o200k_base | cl100k_base | Qwen 3.5 |
|---|---:|---:|---:|
| VMV 1.8 as invented | 4.070 | 4.072 | 10.868 |
| VMV 1.8 with frequent words shortened | 3.614 | 3.641 | 7.587 |
| VMV 1.7 as supplied | 3.767 | 3.794 | 7.738 |
| VMV 1.7 with frequent words shortened | 3.776 | 3.813 | 7.755 |
| Short 1.7 with frequent words shortened | 3.604 | 3.638 | 7.579 |

Random word choices put many common operations behind three-digit spellings. In an exploratory analysis, the 21 most frequent operation IDs from training received one-letter spellings. This preserved each learned program and improved text costs. The same adjustment also worked for the hand-shortened grammar. A shared spelling table would be required for text exchange. The token counts do not measure inference latency.

## What the experiment can establish

The project adapted the receiver-replacement question from [GlossoGen](https://arxiv.org/abs/2609.01491) to a bounded VMV experiment. The sender is an adaptive categorical policy that learns from game feedback. The receiver is a small supervised attention network with a built-in preference for length, final symbol and positional routing. The experiment supplies the task semantics, the ability to compare operations for equality and the allowed changes to word order and endings. Both sides begin without English pretraining.

The eight seeds reuse the same 756 test programs with 16 sampled starting vectors each. Counts are repeated executions, not independent discoveries. The models exhibit learned communication within this task. These measurements cannot identify a model's private thoughts or demonstrate a universal language. The next useful test is whether periodically replacing the listener during formation reduces the slowest learning times without sacrificing compactness.
