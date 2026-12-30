# VMV · Pair 2.1

A reproducible experiment in generational language change. Open [Pair-2.1.html](Pair-2.1.html) locally for the interactive lab. It embeds the eight original VMV 2.0 readers and runs entirely offline. Choose a lineage, compare free and guarded changes, and change the starting digits. The new grammar tab tests six additional forms.

[RESULTS.md](RESULTS.md) covers outcomes and limitations. [PLAN.md](PLAN.md) describes the experiment. [PROTOCOL.md](PROTOCOL.md) gives the wire format. This is a private research snapshot. No public release or license has been authorized.

## Try it in a minute

Use Python 3.12 with NumPy 2.3.5. Run commands inside the extracted Pair-2.1 directory.

```sh
python -m pip install -r requirements.txt
python execute.py m130 333333
python execute.py q130v 333333
python vmv.py q130v 333333
python vmv.py q130v --output packed
python vmv.py 1014389 333333 --source packed
```

The original frozen reader gets `010000` with its own spelling and `111221` with the evolved spelling. The interpreter recovers `010000`, converts the command to `1014389` and gets `010000` from that number. The first two commands after installation use the neural forward pass. The last three use the fixed interpreter.

Use `--line 1800` through `--line 1807` with vmv.py. Its default is lineage 1800. The source options are free, guard, V2, extended, inline and packed. For a named dialect, `--delta` reconstructs its sheet from the matching base sheet and a patch. Use `--output recipes` to see the sequence of primitive operations for each position. Recipe digits 0, 1 and 2 refer to the cycle, swap and merge respectively.

## Train a new receiver

```sh
python learn.py small.npz
python vmv.py q130v --model small.npz
python learn.py native.npz --format free
python execute.py q130v 333333 --model native.npz
```

The first reader learns three primitives for the supplied interpreter. The second learns a whole dialect directly. Each starts with random weights. Choose a fresh output filename when repeating a command. The included three-operation model and the complete native inference path are intentionally separate.

## Verify or reproduce

```sh
python verify.py runs --workers 6
```

The verifier checks file digests, recovers promoted speakers from saved weights and heard messages, reconstructs candidate changes, reruns the frozen evaluation, checks learning curves, replays the small learners and validates representations. Keep Python assertions enabled. The supplied results require no network access.

Use Node.js 24 for the pinned js-tiktoken dependency during a full rebuild. Choose a new directory for repeat. Fewer workers save memory. Timings depend on hardware and load. Floating-point differences can affect learning trajectories.

```sh
npm ci
python evolve.py repeat --workers 6
python trial.py repeat --workers 6
python protocol.py repeat
python assess.py repeat --workers 6
python compact.py repeat
python verify.py repeat --workers 6
python build.py repeat
```

The final command regenerates the lab in the project directory. The accompanying narrative and its training summary describe the archived run. Use `python build.py runs` to restore the supplied view. Standalone commands use the bundled runs directory. The optional `python test_ui.py` requires Playwright for Python and Chromium. Pass `--browser` with a browser executable if needed, and `--root repeat` after a rebuild.

## Data map

The directory past contains 80 frozen checkpoints and their corresponding sender definitions. Their source paths inside Pair-2.0.zip and digests are in past/sources.json. Run `python source.py /path/to/Pair-2.0.zip` only to reimport the identical archive. The extracts are already included.

| Under runs | Contents |
|---|---|
| native.csv | Frozen readers executing each raw message without assistance |
| portable.csv | Current sheet, inline and stale-sheet comparisons |
| lineage.csv | All handoffs and changes relative to the original dictionary |
| learners.csv | Paired native learner outcomes and timings |
| core.csv | Three-operation learner outcomes and timings |
| costs.csv | Token counts for bodies, sheets, updates and inline controls |
| compact.csv and fresh.csv | Packed transport, additional programs and literal controls |
| 1800 through 1807 | Per-line checkpoints, policies, selection traces, learning curves and messages |

The two branch folders number readers 0–5 by the dialect they learned. Policy 6 is the final sender. The example timing columns report process CPU for sending and training through the target. They exclude practice construction, scoring and selection. Development used 720 free and 390 guarded candidate learner runs in addition to the final comparisons.
