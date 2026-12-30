# VMV · Can models teach each other more efficiently?

**Hypothesis.** A shared, compact notation could let models transfer new rules without retraining, using fewer tokens per correct result than familiar formats.

**Current verdict.** Compact JSON won our first two-model pilot. VMV had the shortest messages, but lost accuracy. Programmed VMV agents achieved perfect transfer on a constrained task. Their learned tables could be replaced with ordinary arithmetic with identical results.

[Read the 2.7 study](Pair-2.7/RESULTS.md) · [Inspect each handoff offline](Pair-2.7/Pair-2.7.html) · [Reproduce the results](Pair-2.7/README.md) · [Research history](HISTORY.md)

## What we measured

GPT-6.3 Astra and GPT-6.2 Sol traded roles. A teacher inferred 12 rules from examples. A learner received the teacher's answer and applied each rule to eight unseen inputs. An exact handoff required all eight answers. There were no corrections or weight updates. Each format used both directions.

| Format | Exact handoffs | Visible o200k tokens | Correct rules per 1,000 tokens |
|---|---:|---:|---:|
| Compact JSON | **24/24** | 2,522 | **9.52** |
| Python | 23/24 | 2,622 | 8.77 |
| Terse English | 23/24 | 2,624 | 8.77 |
| VMV | 21/24 | **2,408** | 8.72 |

The counts include both experimental prompts and both final replies. We could not measure hidden reasoning or billed usage. The [results](Pair-2.7/RESULTS.md) also show a second tokenizer, one extra status message outside the English handoff and each failure. There were only 12 distinct tasks, with one batch per direction and format. A larger test on new tasks is needed to establish whether the ranking holds.

## What remains open

Can models benefit from VMV after the initial teaching cost is spread across many exchanges? We have no evidence yet of faster general reasoning, independent grammar discovery or better judgment. The [symbolic experiment](Pair-2.7/PLAN.md) demonstrated what an explicit search procedure can do with shared operations. It also showed that a single unexpected answer can invalidate a lesson inferred from examples.

## Try the small checkout

Download [Pair-2.7.html](Pair-2.7/Pair-2.7.html) and open it locally, or use a sparse clone to avoid downloading the historical archives. The quick checks use Python 3.12 and the standard library.

```sh
git clone --filter=blob:none --depth 1 --sparse https://github.com/omercanvural/VMV.git
cd VMV
git sparse-checkout set Pair-2.6 Pair-2.7
python Pair-2.6/checks.py
python Pair-2.7/verify.py
```

For a full clone, run `python restore.py` once from the repository root. This restores historical archives and binary data and checks the original file hashes. Earlier releases include their original documentation.

## Earlier experiments

- [VMV 2.6](Pair-2.6/RESULTS.md) tested conditional expressions, exact uncertainty and long-range memory in a symbolic interpreter.
- [VMV 2.5](Pair-2.5/RESULTS.md) introduced reusable two-letter replies and tested eight generations of speaker selection.
- [VMV 2.4](Pair-2.4/RESULTS.md) trained small transformers to choose their own questions.
- [VMV 2.3](Pair-2.3/RESULTS.md) introduced grammar questions and tested Qwen3 directly.
- [VMV 2.2](Pair-2.2/RESULTS.md) studied clarification of unfamiliar words.
- [VMV 2.1](Pair-2.1/PROTOCOL.md) introduced the three-operation interpreter and evolving dialects.
- [Pair 0.1 through 2.0](HISTORY.md) preserves the saved original archives and reports.

## Research history

The original question was whether a language designed for models could make better use of tokens, while preserving uncertainty and relying less on human-language conventions. The early Pair experiments tested compact notations, symbols and decision tasks. Later studies moved to communication between learners, then the VMV six-position task and generational transmission. The current experiments ask how a learner can join an evolving language and how earlier readers can continue to execute commands.

Through 2.5, the commit sequence imports existing releases in chronological order, with one milestone per saved version. It preserves research outputs and summaries. It is not a verbatim transcript or a recovery of unsaved intermediate work. No files for 0.6, 0.8 or 0.9 were present among the saved artifacts. The 1.7 benchmark draft and 1.5 subagent trial are included with their matching releases.

## Archive integrity

Run the following after restoring a full clone. The first command reconstructs the original Pair-1.8.zip from two lossless chunks, then verifies the original archive digest. The second checks all tracked historical files. The third checks the current research package.

```sh
python restore18.py
sha256sum -c SHA256SUMS
sha256sum -c CURRENT-SHA256SUMS
```

Each check reports the affected paths. Historical ZIPs contain the original code and data, including earlier checkpoints where they were saved. Versions 2.1 through 2.7 include the experiment sources. The historical labs and notes reflect the project status when recorded. The archive’s Git commits are dated at import. Original file save dates appear in the history index.

## License

VMV is released under the [MIT + No Claude License, MITNC-1.0](LICENSE) with identifier `LicenseRef-MITNC-1.0`. The license includes an exclusion covering Anthropic and defined related parties. Read the full terms before using or redistributing the work. The text follows [the versioned MITNC-1.0 license](https://github.com/the-shop/mitnc/blob/main/versions/MITNC-1.0/LICENSE).

Third-party components retain their respective terms. The tokenizer distributed inside the legacy Pair 1.0 archive includes its own Apache 2.0 license. Qwen model weights are not part of this repository.
