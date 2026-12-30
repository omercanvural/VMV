# Pair 2.4 · Learning to ask in VMV

Open **Pair-2.4.html** in a browser. It runs a JavaScript implementation of the trained models offline. Select a seed and price, step through the 72 command pairs, or change a starting digit in the historical examples. The two panels use actual inference from embedded weights. Qwen responses are archived. The lab covers the six-position experiment.

Read [RESULTS.md](RESULTS.md) for findings, [PLAN.md](PLAN.md) for the original design and [EXTENSION.md](EXTENSION.md) for the later tests of shorter inputs and online Qwen performance.

## Reproduce

Use Python 3.12 from this folder. The reference environment used Python 3.12.16 on Linux, CPU PyTorch 2.9.1 and NumPy 2.3.5. Install in a new virtual environment.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python demo.py --pair 9 --seed 2401 --price base
python demo.py --pair 9 --seed 2401 --price high
python verify.py runs
python extension.py runs --check
```

For a full historical replay, use `python verify.py runs --deep`. The quick version also checks input digests, split separation, all paired dialogues, saved historical predictions where available, sampled historical replays and fresh commands. The extension check recomputes the matched online comparison and every shorter command. Exact floating-point reproducibility can vary across platforms.

Train from scratch and evaluate in a fresh directory to preserve the reference records. The build step replaces the local HTML with a copy containing the new weights. Browser testing is optional.

```sh
python run.py repeat
python evaluate.py repeat
python challenge.py repeat
python extension.py repeat
python report.py repeat
python verify.py repeat --deep
python extension.py repeat --check
python build.py repeat
python -m pip install playwright
python -m playwright install chromium
python test_ui.py repeat
```

To use an installed Chromium, pass `--browser /path/to/chromium`. In the full repository, `python import_data.py` optionally rebuilds the input records from the adjacent 2.1–2.3 experiments. The included data are sufficient for this study. New Qwen inference is a separate 2.3 workflow. No Qwen weights, API keys or network calls are needed for 2.4 after installation.

## What a model sees

Each digit ranges from 0 to 3. Each word maps one digit to another. A command assigns one of two to six words to each of six positions. Every listed word controls at least one position. The environment identifies each word in turn, then opens the grammar phase. The receiver sees starting digits, its own predicted word effects and registers of received characters. It never receives the historical speaker's dictionary, raw spelling, route indices or the correct output as a feature.

The channel uses the ordered alphabet `0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz`. Question and reply boundaries, focus, and ordering of the slots are shared. Each legal question and reply costs one payload token apiece under the measurements in 2.3. The local stop decision is free. A duplicate or unavailable request fails the episode.

| Question | Speaker response |
|---|---|
| L | Evaluate the word on 0 and 1. Send character number 4a+b for the two outputs a and b, indexing from zero. |
| R | Same operation on 2 and 3. |
| 7 | Read the ones bit of the zero-based operand index at each output position. Pack those bits left to right as an integer, then send the character at that integer minus one. |
| 8 | Use the twos bit when at least three operands exist. |
| 9 | Use the fours bit when at least five operands exist. |

The shared environment places a received character's alphabet index plus one into the corresponding register. Zero means missing. The receiver uses learned embeddings. Only the environment and reference decoder handle bits. Shorter outputs in the exploratory test use the rightmost position channels, with leading zero bits implicit. The maximum remains six.

## Implementation

- `game.py` creates speakers and split assignments. `import_data.py` collects eight historical lineages, evaluation inputs and prior Qwen answers. `evaluate.py` reconstructs the messages and their speaker responses, scores full commands and checks the programmed reference.
- `learner.py` has 19,897 parameters. A word network predicts six effects from the start digits and two response embeddings. A transformer block forms six query vectors from learned response embeddings. It attends to learned operand keys and values representing predicted effects. Residual feed-forward layers produce four logits per output. Two decision networks use state features, reply registers and presence flags. The grammar network also sees operand count and per-position value frequencies. Only absent operand slots are masked in attention. Actions are unmasked.
- `acquire.py` samples each output digit, receives a binary judgment on it and trains the probability of the sampled digit with binary cross-entropy. Some replies are randomly hidden. The loss receives neither a demonstrated route nor the teacher's next question.
- `control.py` freezes the executor and fits action values on simulated partial conversations. The simulator tries all possible next requests during training. The stop target is one for a completely correct output and zero otherwise. A legal request receives the lagged network's best next value clipped to [0,1], less its price. An illegal request receives only the negative price. The target network refreshes every 20 steps. This is staged training with rich feedback and a simulator.
- `run.py` uses AdamW, learning rates 0.008 for execution and 0.004 for decisions, and 1,200 batches of 192 per stage and focus. Each seed shares its executor across the three prices. `dialogue.py` reveals only requested replies at evaluation. The agent chooses when to stop within each focus. It has no memory across commands.
- `challenge.py` tests withheld meanings and routes together and measures CPU time. `extension.py` evaluates unseen lengths and matches the online Qwen subset. `report.py` consolidates the primary counts. `build.py`, `lab.template` and `lab.js` create the lab. `test_ui.py` compares browser predictions to reference files.

## Records

- `runs/summary.json`, `prices.csv`, `paired.csv`, `generations.csv` and `tests.csv` hold primary totals, paired outputs and controls. `challenge.json`, `length.csv` and `online.csv` hold additional tests. Numeric fields with leading zeros are strings in the source records.
- `runs/<seed>/` contains the acquired and final weights, training logs and environment. Each price directory contains metrics, historical aggregates and compressed paired transcripts. Standard runs include per-command files for generation 6, every generation for seed 2401, and joint and short-command predictions for every seed. Files ending in .gz are gzip-compressed JSON. Files ending in .npz use NumPy arrays.
- `runs/pilot/` records the development pilot. The fixed experimental runs use seeds 2401, 2402 and 2403. The lab opens with the first seed.
