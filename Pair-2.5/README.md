# Pair 2.5 · Two-letter VMV

Open **Pair-2.5.html** in a browser to run the trained networks offline. Move the generation slider or change the input digits. Select a different reader to test whether an unfamiliar speaker is understood. Reverse the replies to expose what the grammar contributes.

Read [results](RESULTS.md), the [main plan](PLAN.md) and the [speaker selection plan](EVOLUTION.md). The original plan predates the decision to publish under MITNC-1.0.

## Run the saved models

The GitHub checkout distributes binary observations and trained weights together. From the repository root run `python restore.py` once if the file is present. The standalone experiment ZIP already contains the expanded files. Use Python 3.12 and a new environment in this folder. The reference runs used Linux, Python 3.12.16, NumPy 2.3.5 and CPU PyTorch 2.9.1.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python verify.py runs
```

Use `python verify.py runs --deep` to replay all historical cases. The standard pass checks upstream digests, disjoint sets, token lengths, frozen weights, all paired commands, fresh tests, historical samples, all folds, direct character replay, eight-generation selection and supporting totals. Exact numeric reproducibility may vary by CPU and software version.

## Train and evaluate

Run from this folder into a new directory to preserve the reference records.

```sh
python train.py repeat
python rotate.py repeat
python benchmark.py repeat
python evolution.py repeat
python strings25.py repeat
python report.py repeat
python verify.py repeat --deep
```

To rebuild the lab from those weights, run `python build.py repeat`. It replaces the local HTML. For the optional browser test install Playwright and Chromium and run `python test_ui.py repeat`. Use `--browser /path/to/chromium` to specify an executable.

To repeat the token count, install the dependencies with `npm ci` and `python -m pip install tokenizers==0.22.2`. Supply the [Qwen3-0.6B tokenizer](https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/tokenizer.json) as a local file to `python token_audit.py /path/to/tokenizer.json`. The script checks its SHA-256 before refreshing [token IDs](data25/tokens.json). This optional step requires no Qwen weights. The default replay needs no connection after installation.

## Protocol and implementation

- Each word maps one of four digits to another. The channel knows operand boundaries, the active focus and the six output positions. Every listed operand is used at least once. Each question and reply travels in its own message. The reader has no cache across commands.
- `encoding25.py` defines the alphabet `abcdehiklmnoprst`. Number its letters from zero. A word with output table (a,b,c,d) uses letters numbered 4a+b and 4c+d. L and R request the respective missing halves. Complete initial names fill both registers. An anonymous word in the evolution study is `0`.
- Questions 7, 8 and 9 probe the ones, twos and fours bits of the zero-based operand indices. The six response bits are split after the third position. Each three-bit group selects one of the first eight letters, most significant position first. For instance, `cc` means 010 and 010. The task core, allowed questions and legal routes are unchanged.
- The simulator keeps the original mask integers as compact transport indices. The new embedding receives only the two letter identities. It learns three position values per letter and concatenates these in order. The question head averages the two learned letter embeddings. It never gets the six decoded bits. `strings25.py` repeats the execution from individual letters without indexing the spelling table.
- `upstream` contains an unchanged subset of Pair 2.4, its test inputs and frozen controls. `train.py` substitutes the 2.5 input modules without changing the original random streams. The executor gets six sampled correctness bits per example. With the executor frozen, the decision networks fit values from simulated partial transcripts. A correct stop has reward 1, an incorrect stop has reward 0 and requests cost 0.04. Illegal or repeated requests fail. Each of four loops uses 1,200 batches of 192. No optimal question labels or English examples enter training.
- `rotate.py` trains paired executors after removing each set of reply combinations. `benchmark.py` runs both versions on common trials. `evolution.py` selects speakers using training meanings only. `report.py` builds aggregate records and checks the 2.4 reference scores.

## Evidence

The `runs` directory holds [summary counts](runs/summary.json), [fold results](runs/folds.csv), [selection records](runs/evolution/selection.json) and [text controls](runs/strings.json). Seed folders contain PyTorch state dictionaries, training logs, paired transcripts, historical and fresh measurements. Compressed arrays retain predictions and decisions for the novel test, every historical generation for seed 2401, the final generation for all readers, the fold tests and the speaker study. All historical metrics can be regenerated with the deep replay. Leading zeros in commands and spellings are significant.
