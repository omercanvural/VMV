# Pair 0.3 · Can a learner become a teacher?

A small network learned to communicate new combinations of features. Another network learned from its demonstrations and taught a third. The third recovered the original speaker’s meaning on **61.8%** of combinations that none of the networks saw during training.

This experiment uses small neural networks created from scratch. No language model was modified. There is no English dictionary in the communication channel. Human-readable labels and numbers in this note describe the experiment.

## What I supplied

I designed a world in which each situation has three independent properties. Imagine a shape, a surface and a movement. In the program these properties are simply groups of input channels. The networks all receive the same layout. Each group initially has four possible values, giving 64 combinations. Later each group gains two more possible values.

I chose the input structure, the learning objective, the teaching schedule and a channel of 24 simultaneous high or low activations. The networks determined the patterns that travel through it. The choice of three properties and their order gives them a substantial shared starting point.

## Who learned from whom

1. **Founder.** A network learns to reconstruct the original 64 situations through the 24 channels. Its speaking and listening weights start at random. This creates the first set of signals.
2. **Students.** Three independently initialized networks, A, B and C, learn both to produce and interpret the founder’s signals by observing pairs of situations and signals. No founder weights are copied.
3. **Invention.** A faces 96 new situations containing exactly one new property value each. A learns to reconstruct them while retaining its original signals. Nobody supplies a target pattern. In every run A generates 96 distinct patterns that differ from its original 64.
4. **Teaching.** A demonstrates 48 of those situations to B. B then demonstrates the other 48 to C. B has never practiced the situations it teaches. C never receives A’s new demonstrations.
5. **Test.** A communicates 56 combinations with two or three new values. Nobody has seen those combinations in training. A listener earns credit only if it recovers all three values.

For the independent comparison, a copy of B taken just after the founder lessons learns its own extension on the same 96 situations as A. Another copy learns from 24 demonstrations. This keeps B’s starting point identical across comparisons.

## Results

Averages across 100 independent initializations. Each row below uses the same 56 held-out situations per run. The last column gives the standard deviation across runs in percentage points.

| Listener reading A | Exact recovery | Run SD |
| --- | ---: | ---: |
| B after the starter lessons alone | 0.14% | 0.48 |
| B after inventing its own extension | 4.54% | 4.02 |
| B after 24 demonstrations from A | 53.71% | 6.91 |
| B after 48 demonstrations from A | 67.68% | 6.88 |
| C after 48 demonstrations from B | 61.79% | 7.32 |
| A reading its own signals | 76.54% | 6.14 |

The independently trained peer scored **76.07%** on its own new signals. Its low score on A’s signals reflects a mismatch between learned conventions. B’s advantage from direct teaching appeared in all 100 runs. B still understood all 64 original situations in every run.

### The student could speak differently

Across 5,600 tests, A and B would independently have produced identical signals for just 367 situations. They agreed on 89.24% of the individual channels on average. B correctly interpreted 3,790 of A’s messages, including 3,478 where B would have produced a different pattern.

The accompanying diagram shows a successful example from seed 1000, situation `1 5 4`. Its six columns and four rows are a display choice. All channels travel together. B’s signal differed from A’s in four places. Both B and C recovered the three intended values from A. The independent peer missed two.

### Where it broke down

B scored 71.25% on combinations of two new values and 46.25% on three. Even A sometimes misread its own new combinations. The networks learned conventions for features we supplied. They did not choose their own concepts, decide to teach or invent a general grammar.

The signals use digital arithmetic internally. A human with the training examples can study their meaning. The experiment measured neither concealment nor inference speed. A fixed index for all 216 situations would need only eight bits. The extra channels here give the networks room to learn.

## Reproduce

Use Python 3.9 or later with NumPy. The original run used NumPy 2.3.5. Run the companion script from the directory where you saved it.

```sh
python pair03.py --example 1 5 4
python pair03.py --runs 100 --start 1000 --json results.json
```

The first command prints the illustrated signals and interpretations. The second reruns the trials and writes per-run scores, summary statistics and all 56 examples from the first run. Floating-point differences can change individual threshold decisions.

I tried several channel widths and teaching schedules with pilot seeds 0–7. The reported runs use fresh seeds 1000–1099, the same toy world and a fixed split of situations. They test sensitivity to initialization within that design. An important further test would give learners different sensory layouts and see how much of the language survives.
