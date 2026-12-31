# VMV · Can models teach each other more efficiently?

**Hypothesis.** A compact convention could let models transfer new rules without retraining, using fewer tokens per correct result than familiar formats.

**VMV 2.9.** VMV used fewer total visible tokens than compact JSON on two tokenizers, even after charging for the design exchange. JSON delivered six more correct handoffs. The cost per correct result was nearly identical on o200k and lower for JSON on Qwen.

[Read the 2.9 results](Pair-2.9/RESULTS.md) · [Explore the handoffs offline](Pair-2.9/Pair-2.9.html) · [Reproduce the study](Pair-2.9/README.md) · [Research history](HISTORY.md)

## A rule in twelve characters

GPT-6.3 Astra and GPT-6.2 Sol turned the JSON rule `["X","Y","Z","2031","X","1320"]` into `XYZ2031X1320`. The first two letters compare X and Y. When equal, use Z to index 2031. Otherwise use X to index 1320. Input 112 gives 3. Both formats describe the same fixed rule family.

## Can a teacher catch its own mistakes?

Each model taught the other 100 new rules in five batches. A teacher inferred each rule from 12 examples, then checked its own draft before sending it. Its partner received the reviewed lesson and eight unseen inputs per rule. Every digit had to be correct.

| Metric | VMV 2.9 | Compact JSON |
|---|---:|---:|
| Correct teacher drafts | 195/200 | 192/200 |
| Correct rules after teacher review | 195/200 | 197/200 |
| **Exact handoffs** | **191/200** | **197/200** |
| With an additional learner review | 193/200 | 197/200 |
| Primary o200k tokens including design | 20,828 | 21,486 |
| Primary o200k tokens per correct result | 109.05 | 109.07 |

The VMV teachers approved all five wrong drafts. JSON teachers corrected five of eight. Four more VMV handoffs failed when learners applied correct rules. The [report](Pair-2.9/RESULTS.md) separates those errors and includes the full token ledger. Inspect the [prompts](Pair-2.9/prompts) and [model replies](Pair-2.9/replies).

## What remains open

Every incorrect rule contradicted at least one example available to the teacher. An [optional checker](Pair-2.9/lint.py) can flag those contradictions. We have yet to test whether pointing them out lets the teacher fix them economically. The study covers just two models, one narrow family of rules and ten matched batch pairs with repeated tasks. The scores cannot establish better judgment, faster inference or the language of internal reasoning. Token counts exclude hidden reasoning and platform messages.

## Try the small checkout

Download [Pair-2.9.html](Pair-2.9/Pair-2.9.html) and open it locally, or use a sparse clone to avoid downloading the historical archives. The quick checks use Python 3.12 and the standard library.

```sh
git clone --filter=blob:none --depth 1 --sparse https://github.com/omercanvural/VMV.git
cd VMV
git sparse-checkout set Pair-2.9
python Pair-2.9/verify.py --deep
```

For a full clone, run `python restore.py` once from the repository root. This restores historical archives and binary data and checks the original file hashes. Earlier releases include their original documentation.

## Earlier experiments

- [VMV 2.8](Pair-2.8/RESULTS.md) tested a compact spelling chosen independently by two models and measured the cost of designing it.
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

Each check reports the affected paths. Historical ZIPs contain the original code and data, including earlier checkpoints where they were saved. Versions 2.1 through 2.9 include the experiment sources. The historical labs and notes reflect the project status when recorded. The archive’s Git commits are dated at import. Original file save dates appear in the history index.

## License

VMV is released under the [MIT + No Claude License, MITNC-1.0](LICENSE) with identifier `LicenseRef-MITNC-1.0`. The license includes an exclusion covering Anthropic and defined related parties. Read the full terms before using or redistributing the work. The text follows [the versioned MITNC-1.0 license](https://github.com/the-shop/mitnc/blob/main/versions/MITNC-1.0/LICENSE).

Third-party components retain their respective terms. The tokenizer distributed inside the legacy Pair 1.0 archive includes its own Apache 2.0 license. Qwen model weights are not part of this repository.
