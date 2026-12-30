# VMV · Pair 2.2

Can a frozen reader use an unfamiliar word after a question in VMV? Open [Pair-2.2.html](Pair-2.2.html) locally to try it. Switch between one example and no example. The lab embeds 80 historical readers and the isolated action heads of eight speakers. It computes the questions, answers, search and transfer predictions offline. It stores no user data.

Read [the results](RESULTS.md), [the protocol](PROTOCOL.md) or [the evaluation plan](PLAN.md). This is a private research snapshot. No publication or licensing decision is implied.

## Try a trial

Use Python 3.12 and NumPy 2.3.5 in this directory.

```sh
python -m pip install -r requirements.txt
python demo.py
python demo.py --cold
python demo.py --line 1804 --reader G2 --trial 78
```

The default reader sees `l991`. It asks `014`, receives `10`, finds `ew` and uses that sequence successfully in four new commands. With no example, the same reader also asks `234` and receives `31`. All examples, historical weights and evaluation policies are included.

## Check the saved measurements

```sh
python verify.py runs --workers 4
```

The verifier checks source hashes, read-only weights and the isolated fast path. It re-evaluates all small-reader sequences with the original, unoptimized neural forward pass using the actual target positions as an independent control. It checks historical speaker answers, replays a sample of decisions and recomputes full-reader transfer on the original cold and fresh example sets. Expected totals are 18,800, 45,035 and 44,922. Use standard Python with assertions enabled.

## Reproduce from the included checkpoints

The Node dependency is only used for o200k_base token accounting in report.py. We used Node 24 and js-tiktoken 1.0.21. Use a separate directory such as `repeat` to preserve the recorded data. Runtime measurements will vary. The scripts use fixed seeds and local computation.

```sh
npm ci
python trials.py repeat --workers 6
python follow.py repeat --workers 6
python drift.py repeat --workers 6
python semantic.py repeat --workers 6
python audit.py repeat --workers 6
python efficiency.py repeat
python report.py repeat
python verify.py repeat --workers 6
python build.py repeat
```

The last command rebuilds the local HTML. For the optional browser checks install Playwright and Chromium. Add `--browser /path/to/chromium` for an existing executable. Without `--all` the test checks a small set of controls and screen widths.

```sh
python -m pip install playwright
python -m playwright install chromium
python test_ui.py --all
```

## Files and provenance

- `talk.py` implements the public messages and the complete-inventory receiver. `chain.py` implements composition. Neither imports a dialect, historical model weights or a reference answer generator. `network.py` supplies frozen inference.
- `small/manifest.json` and `frozen/manifest.json` record the source member and SHA-256 for each imported network and policy. In a full repository checkout, `python small_source.py` compares the small readers to the original 2.0 ZIP. `python inputs.py` checks the larger readers and speakers against the expanded 2.1 release. These imports are optional.
- `trials.py`, `follow.py`, `semantic.py` and `drift.py` keep data generation and scoring separate from the reader. The inherited benchmark and neural code include training utilities. The 2.2 experiments call only inference.
- `runs/summary.json` contains aggregate metrics. Four-value summaries give mean, median, 90th percentile and maximum in that order. The three values under ambiguity are sample size, minimum and maximum. `runs/by-reader.csv`, `tokens.csv`, `efficiency.csv`, `drift.csv` and `out_of_family.csv` preserve reader, token, timing, historical and stress measurements.
- Under `runs/1800` through `runs/1807`, each reader has a CSV and a compressed JSON array of dialogue records. In original logs a method entry holds initial pool size, rounds, match and tested candidates. Each round holds question, answer and survivors. Files ending in `-wide` and `-fresh` include one-round and next-command results. `small-*.csv` records examples, questions, sequences and all four predictions. `small-cold.csv` holds the no-example replay and independent ambiguity counts. `renames.csv` lists actual spelling changes.
- The historical seeds are 1800–1807. Version 1.9 supplies G0–G5. V2 and B6 are distinct 2.0 checkpoints. The 2.1 panels use G0–G5 from each branch. The final free-branch newcomer supplies answers. Reader counts refer to checkpoints, with shared ancestry and paired tasks across a lineage.
