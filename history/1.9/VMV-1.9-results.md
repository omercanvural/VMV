# VMV 1.9 · Six generations of teachers

**All 16 lineages survived six handoffs.** For the 256-operation dialects, the best tested training recipe got 60 of 64 new receivers to the learning target within 4,320 attempts. All 64 reached it by 6,912. The median was 3,456. The same recipe also got 60 of 64 to the deadline on the original dialects.

The practical gain was shorter messages with similar learning speed. Better practice accounted for most of the improvement in early learning. Older readers struggled when the spelling changed.

## What passed from one generation to the next

Start with the eight saved VMV 1.8 pairs at each of two vocabulary sizes. Call their languages G0. A new receiver starts with random weights, sees a command and six starting values and makes six guesses. Each guess gets one yes-or-no signal. No translations, grammar, previous weights or operation definitions are passed to the learner.

When the learner can execute the commands, a compiler reads its learned operation and routing scores together with the messages it heard. It constructs the inverse mapping needed to send commands. Promotion also checks coverage of the public task inventory and patterns. The receiver has a built-in preference for length, the last word and positional routing. The compiler knows the permitted form family. These constraints matter.

Every one of the 96 promotions reproduced the preceding teacher's dictionary and rules exactly before edits. No retries were needed. Separate trial learners then tested three possible changes and an unchanged candidate. The inherited version won 28 times. An edit won 68 times. A choice could combine shorter spellings, a different word order or a reassigned ending. The dialects were frozen before measuring newcomer performance.

The 256-operation teachers took a median of 6,912 attempts to qualify for promotion. Reading accurately and being able to teach every operation are different milestones. Across both vocabulary sizes, promotion used 387,072 examples and selection used 9,289,728 examples in 1,536 trial learners. Those development costs are separate from the cost of teaching an existing dialect.

## How quickly can a stranger pick it up?

Success means at least 95% exact validation accuracy at three consecutive checks. All six answers must match. Checks occur every 432 attempts. The full-vocabulary deadline of 4,320 comes from the previous experiment. The maximum budget is 12,960.

Each row compares eight fresh starts on each of eight lineages. We pair the starting weights and training streams across dialects. Results are clustered by lineage. The 64 starts do not represent 64 independently invented languages. Failed starts count as 12,960 for the time summaries, and success counts are shown separately.

| Main study, 256 operations | By 4,320 | By 12,960 | Median | 90th percentile | Final exact test |
|---|---:|---:|---:|---:|---:|
| G0 · random practice | 32/64 | 58/64 | 4,536 | 11,232 | 99.35% |
| G6 · random practice | 33/64 | 59/64 | 4,320 | 9,072 | 99.35% |
| G0 · coverage | 50/64 | 57/64 | 3,888 | 12,960 | 99.20% |
| G6 · coverage | 56/64 | 58/64 | 3,888 | 12,528 | 99.22% |
| G0 · coverage and recovery | 50/64 | 64/64 | 3,888 | 6,912 | 100% |
| G6 · coverage and recovery | 56/64 | 64/64 | 3,888 | 6,912 | 100% |

**Coverage** begins with 864 ordinary examples. The teacher then prioritizes underrepresented operations and starting states, keeping the nine patterns balanced. On G6 this raised the early count from 33 to 56. **Recovery** softens learned preferences and restarts the optimizer after 4,320 and 8,640 attempts. This timing means recovery cannot explain early gains. It helped the six stragglers who missed the overall budget with coverage alone.

With coverage and recovery, G6 improved the early success count in five lineages and tied in three compared with G0. With random practice, results were mixed. For the chart in the interactive lab, we use the four starts per line that were tested at every generation. That matched subset has 32 starts. It avoids comparing different samples as the generation changes.

## A separate test for slow starters

After the main results, we screened eight receiver settings on development cases using G0. We then ran 768 more sessions with new seeds, the same task splits, frozen dialects and no further language selection. The adjusted full-vocabulary learner uses a lower learning rate and smaller, gradually decaying updates to its final-symbol weights. Both arms use coverage and recovery.

| Follow-up, 256 operations | By 4,320 | Median | 90th percentile | Slowest | Median teaching CPU |
|---|---:|---:|---:|---:|---:|
| G0 · standard | 51/64 | 3,888 | 6,912 | 6,912 | 73.5 ms |
| G6 · standard | 58/64 | 3,888 | 4,320 | 6,912 | 72.7 ms |
| G0 · adjusted | 60/64 | 3,456 | 3,888 | 6,912 | 68.0 ms |
| G6 · adjusted | 60/64 | 3,456 | 3,888 | 6,912 | 68.2 ms |
| Six explicit words · adjusted | 64/64 | 3,456 | 3,456 | 3,888 | 65.6 ms |

All G6 adjusted receivers reached the target, with 99.38% pooled held-out accuracy at 4,320 attempts and 100% at the final budget. The explicit control was more consistent. The G6 median was 3,456 attempts, or 14,208 command symbols and 20,736 feedback bits. The receiver also emits guesses, and it observes starting states. These figures exclude message framing.

Timings cover sending and learning through the threshold, excluding validation, testing, logging and constructing practice schedules. The complete 12,960-example coverage schedule took a separate median 76.8 ms to prepare in the follow-up and was reused across the paired arms. In the main full-vocabulary study, complete random schedules took 28.8 ms and coverage schedules took 78.2 ms for G6. The CPU measurements depend on this implementation and hardware. Fewer interactions need not reduce total compute.

## The smaller vocabulary gave a different result

For 21 operations, the previous target deadline was 1,728 attempts. In the main study with coverage and recovery, 41/64 original-dialect learners met it versus 33/64 at G6. The adjusted follow-up gave 41/64 versus 32/64. All 64 adjusted G6 learners did reach the target by 6,048 attempts. Isolated token costs rose from 2.430 to 2.441. Keep the original small dialect if early acquisition is the priority.

## Compactness and compatibility

The 256-operation dialects averaged 4.070 isolated o200k_base tokens per message at G0 and 3.603 at G6, an 11.5% saving. Most of the saving occurred at G1, which averaged 3.602. The number of native symbols stayed at 4.11. More frequent operations acquired one-letter names. The test uses 756 held-out messages per lineage, without headers, shared context, feedback or version labels.

An original reader averaged 99.98% on G0 and only 8.55% on G6 without retraining. Even the readers trained on G5 averaged 64.07% when switched directly to G6. A sender and receiver should agree on vocabulary size, lineage and generation.

For example, with six starting values of 3, one of the unseen programs in line 1800 went through these spellings.

| Generation | Message | Intended result |
|---|---|---|
| G0 | `239097v` | `222002` |
| G1–G2 | `l097` | `222002` |
| G3–G6 | `097Av` | `222002` |

The G0 reader predicts `222222` when given `097Av`. A newcomer trained on G6 predicts `222002`. The optional migration tool can convert that archived command back to `239097v`. It requires the stored conventions and is separate from all learning and evaluation paths.

## Limits and verification

This is a bounded experiment in six-channel execution. Each of the two scales reuses the same 756 held-out program meanings, with 16 starting vectors per program per run. All probes, promotions and evaluations use synthetic data. The results concern the defined action families and receiver architecture. They do not establish language-independent reasoning or reveal a model's internal language.

We audited all 96 promotions from saved weights and regenerated incoming messages, checked the learning logs from 2,112 main and 768 follow-up sessions, and compared 100 archived checkpoints against direct inference. Selected training runs were replayed. The offline lab matched 21,168 Python predictions. The archive migration test passed 592,704 source and destination checks, including same-version conversions.
