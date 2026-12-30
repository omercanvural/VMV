# VMV · Pair

A private research repository for experiments in compact communication, language evolution and learning from feedback. It includes the saved release history from Pair 0.1 through VMV 2.0, followed by the full VMV 2.1, 2.2, 2.3 and 2.4 source and results. No site has been published. Keep the repository private until the owner explicitly chooses to release it.

## Start here

- [Current interactive lab](dist/index.html) runs offline in a desktop or mobile browser.
- [Latest results](Pair-2.4/RESULTS.md) compare three VMV learners with the programmed receiver and the archived Qwen runs.
- [Train or replay the learners](Pair-2.4/README.md) covers setup, the learned question policy and the offline lab.
- [VMV 2.3 results](Pair-2.3/RESULTS.md) compare grammar clarification by frozen readers with direct Qwen3 tests.
- [The 2.3 guide](Pair-2.3/README.md) explains the historical benchmark and local Qwen inference.
- [Clarification protocol](Pair-2.3/PROTOCOL.md) defines the two-token questions and answers.
- [VMV 2.2 results](Pair-2.2/RESULTS.md) cover earlier word clarification and composition tests.
- [VMV 2.1 specification](Pair-2.1/PROTOCOL.md) describes the three-operation interpreter and message formats.
- [Release history](HISTORY.md) indexes every earlier saved project file and the current source.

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

Each check reports the affected paths. Historical ZIPs contain the original code and data, including earlier checkpoints where they were saved. The 2.1, 2.2, 2.3 and 2.4 projects are expanded for direct use. The archive’s Git commits are dated at import. Original file save dates appear in the history index.
