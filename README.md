# VMV · Pair

A private research repository for experiments in compact communication, language evolution and learning from feedback. It includes the saved release history from Pair 0.1 through VMV 2.0, followed by the full VMV 2.1 and 2.2 source and results. No site has been published. Keep the repository private until the owner explicitly chooses to release it.

## Start here

- [Current interactive lab](dist/index.html) runs offline in a desktop or mobile browser.
- [Latest results](Pair-2.2/RESULTS.md) measure how many VMV questions older readers need for a new word.
- [Run the experiments](Pair-2.2/README.md) explains dialogue, execution and verification.
- [Clarification protocol](Pair-2.2/PROTOCOL.md) defines the short questions and behavioral replies.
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

Each check reports the affected paths. Historical ZIPs contain the original code and data, including earlier checkpoints where they were saved. The 2.1 and 2.2 projects are expanded for direct use. The archive’s Git commits are dated at import. Original file save dates appear in the history index.
