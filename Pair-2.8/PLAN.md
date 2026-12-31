# VMV 2.8 · A spelling contest against compact JSON

Study plan written before soliciting spellings. The research question is whether two models can develop a transferable convention that preserves accuracy and costs less per correct transfer than JSON.

## 1. Develop a spelling on separate material

Use GPT-6.3 Astra and GPT-6.2 Sol, with fresh sessions and their default reasoning settings. Keep the 2.7 handoff semantics. A rule tests equality of two distinct variables X, Y, Z. Each branch uses one variable and a permutation of 0123. The models may change the spelling only. No tools, weight updates, in-session grading or retries.

Start one exchange in each direction. The first model invents a convention for four fully specified practice rules. Its partner reads the messages, decodes them into compact JSON, and keeps or revises the convention to encode four more practice rules. A fresh instance of the first model decodes that revision. Each message has a one-line guide followed by one spelling per rule. Send the actual guide and spellings unchanged. Use each candidate's four decodings to score behavior on 64 triples per rule. First maximize exact decodings, then minimize o200k_base tokens in guide plus four spellings, then use Qwen3 counts, then original exchange order (Astra first, original before revision). No held-out model result influences selection. Freeze the winner before testing.

## 2. Blind, matched handoffs

Generate 24 novel rules with seed 2828 and the 2.7 generator. Exclude 2.7 targets, practice examples and the standard example. Independently check that the demonstrations specify one behavior in the frozen family. Partition in order into batches of 4, 8 and 12 rules. Each batch is run in each direction with both compact JSON and the selected notation. The same rules and same queries are used in each paired comparison. Each teacher sees 12 labeled examples per rule, never the queries. Each learner sees the uncorrected final teacher response and eight unseen inputs per rule, never the demonstrations. Each role has its own isolated session. Include no cross-batch history. Use the same common guide, the format-specific spelling instructions, and the same example meaning in both conditions. Do not give VMV credit for an external decoder. Any parsing by our code is for scoring only.

## 3. Decision

Primary success requires all eight learner outputs correct and in order. Report per-digit accuracy, teacher correctness over all 64 triples, learner fidelity to the actual rule, paired wins and losses and per-batch scores. A malformed learner line fails. Count experimental texts with o200k_base and the Qwen3-0.6B tokenizer. Sum teacher instructions and demonstrations, teacher reply, learner instructions including the literal lesson, and learner reply. Also charge the full design exchange once to the new convention. JSON is an existing standard and incurs no development charge. Count each experimental message once at each endpoint. Exclude platform instructions and hidden reasoning. Archive prompts and outputs.

Replace JSON only if the challenger reaches at least the same total exact handoffs and costs strictly less per successful handoff on both tokenizers after including development. Report steady use separately. Any amortization forecast must replay the measured batch mix and be labeled conditional. Require zero misses to claim 100%. Report reversal or inconclusive results. There are 24 distinct rule tasks and only six matched batch pairs. No pooled per-digit significance claims.
