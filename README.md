# VMV · Can models teach each other more efficiently?

**Hypothesis.** A compact convention could let models transfer new rules without retraining, using fewer tokens per correct result than familiar formats.

**VMV 2.8.** Two models independently chose the same spelling. It saved tokens during use. Compact JSON still cost less per correct transfer when we included the design exchange.

[Read the 2.8 results](Pair-2.8/RESULTS.md) · [Explore the handoffs offline](Pair-2.8/Pair-2.8.html) · [Reproduce the study](Pair-2.8/README.md) · [Research history](HISTORY.md)

## A rule in twelve characters

GPT-6.3 Astra and GPT-6.2 Sol turned the JSON rule `["X","Y","Z","2031","X","1320"]` into `XYZ2031X1320`. The first two letters compare X and Y. When equal, use Z to index 2031. Otherwise use X to index 1320. Input 112 gives 3. Both formats describe the same fixed rule family.

## What we measured

Each model taught the other 24 fresh rules in batches of 4, 8 and 12. Teachers saw examples. Learners received the actual lesson and eight unseen inputs per rule. A transfer succeeded only if every answer was correct.

| Metric | VMV 2.8 | Compact JSON |
|---|---:|---:|
| Exact handoffs | 45/48 | 44/48 |
| Visible o200k tokens during use | 5,028 | 5,466 |
| Initial design exchange | 1,872 | 0 |
| Tokens per correct handoff, including design | 153.33 | 124.23 |

One extra success in six matched batch pairs is weak evidence. The same tasks appeared in both directions. The [report](Pair-2.8/RESULTS.md) separates teacher and learner failures, compares two tokenizers and tests alternative JSON layouts. Raw [prompts](Pair-2.8/prompts) and [replies](Pair-2.8/replies) are available.

## What remains open

Can repeated use pay for developing the notation? At the measured rates VMV would become cheaper per success after four repetitions of this 48-transfer workload. We ran it once. The models were given a grammar and worked examples. The study does not establish independent grammar discovery, better judgment or faster general reasoning. Token counts exclude hidden reasoning and platform instructions.

## Try the small checkout

Download [Pair-2.8.html](Pair-2.8/Pair-2.8.html) and open it locally, or use a sparse clone to avoid downloading the historical archives. The quick checks use Python 3.12 and the standard library.

```sh
git clone --filter=blob:none --depth 1 --sparse https://github.com/omercanvural/VMV.git
cd VMV
git sparse-checkout set Pair-2.8
python Pair-2.8/verify.py --deep
```

For a full clone, run `python restore.py` once from the repository root. This restores historical archives and binary data and checks the original file hashes. Earlier releases include their original documentation.

## Earlier experiments

- [VMV 2.7](Pair-2.7/RESULTS.md) compared model-to-model handoffs in four formats. JSON won the first pilot. Programmed agents reproduced all symbolic results with ordinary arithmetic.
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

Each check reports the affected paths. Historical ZIPs contain the original code and data, including earlier checkpoints where they were saved. Versions 2.1 through 2.8 include the experiment sources. The historical labs and notes reflect the project status when recorded. The archive’s Git commits are dated at import. Original file save dates appear in the history index.

## License

VMV is released under the [MIT + No Claude License, MITNC-1.0](LICENSE) with identifier `LicenseRef-MITNC-1.0`. The license includes an exclusion covering Anthropic and defined related parties. Read the full terms before using or redistributing the work. The text follows [the versioned MITNC-1.0 license](https://github.com/the-shop/mitnc/blob/main/versions/MITNC-1.0/LICENSE).

Third-party components retain their respective terms. The tokenizer distributed inside the legacy Pair 1.0 archive includes its own Apache 2.0 license. Qwen model weights are not part of this repository.
