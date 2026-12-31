# VMV 2.9 · Reviewing a lesson before sending it

[Results](RESULTS.md) · [Offline viewer](Pair-2.9.html) · [Plan](PLAN.md) · [Recorded scores](scores.json)

Open the HTML file locally to inspect both formats, one rule at a time. Choose the direction, the batch and the line, or jump to the next error. The two review settings use the same transmitted messages. Switching the tokenizer changes the cost display only.

## Reproduce the findings

Use Python 3.12 with assertions enabled. From this directory run

```sh
python verify.py
python verify.py --deep
python score.py
```

These commands require only the standard library. They regenerate the tasks, reconstruct both sides of the exchange and compare the scores and explorer with the saved files. The deep check tests each task against 15,552 formulas using a second implementation. Every formula compatible with all 12 demonstrations must agree on all 64 inputs. The checks replay recorded answers. A fresh model run can produce different answers.

## Follow one rule

A rule tests whether two of X, Y and Z are equal. Inputs are digits 0–3. Each branch picks a variable as a zero-based index into a permutation of 0123. For instance, `XYZ2031X1320` compares X and Y, then uses either `2031[Z]` or `1320[X]`. The equivalent JSON is `["X","Y","Z","2031","X","1320"]`.

```python
from family import decide
from study import parse, read, revised

assert decide(parse("pair", "XYZ2031X1320"), "112") == "3"
print(read(1).splitlines()[4])     # teacher, batch 1, line 5
print(read(1, True))               # whole teacher review
print(revised(1)[4])               # lesson the other model saw
print(read(21).splitlines()[4])    # first answer
print(revised(21)[4])              # answer after learner review
```

## Replay the protocol

The [case generator](family.py) uses seed 2929 and [45 previously used behaviors](excluded.json). The 12 demonstrations contain four equal-branch and eight unequal-branch inputs, with coverage of every index in both branches. Each set of eight held-out inputs has four per branch. [cases.json](cases.json) includes the answer key used for scoring.

Each group of four teacher files covers one batch of 20 consecutive rules. Add 20 to the teacher ID for its learner. A fresh session receives the initial task, then receives its own review request in the same context. Each review returns `OK` or one numbered replacement per line changed. Only the final rule text is relayed, in its original order.

| Batch 1 teacher | Format | Teacher → learner | Learner |
|---|---|---|---|
| 001 | VMV | Astra → Sol | 021 |
| 002 | JSON | Sol → Astra | 022 |
| 003 | JSON | Astra → Sol | 023 |
| 004 | VMV | Sol → Astra | 024 |

Add 4, 8, 12 or 16 to both numbers for later batches. In [study.py](study.py), `delivery(i)` returns the initial instruction and exact file-read call. The one allowed read fetches the corresponding [prompt](prompts) under a neutral path. `CHECK_T` and `CHECK_L` are the direct review messages. [Replies](replies) preserve final text with one added file newline. File delivery includes the newline in the task. Run `python study.py` to rebuild tasks and prompts from those records.
## Check one draft without the answer key

An optional [checker](lint.py) takes only public examples and proposed rules. It prints the first conflicting example for each bad line and exits with status 1 if any conflict exists. The models never received its output. This Bash example should flag lines 5, 7 and 17.

```bash
python lint.py pair <(tail -n 20 prompts/001.txt) replies/001.txt
```

## Recount visible tokens

The ordinary verifier uses the saved count of each distinct message indexed by its SHA-256 digest in [tokens.json](tokens.json). For a full recount, install Node.js, npm and the Python package below. Download the [Qwen3-0.6B tokenizer](https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/tokenizer.json) and point the command to it. [encoding.py](encoding.py) verifies its digest. No Qwen weights are needed.

```sh
npm ci
python -m pip install tokenizers==0.22.2
python score.py --tokenizer /path/to/tokenizer.json
```

The count uses js-tiktoken 1.0.21 for o200k_base. The tokenizer command compares every message with its stored count. Only use `--record` when intentionally rebuilding both ledgers. The original spelling exchange cost is a fixed input from [the 2.8 record](https://github.com/omercanvural/VMV/blob/main/Pair-2.8/design/selection.json).

## Rebuild the viewer

```sh
python build.py
python -m pip install playwright
python -m playwright install chromium
python test_ui.py
```

VMV retains [MITNC-1.0](LICENSE). Third-party components retain their own licenses.
