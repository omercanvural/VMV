# VMV 2.2 · How much clarification does an old reader need?

**One exchange after an example, or two from scratch.** This held for all 18,800 trials in which older readers had to express a previously unavailable action. Each exchange consisted of one short VMV question and one short VMV answer. A fixed routine asked on behalf of the reader. No reader received an updated dictionary or retraining.

The result depends on a small world. A word transforms a single input digit from 0 to 3 into an output in the same range. Once the example and the answers have covered those four inputs, they describe the entire behavior. The achievement here is that frozen readers could use their own familiar actions to reproduce that behavior inside new commands. The experiment does not establish open-ended learning, autonomous question formation or a model's internal language.

## One exchange in full

An archived 1.7 reader in lineage 1800 encountered `991` inside `l991`. The six positions changed from `312223` to `113331`. By trying familiar actions in place of `991`, the routine located the positions affected by the word. Those positions showed the effects of inputs 2 and 3.

| Participant | VMV message | What the message does |
|---|---|---|
| Reader | `014` | Requests outputs for 0 and 1 |
| 2.1 speaker | `10` | Returns 1 for 0 and 0 for 1 |

The reader could now reproduce all four outputs by executing `e` followed by `w`. It used the sequence in four new commands. For example, `991sz` changed `110333` to `222110`. The reader then forgot the temporary binding.

## New actions outside the reader's vocabulary

We used 80 frozen readers with 21 familiar actions, ten readers in each of eight lineages spanning VMV 1.7 through 2.0. Each faced the other 235 possible actions in random order. We varied the spelling, position, surrounding actions, input and command pattern. The same underlying task was paired across readers within each lineage.

| Inputs revealed by the example | Trials | Compatible new actions after the example | More exchanges needed |
|---:|---:|---:|---:|
| 1 | 11,890 | 54–62 | 1 |
| 2 | 4,570 | 11–16 | 1 |
| 3 | 1,930 | 2–4 | 1 |
| 4 | 410 | 1 | 0 |

The compatibility column comes from a separate diagnostic that enumerated the 235 possibilities after the trials. It was never shown to the reader. Every question corresponded to real ambiguity. The routine needed **0.978 exchanges on average**. Repeating all 18,800 trials without an example produced the same sequences in exactly two exchanges each.

The readers used two familiar actions in 11,920 trials, three in 6,400 and four in 480. Every sequence matched the target on all four inputs. All 75,200 new commands passed, including a check of every possible input at every position. The six positions act independently, so this also checks all 4,096 starts per command. The eight lineages contribute 1,880 distinct underlying tasks. The 18,800 outcomes are paired measurements.

## What counts as efficient?

One exchange costs two isolated o200k_base tokens, one per message. We tested every legal question and answer. The word is already in focus. Naming a synthetic focus separately adds one token. Counts exclude chat headers, transport framing and local computation.

| Starting point for a new action | Mean exchanges | Mean clarification tokens | Mean tokens including initial evidence |
|---|---:|---:|---:|
| Example already observed | 0.978 | 1.96 | 9.07 if sent specifically for teaching |
| Only the focus word supplied | 2 | 4 | 5 including the word |

**Use the example when it is already available. Otherwise ask two direct questions.** A command plus its starting and final vectors costs 7.11 tokens on average in this panel. A shorter conversation can cost more tokens overall.

The protocol limits each reply to three unencoded output digits. That gives at most 64 answers for one fixed question. Identifying any of 235 or 256 possibilities with certainty therefore requires at least two exchanges from scratch. `014` and `234` attain that bound. A larger reply or a packed four-entry definition would change the bound. The bound applies to this protocol only.

### Cost inside the reader

The reader searches for a familiar sequence by running batches of candidates through its prediction interface. If two inputs must end differently, any partial sequence that merges them is impossible. Discarding these sequences preserved all 18,800 results.

| Search measure | Original search | With pruning |
|---|---:|---:|
| Mean candidates | 1,649.97 | 371.48 |
| Median candidates | 462 | 231 |
| Maximum candidates | 5,271 | 1,407 |
| Mean CPU time per search | 0.760 ms | 0.304 ms |
| Median CPU time per search | 0.279 ms | 0.204 ms |

This is **77.5% fewer candidate evaluations**. A candidate is a six-position prediction in a vectorized batch. Timings are Python process CPU measurements on this machine, alternating the order of the two searches. They exclude dialogue, locating positions and final execution. The original complete identification step took a median 0.670 ms before optimization. Locating the affected positions costs 21 substitutions per start, and using the sequence costs another two to four network steps. No end-to-end LLM speedup was measured.

## New names for existing actions

The larger panel tested 176 frozen readers with all 256 actions. Every trial introduced a new spelling with no semantic ID. Exact transfer required both a unique correct match and all 24 output digits correct across four unseen commands. Each condition had 45,056 trials across eight lineages with 2,048 underlying tasks.

| Method | Mean exchanges | Correct unique matches | Exact four-command transfers |
|---|---:|---:|---:|
| Example alone | 0 | 1,034 | — |
| Example and one-bit questions | 4.892 | 44,917 | — |
| Example and random pairs, up to eight rounds | 2.972 | 44,521 | — |
| Example and single-input questions | 2.450 | 44,917 | — |
| Example and targeted pairs | 1.591 | 44,917 | 44,896 |
| Example and up to three requested outputs | 0.977 | 44,917 | 44,896 |
| Same rule on independently seeded fresh commands | 0.980 | 44,945 | 44,922 |
| No example, two targeted pairs | 2.000 | 45,056 | 45,035 |

A dash means transfer was not scored for that comparison. A forced guess from the initial surviving candidates was correct 3,557 times. We added three-output questions after the initial pair test, then generated fresh commands disjoint from both the initial test and the historical corpus. The new names may recur with different meanings across independent trials.

On the fresh set, 888 trials used no question and 44,168 used one. There were 107 abstentions, four wrong unique matches and 23 additional execution failures. The result was **99.70%** exact transfer, or 44,912 passes under the stricter all-starts check. From scratch the two-round approach passed 99.95%, equal to the same readers executing familiar spellings on the original trials. Filtering on an example can discard a correct candidate if the old network mishandles its context.

| Frozen generation | Trials | Two questions from scratch, original tasks | At most one after an example, fresh tasks |
|---|---:|---:|---:|
| 1.7 | 2,048 | 2,048 | 2,048 |
| 1.8 | 2,048 | 2,048 | 2,048 |
| 1.9, G0–G5 | 12,288 | 12,280 | 12,241 |
| 2.0 | 2,048 | 2,048 | 2,048 |
| 2.0 B6 | 2,048 | 2,048 | 2,048 |
| 2.1 free, G0–G5 | 12,288 | 12,281 | 12,244 |
| 2.1 guarded, G0–G5 | 12,288 | 12,282 | 12,245 |

If only the next command matters, the routine can stop when every plausible word predicts the same six digits. This gave 45,030 correct executions, including 12,590 with no question. In 39,000 correct executions, more than one spelling remained possible. Agreement on one command is weaker evidence than learning the word.

## Actual changes between 2.0 and 2.1

The eight 2.0 readers recovered **169 of 169 changed word assignments** across the eight freely evolved 2.1 lineages. The primary historical test used 6,048 commands, each at 16 starts. To avoid giving away which words had changed, every operand was clarified independently from scratch. This cost 44,352 exchanges for 22,176 word occurrences, or 7.33 exchanges per command. The measurements below reuse each clarified command at the 16 starts.

| Difference from 2.0 | Before clarification | After word clarification |
|---|---:|---:|
| Word assignments only | 38,210 / 96,768 · 39.49% | 96,768 / 96,768 · 100% |
| Word assignments and grammar | 15,070 / 96,768 · 15.57% | 40,602 / 96,768 · 41.96% |

Removing all word changes in advance while keeping the evolved grammar gave exactly 40,602 correct executions. Word clarification removed the vocabulary errors. The remaining errors come from interpreting the grammar.

A second failure appeared when an output depended on a neighboring digit. With the neighbor held at zero, the questions accepted all 2,048 misleading matches. Across all neighbor values, only 8,192 of 32,768 outputs were correct. This protocol needs a way to challenge its assumption that each position acts independently.

## Scope and next test

The old networks lack a dialogue interface. We added a fixed routine that chooses questions and temporarily keeps the answers. The speaker responds from its frozen network. The experiment generator knows the original dialects to construct stimuli and score predictions. No spelling-to-meaning list, translation table or trained update is supplied to the reader. The routine does rely on the shared question format, a known focus, four possible inputs and old command patterns. The answers collectively expose the whole four-entry function.

The next experiment should keep these word questions fixed and let readers ask which positions a word controls. Score it on the same 6,048 historical commands, charging for focus selection and all additional messages. The relevant starting point is 41.96% exact execution.
