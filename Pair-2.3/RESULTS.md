# VMV 2.3 · Can a reader ask about grammar?

**The programmed routine recovered every historical command. Qwen3 0.6B could ask some of the questions, but did not reliably use the answers on its own.** These are different results. The old networks supplied predictions while a program chose questions and assembled the commands. In the Qwen follow-up, the language model itself chose each question.

## What changed since 2.2

In VMV 2.2 the reader could discover what each word did, yet only 41.96% of commands executed correctly when the grammar also changed. The missing information was where to apply each word. VMV 2.3 asks which positions depend on a group of words. The speaker substitutes actions with known outputs and observes its own behavior. Three possible questions, `7`, `8` and `9`, identify the source of each of six positions. Each question and reply is one alphanumeric character. The action core and model weights remain unchanged.

Consider `q074v` with start `110033` from lineage 1800. The original 2.0 reader produced `000123`. Once the two words were resolved, it produced `000003`. Then it asked `7` and received `F`. This says that the second position uses the second word, and all other positions use the first. The old reader executed `m074mmmm` and returned the correct result, `300000`. The grammar cost two payload tokens on top of eight for the two word clarifications.

## Frozen-reader experiment

The primary comparison reused the 6,048 historical commands and 16 starting states per command from 2.2. We reran the old conditions and checked every lineage against its original scores. All eight 2.0 readers reproduced those baselines exactly.

| Evidence supplied to the 2.0 readers | Exact executions | Accuracy |
|---|---:|---:|
| Original message | 15,070 / 96,768 | 15.57% |
| Word clarification | 40,602 / 96,768 | 41.96% |
| Word and grammar clarification | 96,768 / 96,768 | 100% |

Across 80 frozen checkpoints spanning 1.7 through 2.0, the same programmed procedure passed 967,680 of 967,680 executions. These readers share ancestors, and ten readers per lineage saw the same underlying programs. The larger panel checks compatibility across checkpoints. It does not supply 967,680 independent tests of language learning.

We independently checked four inputs at every position of every native command, which covers all 4,096 starts because positions act independently. Separate substitute words and starting values also recovered every historical rule from the speakers. A synthetic enumeration checked all 4,682 legal assignments of two to six operands to six positions. That enumeration tests the encoding and its inverse, separate from the neural trials.

### Exchange and token costs

The public six-position format and the active word are already known. Each exchange includes one question and one reply. We counted both payloads with o200k_base and the locally loaded Qwen tokenizers. The old numeric exchange `014` followed by `10` costs two tokens on o200k_base and five on Qwen3. The new character form costs two on both. Boundaries, transport headers, original commands and states are excluded.

| Method | Grammar exchanges on 6,048 commands | Mean per command |
|---|---:|---:|
| Ask about one operand at a time | 16,128 | 2.67 |
| Ask about groups, the default | 12,096 | 2.00 |
| Optional packed route for five or six operands | 10,752 | 1.78 |
| Remember the nine rules during each stable session | 144 | 0.024 |

With the default questions, 1,344 commands needed one exchange, 3,360 needed two and 1,344 needed three. The optional mode uses the same interventions at the speaker, then sends two digits representing the complete rule. This changes the work done locally. It saves a trip on the longer commands.

**Starting with no bindings costs 18.67 additional tokens per command on average.** This includes the 44,352 two-token word exchanges plus the grammar traffic. In a stable session the routine remembers 256 temporary word bindings and nine rules per lineage. Then 4,360 of 6,048 commands need no clarification and the mean falls to **1.40 extra tokens per command**. This version uses a session cache built from answers. No external translation list or training is needed. The cost of finding substitute words and executing the recovered command is outside the token count. The experiment establishes communication cost, with no claim of faster end-to-end reasoning.

### What happens when the speaker changes?

In a deliberate stress test, each position moved one step to the right. Cached grammar yielded 2,810 correct executions out of 96,768, or 2.90%. Asking again restored all of them.

A second test used all 56 ordered changes between different historical speakers. We kept word assignments current and carried over the previous speaker's grammar when a form was shared. New forms were resolved from scratch. The two speakers shared 318 forms across those transitions, of which 232 had changed routing.

| Strategy | Correct executions out of 677,376 | Grammar exchanges per switch |
|---|---:|---:|
| Reuse shared rules | 383,239 · 56.58% | 5.82 |
| Check the first answer and refresh on mismatch | 587,180 · 86.68% | 14.11 |
| Relearn the full grammar | 677,376 · 100% | 18 |

The first-answer shortcut missed 74 of the 232 changes. For a known change of speaker, spending about four extra exchanges per switch to refresh all nine rules was worthwhile here.

## Direct Qwen3 experiment

We ran Qwen3 0.6B locally through llama.cpp b11541. The Q4_K_M model's SHA-256 matches the exact file used in Pair 1.2. A Q8_0 conversion served as a higher-precision control. Both used greedy decoding, seed 42 and disabled reasoning mode. The prompt and benchmark differed from Pair 1.2, so the scores are not a longitudinal comparison.

Each of the 72 historical forms generated a pair of commands. Both members had the same list of operand values. In the second, every position selected the next operand cyclically. Adjacent operand values differed, so every correct output digit had to change. We supplied the operand values to remove vocabulary lookup as a source of errors. The two demonstrations were fixed before scoring. The executing model received no decoder.

### Question selection and execution are separate tasks

In the primary question test, every history contained only correct past exchanges. The model had to output `7`, `8`, `9` or `0` to stop. There were 432 decision opportunities across 144 dialogues. The Q4 model stopped on every one. Its 144 correct decisions were all final stops. The Q8 model had 144 correct decisions and 0 fully correct dialogues.

For the execution tests, we supplied all the required evidence even after an incorrect question. The model had to emit six digits from 0 through 3. Each informed prompt had two demonstrations. The no-answer condition was a guess without demonstrations. These are diagnostic controls, not identical prompts with just one field changed.

| Evidence | Q4 exact out of 144 | Q8 exact out of 144 | Q4 / Q8 pairs both correct out of 72 |
|---|---:|---:|---:|
| No reply | 2 | 3 | 0 / 0 |
| Compact replies | 0 | 0 | 0 / 0 |
| Six visible bits per reply | 0 | 0 | 0 / 0 |
| Explicit route | 0 | 0 | 0 / 0 |

On compact replies Q4 produced the first demonstration's output 127 times and the second demonstration's output 17 times. On explicit routes it copied the first output in all 144 trials. On compact replies Q8 copied the first example in all 144 trials. For Q4, removing the two worked examples on the final 36 explicit-route cases gave 2 correct. A Q4 literal copy control with the same output constraint passed 36 of 36. This distinguishes the ability to produce six digits from the ability to apply a route.

The compact execution prompt cost an average of 181.67 Qwen input tokens plus six generated digits. A two-token VMV exchange does not describe the cost of prompting a general language model. Q8 reused identical prompts within each condition. Both models are charged logical token counts. Their different weight conversions and thread counts make wall-clock comparisons inappropriate.

### Letting Qwen ask on its own

After the primary test, we tried two prompts on the final two lineages. A shorter English prompt got 30 of 108 decisions right and completed no dialogue perfectly. A raw sequence of worked examples without English got 88 of 108 decisions and 18 of 36 complete sequences right. The examples explicitly demonstrate the policy for each operand count. The prompts also differ in formatting and information, so the difference cannot be attributed to removing English alone.

We kept that raw prompt unchanged and let Qwen select each next question in real time on the other six lineages. An incorrect request received no correction. The trial ended when Qwen stopped or issued an invalid request. Replies came from the measured historical probe traces or the defined counterfactual twin. A deterministic routine applied a complete transcript.

| Operands | Completed by Qwen | Trials |
|---:|---:|---:|
| 2 | 24 | 24 |
| 3 | 11 | 24 |
| 4 | 16 | 36 |
| 5 | 0 | 12 |
| 6 | 4 | 12 |

Qwen completed **55 of 108** dialogues, stopped early 47 times and issued six invalid requests. Only **12 of 54** pairs were complete on both sides. The 265 decisions used 34,658 logical input tokens and 265 generated tokens. The 157 successful request/reply exchanges account for only a small part of that work. The remaining six requests were invalid and 102 decisions were stops.

## Interpretation

The protocol can reconstruct a deterministic rule by testing the frozen speaker. It relies on a known six-position task, fixed operand boundaries, distinct substitute words, a clean channel and access to behavioral probes. The replies collectively specify a complete rule. General language acquisition and the model's internal language remain open questions.

For a practical system, the current evidence favors a programmed exchange with a fresh grammar check at speaker changes. For research, the next useful comparison is whether a learner can acquire the question policy from feedback and transfer it to unseen numbers of positions without a supplied decision table. The most informative Qwen baseline is joint success on both members of each pair.
