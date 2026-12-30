# VMV · Pair

VMV is an experimental language for models. How much can a small reader do with a shared vocabulary, and what happens to accuracy as messages grow? This project follows those questions from token counts to evolving speakers, neural readers and controlled experiments with Qwen.

**[Try the offline lab](Pair-2.6/Pair-2.6.html) · [Read the results](Pair-2.6/RESULTS.md) · [Reproduce VMV 2.6](Pair-2.6/README.md) · [Browse all releases](HISTORY.md)**

Download the HTML file and open it locally. The lab runs without an API key, server or model download.

## VMV 2.6 · Remembering an unknown

Imagine saving a digit that could be 0 or 1, then comparing it with itself. The answer is certain, even though the digit is unknown. Try `YYaaXXZXaaXhhCC0dbbcc` in the lab. A reader that remembers just two separate sets allows a false answer. A reader that keeps the link between them gets it right.

The new interpreter combines the 256 two-letter words from 2.5 with a learned equality decision, conditional expressions and a stack. Each step emits the exact set of possible digits. The parser and memory are explicit. The model supplies the local predictions.

| Whole-message test | Exact results |
|---|---:|
| All valid patterns and input sets through three steps for one comparison rule | 209,475 / 209,475 |
| 320 expressions at six lengths, per reader | 1,920 / 1,920 |
| Stress tests up to one million steps across three readers | 72 / 72 |

All three readers also executed 1,024 newly generated local rules correctly without retraining. The [analysis](Pair-2.6/THEORY.md) explains the finite set of local functions, why exact execution extends to arbitrary finite lengths under stated assumptions and why reversal requires growing memory. These are results on a synthetic symbolic task. [Token costs, failures and controls](Pair-2.6/RESULTS.md) are included.

## Getting started

For GitHub checkouts run the following once from the repository root with Python 3.12. It joins the numbered archives, restores binary data and checks the original hashes. Existing differing files are left untouched. The expanded distribution already contains these data.

```sh
python restore.py
```

Then follow the instructions for the release you want. The offline labs run without restoration.

## Earlier experiments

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

Run the following from a clone. The first command reconstructs the original Pair-1.8.zip from two lossless chunks, then verifies the original archive digest. The second checks all tracked historical files. The third checks the current research package.

```sh
python restore18.py
sha256sum -c SHA256SUMS
sha256sum -c CURRENT-SHA256SUMS
```

Each check reports the affected paths. Historical ZIPs contain the original code and data, including earlier checkpoints where they were saved. Versions 2.1 through 2.6 include the experiment sources. The historical labs and notes reflect the project status when recorded. The archive’s Git commits are dated at import. Original file save dates appear in the history index.

## License

VMV is released under the [MIT + No Claude License, MITNC-1.0](LICENSE) with identifier `LicenseRef-MITNC-1.0`. The license includes an exclusion covering Anthropic and defined related parties. Read the full terms before using or redistributing the work. The text follows [the versioned MITNC-1.0 license](https://github.com/the-shop/mitnc/blob/main/versions/MITNC-1.0/LICENSE).

Third-party components retain their respective terms. The tokenizer distributed inside the legacy Pair 1.0 archive includes its own Apache 2.0 license. Qwen model weights are not part of this repository.
