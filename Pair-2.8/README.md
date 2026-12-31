# VMV 2.8 · A convention chosen by the models

[Study results](RESULTS.md) · [Offline explorer](Pair-2.8.html) · [Plan before scoring](PLAN.md)

Download the HTML file and open it locally. The explorer replays the actual answers from 30 model sessions. Change the tokenizer, inspect a failure in both formats, or change the number of repetitions to project how much reusing the spelling would cost. Only the first repetition was measured.

## Verify without models or downloads

Use Python 3.12 in this directory with assertions enabled. No Python packages, old archives, checkpoints, Git history or API key are needed.

```sh
python verify.py
python verify.py --deep
python score.py
```

The quick check reconstructs the negotiation, cases and prompts, rescores both roles, and checks the offline page. It uses the recorded token counts. The deep check also enumerates all 15,552 formulas per task with a separate integer evaluator. It requires every consistent formula to agree over the entire domain. The generation path uses a factorized consistency check instead. Neither verifier reruns a model.

## Read or write a spell

The 2.7 task tests one equality between distinct X, Y and Z variables. Each variable has a digit value from 0 through 3. Each branch chooses an input variable and applies a permutation of 0123. A spelling is exactly 12 characters long.

| Positions, counting from 1 | Example | Interpretation |
|---|---|---|
| 1–2 | XY | Two compared variables |
| 3–7 | Z2031 | If equal, select the digit at position Z of 2031, starting at zero |
| 8–12 | X1320 | Otherwise select the digit at position X of 1320, starting at zero |

```python
from pilot import parse, decide
rule = parse("pair", "XYZ2031X1320")
assert decide(rule, "112") == "3"
assert decide(rule, "310") == "0"
```

The parser above is for evaluation. The learner in the study received the text directly. It did not have the parser, a lookup service or a feedback channel.

## Reconstruct the design exchange

The two directions each used three fresh sessions. For files in [design](design), a denotes GPT-6.3 Astra and s denotes GPT-6.2 Sol. Numbers 1, 2 and 3 indicate the stage. The literal replies are stored with one final file newline, excluded when counting tokens. The function `reconstruct()` in [contest.py](contest.py) returns all six exact experimental prompt and reply pairs.

1. Send [the design prompt](design/propose.txt) to each model independently. Archive its guide and four spellings.
2. Insert that complete answer at `{message}` in [the partner prompt](design/revise.txt) and send it to a fresh instance of the other model. Archive its decoded arrays, guide and new spellings.
3. Insert the last five lines of that response in [the final prompt](design/decode.txt). Send it to a fresh instance of the first model to decode the last four rules.
4. Run [the selection procedure](design/selection.json) before measuring held-out tasks. The winner is a2, Astra's reuse of Sol's original guide. The code's pair parser describes that winning syntax. A new design yielding a different syntax needs a corresponding independent scorer.

All participants used their default reasoning settings. The messages were relayed as text, with no prior conversation history. The models could see the explicit design exchange when included in the prompt. The final evaluation did not carry conversational memory across trials. No weights changed.

## Study records

The [task generator](family.py) keeps the 2.7 semantics and samples 24 distinct rules using seed 2828. For each example XYZr the first three digits are the input and the fourth is the answer. A teacher sees 12 examples per rule. A learner sees eight new inputs per rule. A response is scored on the whole line, including leading zeroes.

- [cases.json](cases.json) gives the evidence, all 64 target values and held-out answers. Never send this file to either participant.
- [prompts](prompts) contains one shared teacher prompt per batch and format and one learner prompt per direction. [replies](replies) contains 24 final answers. Filenames identify the batch size, pair or json format, teacher model, then role. In `8-pair-s-learn.txt`, for example, Sol taught Astra.
- [scores.json](scores.json) includes exactness, fidelity to the sent spelling, paired comparisons and message digests. [tokens.json](tokens.json) stores counts in the order teacher prompt, teacher reply, learner prompt, learner reply. [controls.json](controls.json) covers the two exploratory checks.

To run a fresh trial, work in a copy. Preserve the design selection for the same spelling. Send the teacher prompts to fresh sessions and store the literal replies. Run `python pilot.py` to rebuild the learner prompts with those replies. Give each new learner only its own prompt and record its uncorrected answer. Use `--record` with the scoring and control commands below, then rebuild the viewer. A fresh run can yield different replies. The historical HTML commentary describes this recorded run.

## Independently recount tokens

Use Node.js and npm, Python 3.12 and the [Qwen3-0.6B tokenizer](https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/tokenizer.json). The script verifies the tokenizer digest. Only its tokenizer is used.

```sh
npm ci
python -m pip install tokenizers==0.22.2
TOK=/path/to/tokenizer.json
python contest.py --tokenizer "$TOK"
python score.py --tokenizer "$TOK"
python controls.py "$TOK"
```

The first two scripts compare with the stored counts unless `--record` is specified. The third checks alternative spelling lengths and teacher consistency. All records measure visible text using two tokenizers. They do not measure inference latency or hidden tokens.

## Rebuild and test the offline viewer

```sh
python build.py
python -m pip install playwright
python -m playwright install chromium
python test_ui.py
```

The project retains [MITNC-1.0](LICENSE). Third-party components retain their own licenses.
