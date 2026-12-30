# VMV · Pair

VMV is an experimental language for models. Can two models that learned different vocabularies still cooperate after a few short questions? This repository follows that idea from token counts to small neural readers, evolving speakers and controlled experiments with Qwen.

**[Try the offline lab](Pair-2.5/Pair-2.5.html) · [Read the results](Pair-2.5/RESULTS.md) · [Reproduce VMV 2.5](Pair-2.5/README.md) · [Browse all releases](HISTORY.md)**

Download the HTML file and open it locally. It contains three trained readers. No API key, server or model download is required.

## Two letters, one token

In VMV 2.5 the two letters in `rc` describe four small operations. The first tells the reader where to send 0 and 1. The second does the same for 2 and 3. A speaker can leave part of a word out and let the reader ask for it. Grammar replies use the same idea to describe how words apply to six output positions.

| Test | VMV 2.4 | VMV 2.5 with full names |
|---|---:|---:|
| Exact historical execution across seven generations | 95.66% | 100% |
| Clarification exchanges per command | 9.27 | 2.00 |
| Command and dialogue tokens, o200k_base | 22.66 | 8.11 |
| Command and dialogue tokens, Qwen3-0.6B | 26.67 | 8.11 |

These are results on a finite synthetic task with shared framing. The trained reader sees individual letters. Token counts reflect separately transmitted messages. The [study](Pair-2.5/RESULTS.md) separates the benefits of spelling from the effects of training and reports where the evolutionary approach fell short.

## Getting started

For GitHub checkouts run the following once from the repository root with Python 3.12. It joins the numbered archives, restores binary data and checks the original hashes. Existing differing files are left untouched. The expanded distribution already contains these data.

```sh
python restore.py
```

Then follow the instructions for the release you want. The offline labs run without restoration.

## Earlier experiments

- [VMV 2.4](Pair-2.4/RESULTS.md) trained small transformers to choose their own questions.
- [VMV 2.3](Pair-2.3/RESULTS.md) introduced grammar questions and tested Qwen3 directly.
- [VMV 2.2](Pair-2.2/RESULTS.md) studied clarification of unfamiliar words.
- [VMV 2.1](Pair-2.1/PROTOCOL.md) introduced the three-operation interpreter and evolving dialects.
- [Pair 0.1 through 2.0](HISTORY.md) preserves the saved original archives and reports.

## Research history

The original question was whether a language designed for models could make better use of tokens, while preserving uncertainty and relying less on human-language conventions. The early Pair experiments tested compact notations, symbols and decision tasks. Later studies moved to communication between learners, then the VMV six-position task and generational transmission. The current experiments ask how a learner can join an evolving language and how earlier readers can continue to execute commands.

The commit sequence imports existing releases in chronological order, with one milestone per saved version. It preserves research outputs and summaries. It is not a verbatim transcript or a recovery of unsaved intermediate work. No files for 0.6, 0.8 or 0.9 were present among the saved artifacts. The 1.7 benchmark draft and 1.5 subagent trial are included with their matching releases.

## Archive integrity

Run the following from a clone. The first command reconstructs the original Pair-1.8.zip from two lossless chunks, then verifies the original archive digest. The second checks all tracked historical files. The third checks the current research package.

```sh
python restore18.py
sha256sum -c SHA256SUMS
sha256sum -c CURRENT-SHA256SUMS
```

Each check reports the affected paths. Historical ZIPs contain the original code and data, including earlier checkpoints where they were saved. Versions 2.1 through 2.5 include the experiment sources. The historical labs and notes reflect the project status when recorded. The archive’s Git commits are dated at import. Original file save dates appear in the history index.

## License

VMV is released under the [MIT + No Claude License, MITNC-1.0](LICENSE) with identifier `LicenseRef-MITNC-1.0`. The license includes an exclusion covering Anthropic and defined related parties. Read the full terms before using or redistributing the work. The text follows [the versioned MITNC-1.0 license](https://github.com/the-shop/mitnc/blob/main/versions/MITNC-1.0/LICENSE).

Third-party components retain their respective terms. The tokenizer distributed inside the legacy Pair 1.0 archive includes its own Apache 2.0 license. Qwen model weights are not part of this repository.
