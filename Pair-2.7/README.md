# Pair 2.7 · Teaching without retraining

[Main results](RESULTS.md) · [Offline comparison](Pair-2.7.html) · [Raw model conversations](handoff/responses) · [Symbolic agents](peers.py)

## Start in under a minute

Open Pair-2.7.html locally. It is a replay of recorded transfers. Click any cell to see the teacher's rule, what that rule implies and the learner's predictions. Use the slider for a cost simulation at other batch sizes.

For the offline checks use Python 3.12 with assertions enabled. A GitHub checkout only needs Pair-2.6 and Pair-2.7. The downloadable experiment package includes the required subset of Pair-2.6. Neither needs historical archive restoration. From Pair-2.7 run the following.

```sh
python verify.py
python verify.py --deep
python ablation.py
```

The first command rebuilds the model cases, rescores the saved responses, checks the syntax against 2.6 and verifies symbolic outputs. The second repeats the symbolic experiments and compares the records excluding timing and environment fields. The third temporarily substitutes plain arithmetic for all neural predictions and compares nine files byte for byte. It reads the frozen files to verify their digests and equality. No weights change.

## Repeat the model pilot

Read the [pilot plan](handoff/PLAN.md). Task generation and scoring need only the standard library.

```sh
python handoff/score.py
```

The [teacher prompts](handoff/prompts) specify the mapping for each format. File prefixes a and s identify the **teacher**. The other model is the learner. The participants were GPT-6.3 Astra and GPT-6.2 Sol with the interface's default reasoning settings. A session started with exactly one experimental prompt and no conversation history. The messages were passed manually and recorded as UTF-8 text with a final file newline that is excluded from counts. Platform instructions and generated reasoning are outside the experiment.

For a fresh run use a separate copy of the folder. Run `python handoff/bench.py` to regenerate the four teacher prompts and the reference cases. For each format and direction use fresh, isolated sessions, with tool use disabled. Send only the matching teacher prompt, save the literal response in `handoff/responses/{a|s}-{format}-teacher.txt`, and use `learner(fmt,generate(),lesson)` from [bench.py](handoff/bench.py) to construct the other model's prompt. The saved learner prompt matches the original run only. Save the new answer in the corresponding learner file. Run the scoring command with `--write --tokenizer` as below. New responses can differ. The score script parses a narrow expression format without running model-generated code.

The test family contains three comparison pairs with 72 possible expressions per branch (three variables times 24 permutations). Multiple spellings can agree exactly. The generator checks that every consistent choice of branches has the same outputs as the target on all 64 triples. Neither model sees the generator, target, intermediate scores or the other formats.

## Use the symbolic protocol

```python
from peers import Reader, Space, probe, respond
from teaching import bind

teacher = Reader(2601)
pupil = Reader(2602)
code = "XXhhYZmpC"
source = teacher.interpret(code).table
guess, questions, early = probe(Space(pupil), lambda q: respond(source, q))
assert guess.table == source
print(questions, guess.code)
print(bind(pupil, "D" + guess.code + "0bacab"))
print(pupil.execute("D0bacab"))
```

A teacher can transmit `D` followed by the expression, with `R` as acknowledgment. A later call uses `D0` followed by a VMV 2.6 initial support and frames. To define and use a rule in one message, send `D`, the expression, then the ordinary 2.6 payload beginning with `0`. The eight one-letter names D through K are local to one conversation. A name refers only to an earlier definition, with no recursive references. The base grammar is unchanged.

During query-only teaching, the teacher announces a name. Each learner question encodes the cell index 16X + 4Y + Z as two base-16 letters from `abcdehiklmnoprst`. The single-letter answer uses b, c, e or l for 0 through 3. The learner groups compatible true and false arms by condition, counting possible spellings including duplicates. It chooses the query minimizing the largest surviving group of spellings. Once all remaining expressions agree on every cell, it installs a representative and replies R. A four-question guess is recorded before convergence. In the ordered control it asks about successive cells starting at zero.

In verification mode the pupil instead sends P and a spelling, or P alone after rejection. The teacher compares all outputs and accepts with R or sends the full table. The optional repair protocol sends U and triples of two address letters plus one corrected output, or T and a 32-letter table if shorter. A table packs consecutive digits by the index 4a + b. A direct table lesson starts with the chosen name and digit 0. For newcomers, digit 1 joins missing definitions in dependency order. The receiver knows which type of exchange is underway.

The search considers one equality between a coordinate and a constant, or between one operand and a permutation of another. The branches can use constants or permuted operands. The previous named rule, when present, is an additional operand. The teacher selects a shortest valid expression by character length with lexical tie breaking. Constraints and examples are private inputs to this search. The main plan and follow-ups are in [PLAN.md](PLAN.md), [EXTENSION.md](EXTENSION.md) and [DEPTH.md](DEPTH.md).

## Generate separate output and measure tokens

The first three commands can run without the tokenizer argument on the last two. To replicate all counts use Node.js, npm and Python 3.12 with the [Qwen3-0.6B tokenizer file](https://huggingface.co/Qwen/Qwen3-0.6B/blob/main/tokenizer.json). The tokenizer digest is checked. No Qwen weights or inference are involved.

```sh
python -m pip install tokenizers==0.22.2
npm ci
TOK=/path/to/tokenizer.json
python study.py repeat
python followup.py repeat "$TOK"
python depth.py repeat "$TOK"
python cost.py repeat "$TOK"
python arbitrary.py repeat "$TOK"
python handoff/score.py --tokenizer "$TOK"
```

For a fresh model experiment in a separate copy, replace the final command with `python handoff/score.py --write --tokenizer "$TOK"`. To rebuild and optionally test the offline viewer, run the following.

```sh
python build.py
python -m pip install playwright
python -m playwright install chromium
python test_ui.py
```

The [MITNC-1.0 license](LICENSE) applies. Third-party dependencies retain their own terms.
