# Pair 2.6 · Conditional VMV

[Offline lab](Pair-2.6.html) · [Results](RESULTS.md) · [Why length need not cause errors](THEORY.md) · [Study plan](PLAN.md)

A VMV 2.6 message describes one rule and a stream of observations. Every step applies the rule to a new input and emits the set of possible answers. Try the offline HTML file in a browser. Step through the two linked unknowns in the opening example, then try the reversal. The lab has a 15,000-character input limit. The Python reader supports longer messages.

## Try it with Python

Run these commands inside Pair-2.6. The saved reader uses only the standard library.

```sh
python vmv26.py 'Y0bacab' --digits
python vmv26.py 'YYaaXXZXaaXhhCC0dbbcc' --digits
python vmv26.py 'YYttZYC0bacbebbclcl' --digits
```

| Example | Wire output | Possible digits at each step |
|---|---|---|
| Echo the two inputs | `cb` | 1, then 0 |
| Save an unknown and test its identity | `db` | {0,1}, then {0} |
| Save 1 and 2, read 0, then recover the saves | `cebec` | 1, 2, 0, 2, 1 |

Without `--digits` the reader prints one support letter per step. Use `--seed 2602` or `--seed 2603` to switch from reader 2601.

## Wire format

The text is case sensitive and has no spaces. There is exactly one `0` delimiter. The input must include at least one frame. The following notation uses u and v for arbitrary lowercase roots and E for a complete expression.

```text
message     ::= E "0" support frame+
frame       ::= ("a" | "b" | "c") support
E           ::= "X" | "Y" | "Z" | E u v | E E E E "C"
roots       ::= abcdehiklmnoprst
```

The alphabet line gives the literal index order, starting at zero. A support letter represents a nonempty set of digits. Use the bits of its index with weights 1, 2, 4 and 8 for digits 0, 1, 2 and 3. Thus b, c, e and l are the singletons in order. The letter d means {0,1}, t means all four digits and a is forbidden in support positions. The first support gives the initial state. Each input support permits a fresh independent choice. A repeated letter in a later frame can denote a different value.

| Symbol | Meaning |
|---|---|
| X | Current state before the step |
| Y | New input on this step |
| Z | Saved value on a return, otherwise X |
| uv | Apply the 2.5 word to the preceding expression. For outputs p, q, r, s on digits 0 through 3, the letter indices are 4p + q and 4r + s. For example, bo is the identity. |
| C | Take the four preceding results in order. If the first equals the second, return the third. Otherwise return the fourth. |

Mode a just reads. Mode b saves X before reading. Mode c pops the most recent save and reads with that value available as Z. Saves and returns must balance and a return requires a pending save. Each result becomes the new X. Repeated variables in one expression always refer to the same digit. Uncertainty here records possibilities without assigning probabilities.

For example, `YYttZYC` compares Y with the constant 3 produced by `Ytt`. On equality the result is Z, otherwise Y. In `YYttZYC0bacbebbclcl` the first b after the delimiter means initial digit 0. The five frames are `ac be bb cl cl` with spaces added for display.

## Use the interpreter

```python
from vmv26 import Kernel, ROOTS, domain, decode
from expansion import retrieve, spell

reader = Kernel()
p = reader.compile("YYttZYC")
answers = p.stream(domain("b"), decode("acbebbclcl"))
assert "".join(ROOTS[m] for m in answers) == "cebec"
assert reader.run(retrieve("bce", 2))[-1] == "c"
table = bytes((x + y + z) % 4 for x in range(4) for y in range(4) for z in range(4))
assert reader.compile(spell(table)).table == table
```

A caller can pass an iterator of mode and mask pairs to `stream`. Consume it through completion to detect unclosed saves. Use `run` if the whole message must validate before accepting output.

## Reproduce the measurements

Use Python 3.12 in Pair-2.6. Leave assertions enabled. The first check is a quick verification. The second regenerates the full reference runs in temporary storage and compares results, ignoring timing differences. The third repeats the exploratory rule construction and retrieval tasks.

```sh
python checks.py runs
python checks.py runs --deep
python expansion.py runs
```

To refit the models, the GitHub checkout needs `python restore.py` once from its root. The standalone Pair-2.6 ZIP already has the necessary 2.5 sources and three checkpoints in the adjacent Pair-2.5 folder. These commands run from Pair-2.6 on Linux with Python 3.12.16, NumPy 2.3.5 and PyTorch 2.9.1 on CPU.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r ../Pair-2.5/requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python train.py repeat
python experiment.py repeat
python checks.py repeat --extra
python checks.py repeat --deep
python expansion.py repeat --record
```

The token audit also needs Node.js, npm and [Qwen3-0.6B tokenizer.json](https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/tokenizer.json). The audit checks the tokenizer digest in [cost.py](cost.py). Replace the last argument with the actual file path.

```sh
npm ci
python -m pip install tokenizers==0.22.2
python cost.py repeat /path/to/tokenizer.json
```

The following optional steps rebuild the local HTML file and compare browser predictions to the saved Python runs. Use `repeat` in place of `runs` for both commands to test a refit.

```sh
python build.py runs
python -m pip install playwright
python -m playwright install chromium
python test_ui.py runs
```

## Scope and license

The grammar and memory are supplied by the interpreter. Each trained reader contributes its own local predictions. VMV 2.5 readers require the 2.6 interpreter and a new comparator to use this format. See [RESULTS.md](RESULTS.md) for controls, costs and limitations. Distributed under [MITNC-1.0](LICENSE).
