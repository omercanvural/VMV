# VMV 2.1 · Three fixed operations and six generations of change

**A small core can support a changing language. It does not make new spellings transparent to older neural readers.** On the 256-operation benchmark, eight original VMV 2.0 readers averaged **97.44%** exact execution after guarded evolution and **15.57%** after free evolution. Each reader kept its original weights. A separate interpreter reached 100% using three learned rules from each reader plus explicit information about the current message format.

## What the three words do

Each operation takes a digit from 0 to 3 and returns a digit in the same range. The three rows show the result for each possible input. The spellings in the last column belong to lineage 1800.

| Operation | 0 | 1 | 2 | 3 | Word |
|---|---:|---:|---:|---:|---|
| Cycle | 1 | 2 | 3 | 0 | 238 |
| Swap 0 and 1 | 1 | 0 | 2 | 3 | 249 |
| Map 3 to 2 | 0 | 1 | 2 | 2 | 061 |

Chaining these rules produces all 256 possible transformations. Starting with the identity, the shortest recipes average 6.25 operations and the longest uses 10. Dropping the cycle, swap or merge leaves 4, 128 or 24 transformations respectively.

**Three is minimal for this task under composition alone.** At least one rule must merge different inputs. Such a rule cannot appear in a chain that produces a permutation because later operations cannot undo the merge. A single permutation generates only its own powers, which commute. The full set includes permutations that do not commute, so at least two permutation generators and one merging rule are needed. This argument is specific to the four-state task. The interpreter still has fixed framing, composition and routing conventions.

## How much could evolve?

The study started from eight saved VMV 2.0 lineages. Only three word assignments were protected in each line. All 253 remaining word assignments and the nine ordering and ending rules were eligible for edits. Six successive teachers per line learned through six correctness signals per command. A compiler recovered each teacher’s dictionary and grammar before selection. Candidate changes came from a programmed search over spellings, orders and endings. Trial learners and token costs influenced selection.

| At the sixth handoff | Free selection | Guarded selection |
|---|---:|---:|
| Handoffs adopting edits | 36/48 | 12/48 |
| Word assignments changed from the founder, summed over eight lines | 169 | 36 |
| Forms with new word order, summed over eight lines | 24 | 0 |
| Forms with changed ending | 27 | 0 |
| Test messages with changed spelling | 5,432/6,048 | 195/6,048 |
| Isolated tokens per command | 3.603 | 3.687 |

Guarded selection required edits to achieve at least 96% exact execution on 432 development cases for each preceding reader, including the original 2.0 model. Free selection had no such check. Fewer than one in thirty guarded test messages changed spelling. Nearly nine in ten changed under free selection.

## Can real older readers understand the final command?

Each reader saw 756 held-out program meanings with 16 starting vectors per program. All six output digits had to match. Readers received one identical spelling per lineage without version detection, updates or translations. Each row uses the original inference path.

| Frozen readers | Count | Guarded | Free |
|---|---:|---:|---:|
| VMV 1.7 | 8 | 0.15% | 0.14% |
| VMV 1.8 | 8 | 22.18% | 5.69% |
| VMV 1.9, G0–G5 | 48 | 48.16% | 16.22% |
| VMV 2.0, original shared dialect | 8 | **97.44%** | **15.57%** |
| VMV 2.0, separate protected branch B6 | 8 | 21.69% | 5.50% |
| Earlier VMV 2.1 readers in their own branch | 48 per branch | **99.06%** | **48.97%** |

All eight original VMV 2.0 readers cleared 95% for guarded commands. None cleared 95% for free commands. Among earlier 2.1 readers the corresponding counts were 48 and 4. The guard protects direct ancestors. It cannot recover dialects that had already diverged.

For example, the original command `m130` became `q130v` in free lineage 1800. Starting from `333333`, the original reader returns `111221` on the new spelling. The correct answer is `010000`.

## What the interpreter adds

The interpreter reads the three relevant action rows from an old model, using the known word slots for that lineage and generation. It discards the rest of the model's learned dictionary and positional routing. It builds a deterministic table by composition, then uses a transmitted definition sheet or a self-contained numeric representation to select and route operations. Its output on the example is `010000`.

All 80 archived readers provided usable primitives. With a matching sheet, the interpreter executed every tested command correctly. The same 100% held on a separate stress test with six new forms per free lineage and 4,032 held-out program and lineage combinations. The unassisted VMV 2.0 score on that stress test was 0.61%. Reusing stale 2.0 definitions on free messages yielded 15.57% even with the interpreter. Weights did not change in any of these tests. **The interpreter supplies real knowledge about the language. Its accuracy is a software compatibility result.**

## How quickly can a newcomer learn?

Eight random starts per lineage gave 64 paired learners per format. There was no English pretraining. The native learner received only the command, the starting digits and one correctness bit per output. Success required at least 95% validation accuracy at three consecutive checks, 432 trials apart. The full budget was 12,960 trials.

| Format | By 4,320 | Median trials | 90th percentile | Slowest | Median CPU to target |
|---|---:|---:|---:|---:|---:|
| VMV 2.0 | 60/64 | 3,456 | 3,888 | 6,912 | 73.8 ms |
| Free 2.1 | 62/64 | 3,888 | 3,888 | 6,912 | 76.2 ms |
| Guarded 2.1 | 60/64 | 3,456 | 3,888 | 7,344 | 73.3 ms |
| Six explicit words | 64/64 | 3,456 | 3,456 | 3,888 | 68.6 ms |

All learners eventually qualified. Free learners missed 9 of 774,144 final cases. The other formats missed none. Free evolution improved the deadline count by two but raised the median number of examples. These paired starts share eight lineages. They do not establish a general speed advantage.

**Reduced curriculum.** With the interpreter already provided, a new learner needs 12 primitive input and output associations. All 64 mastered them in 24–84 practice commands, with a median of 48 and median training CPU of 2.77 ms. This uses a different task and stopping rule. It excludes the interpreter, dictionary receipt, compilation and routing. Comparing 48 with 3,456 as an end-to-end training speedup would be misleading.

## Which format should travel?

| Format | Average isolated o200k_base tokens per original command |
|---|---:|
| VMV 2.0 | 3.687 |
| Free 2.1 body alone | 3.603 |
| Free 2.1 with full sheet spread over 756 commands | 3.971 |
| Free 2.1 with update spread over 756 commands | 3.662 |
| Self-contained packed number | 3.751 |
| Simple inline route plus operation IDs | 4.667 |
| Six three-digit literals | 6.000 |

The full sheet costs 278 tokens. A change list averages 44.125 tokens and assumes both sides already have the same base sheet. At this message mix the free spelling becomes cheaper than the packed form at about **1,879 commands from a cold start** or **299 with a shared base**. Counts exclude message boundaries, feedback and setup negotiation. Costs vary by lineage, workload and tokenizer.

The packed form for the opening example is `1014389`. After the main study we tested the packed representation on 12,992 additional meanings, 64 for each of 203 repetition patterns. All round-tripped and executed correctly with a supplied interpreter. The average was 3.541 tokens on that different distribution. A decimal encoding can carry the information compactly without proving a neural model will infer its meaning.

## Decision

For unchanged VMV 2.0 readers, use guarded evolution within the right lineage. For an environment that can run the interpreter, use packed commands for short exchanges and a shared sheet for long sessions. Keep old profiles for unrelated dialects. Free evolution still fails the goal of reliable unaided comprehension. This study covers a bounded execution task and says nothing about an LLM's internal language.
