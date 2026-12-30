# VMV 2.5 · Can two letters replace an unfamiliar symbol?

**Yes, within the six-position VMV task.** With two reusable letters the readers handled all 8,532 withheld grammar evaluations. Matched single-character readers handled 96. Including a word’s meaning in its spelling brought the historical average down from 9.27 to 2.00 clarification exchanges per command.

The two changes have distinct effects. Reusable grammar replies fixed errors without materially changing how often the model asked questions. Including the information from L and R in each new word eliminated the need to ask about those words. It also made that information part of every original command.

## A word and a rule

The 16 roots are `abcdehiklmnoprst`. In `rc`, the letter `r` describes what happens to inputs 0 and 1. They become 3 and 1. The letter `c` describes inputs 2 and 3. They become 0 and 2. The resulting table is `3102`. Applied to `302222`, this word gives `230000`. A speaker that sends only `r` can still answer an R question.

Grammar uses the first eight letters. Each represents a group of three positions. For example, `7 → cc` selects an odd-numbered operand at positions 2 and 5, using zero-based operand numbers. Reversing the letters of any unequal pair exchanges the first and last groups of three. In 2.4 the receiver had to learn a whole reply symbol. In 2.5 the same learned embedding is used for a letter in either slot.

## Matched testing

We kept VMV 2.4’s 192 training word functions, 3,700 training routes, split assignments, three seeds, data order, feedback and schedule. The new receiver has 19,384 parameters, down from 19,897. Each came from random weights and learned from the VMV simulator. No English pretraining or word dictionary was used. All word network weights matched the corresponding 2.4 checkpoint exactly. The common control uses the original saved models. The eight further experiments below retrain both sides.

| Test | VMV 2.4 | VMV 2.5 |
|---|---:|---:|
| Historical commands, seven generations | 1,943,962 / 2,032,128 | 2,032,128 / 2,032,128 |
| Fresh commands with both words and routes withheld | 42,973 / 44,352 | 44,352 / 44,352 |
| Fresh subset containing an unseen grammar reply | 13 / 192 | 192 / 192 |
| Matching commands from the 2.3 Qwen benchmark | 384 / 432 | 432 / 432 |
| Both sides of each matched pair | 168 / 216 | 216 / 216 |

The same 144 paired commands were used for each seed. Giving the new receiver the other speaker’s replies or blank replies reduced correct execution to 0/432 in both controls. Qwen inference was not rerun in this release. The Qwen tokenizer was tested directly.

The historical replay covers eight lineages, seven recorded generations, 756 commands, 16 starting states and three seeds. There were 14,784 unique fresh trials before seed replication. The fresh split uses 48 held-out word functions and 462 held-out routes. Only two route patterns accounted for the original unfamiliar-symbol subgroup. Repeated trials and overlapping routes are not independent observations.

## Holding out combinations systematically

We assigned each grammar pair to a fold by its two letter indices. For each fold we removed every training route containing one of its pairs. Each root still occurred in both positions. We trained two executors from scratch with matching data and measured exact routing given complete replies. Two diagnostic inputs distinguished every operand, preventing equal operand values from hiding a wrong route.

| Fold | Withheld route evaluations | Single symbol correct | Two roots correct |
|---:|---:|---:|---:|
| 0 | 886 | 0 | 886 |
| 1 | 1,081 | 3 | 1,081 |
| 2 | 1,122 | 1 | 1,122 |
| 3 | 1,158 | 42 | 1,158 |
| 4 | 989 | 13 | 989 |
| 5 | 1,145 | 0 | 1,145 |
| 6 | 1,089 | 0 | 1,089 |
| 7 | 1,062 | 37 | 1,062 |
| **Total** | **8,532** | **96** | **8,532** |

These tests cover 59 distinct grammar replies from the training pool. A route can be withheld in more than one fold. The result concerns interpreting replies, with the questions already answered. An opaque token the model has never encountered offers no direct clue to its meaning. The two-letter encoding and the shared embedding supply structure deliberately.

## Communication cost

For each historical command we charged separately for every original word, any ending marker, every question and every reply. The wire protocol supplies word and turn boundaries. Starting digits, results, local stop, framing, prompt text and model computation are outside this count. We encoded 553 distinct payloads using o200k_base and the Qwen3-0.6B tokenizer. All 256 new names and all 62 possible grammar replies use one token per payload on both. A tokenizer may merge or split unframed concatenations differently.

| Historical condition | Exact | Exchanges | o200k tokens | Qwen tokens |
|---|---:|---:|---:|---:|
| 2.4, opaque names and replies | 95.66% | 9.274 | 22.66 | 26.67 |
| 2.5, opaque names and two-letter replies | 100% | 9.274 | 22.66 | 26.67 |
| 2.5, complete names and two-letter replies | 100% | 1.997 | 8.11 | 8.11 |

Complete names saved 78.46% of exchanges, 64.23% of o200k tokens and 69.61% of Qwen tokens relative to the 2.4 model. That is a payload saving. It does not establish a speedup for general LLMs. Training the four primary loops took 63.94, 60.63 and 58.97 process CPU seconds on one thread per reader. The 16 additional fold models, evaluation and setup are excluded.

## Eight generations of speaker selection

Eight speaker lineages inherited 16 choices about how many letters to transmit. Each generation a parent competed with four mutations on training words. The score rewarded correct word execution and charged for payload tokens. Only reader 2401 took part in selection. Each generation introduced six more held-out meanings and a separate group of held-out routes. No reader changed its weights or retained previous translations.

| Strategy on the same eight test cohorts | Exchanges per command | Total payload tokens | Exact |
|---|---:|---:|---:|
| Anonymous founder | 11.56 | 27.68 | 100% |
| Speaker at its corresponding generation | 7.58 | 19.71 | 100% |
| Final speaker replayed on every cohort | 5.45 | 15.45 | 100% |
| Always send both letters | 2.53 | 9.61 | 100% |

Across all cohorts the final speakers cut exchanges by 52.90% and tokens by 44.19% versus the founders. The two readers excluded from selection executed 236,544/236,544 evolving-speaker trials correctly. These readers already knew the shared protocol. The experiment tests immediate uptake by unseen partners, not the cost of learning the protocol from zero. Full names cost the same as partial ones here, so sending both is a strong baseline. Evolution improved efficiency within the supplied choices but did not surpass it.

## Limits and checks

An additional direct character test bypassed the indexed transport representation. Given all replies each reader recovered all 4,682 legal routes, including training routes, and all 256 word functions. Reversing grammar letter order broke all 4,670 routes whose answers changed. The remaining 12 used symmetric replies. These are finite-domain checks, not additional held-out data. The old word networks handled the same 256 functions when their two reply registers were filled. An unchanged 2.4 grammar reader still expects its own single-character wire format. A mixed deployment needs explicit version negotiation or a 2.4 fallback.

The small model receives the two characters of a payload separately even when the transport tokenizer counts one token. A general LLM can instead see a single merged token. No claim follows about its internal representation. The next useful test is to give a general model the actual spelling and no character expansion, and compare its uptake and total prompt cost with a character-aware reader.

The offline lab runs trained weights in the browser. Its 3,888 initial example evaluations matched the saved Python outputs and exchange counts. See [the guide](README.md), [experimental design](PLAN.md), [speaker selection](EVOLUTION.md) and [aggregate records](runs/summary.json).
