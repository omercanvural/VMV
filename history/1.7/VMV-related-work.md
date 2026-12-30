# VMV and the closest published work

**Research snapshot • 29 December 2026 • Pair 1.7**

The closest match to the original idea is **GlossoGen**. The closest matches to the implementation are **Language Transmission Simulator** and **Neural Language Interpreter**. They address different parts of the same question. Can a language become easier for machines to learn, cheaper to transmit and reliable to execute?

The case for releasing VMV rests on its **controlled comparison**. The command meanings stay fixed while the grammar and the model that executes it can change. Anyone can inspect the competing spellings, train the networks from random weights and check the predictions against an exact reference.

## Five projects worth reading first

| Work | What the authors did | Where VMV differs |
|---|---|---|
| **[GlossoGen](https://arxiv.org/abs/2609.01491)** · Stengel-Eskin et al., 2026 preprint · [Code](https://github.com/agencyenterprise/GlossoGen) | In a cooperative game, LLM agents developed conventions under pressure to communicate efficiently. Some newcomers picked up a language through use, including weaker models that struggled to create one. | VMV 1.7 measures supervised learning from scratch. It gives researchers the exact meaning of each message. Spontaneous transmission to a new partner remains a separate test. |
| **[When LLMs Develop Languages](https://proceedings.mlr.press/v306/pei26a.html)** · Pei, Huang and Wang, ICML 2026 · [Code](https://github.com/pzqpzq/LSF_MDia) | Existing LLMs invent reusable symbolic systems and refine them using task correctness and token cost. A router selects protocols for a query. | VMV trains a small executor directly on symbols and state transitions. Its measurements include examples and CPU time to learn a grammar. |
| **[Co-evolution of language and agents in referential games](https://aclanthology.org/2021.eacl-main.260/)** · Dagan, Hupkes and Bruni, EACL 2021 | The Language Transmission Simulator lets agent architectures evolve while populations learn to communicate which object is intended. | VMV searches a specified set of grammar changes and learner designs. It tests whether a command produces the correct six outputs on previously unseen programs. |
| **[Gradient-Based Program Synthesis with Neurally Interpreted Languages](https://proceedings.iclr.cc/paper_files/paper/2026/hash/c9cde817d04811ba28e44071bd9f76a5-Abstract-Conference.html)** · Macfarlane et al., ICLR 2026 | Neural Language Interpreter learns discrete primitives and a neural executor together. It searches for programs from input and output examples. | VMV fixes the action meanings and supplies the command at evaluation. This makes the same computation available in multiple spellings for comparison. |
| **[Learning Efficient Linguistic Protocols for Agent Communication](https://arxiv.org/abs/2612.39676)** · Lim and Titov, December 2026 preprint | ELPAC optimizes communication with fixed model weights. It accounts for the costs of writing, reading and decoding a message. | VMV isolates the cost of learning and running the receiver. Sender generation and full conversational overhead are still unmeasured. |

## Why a shorter language can take longer to learn

On the 256-effect test, VMV used **4.33 symbols per command** versus **6** for the explicit version, a 27.8% reduction. Each three-digit action name counts as one symbol. With the o200k_base tokenizer, the same 756 isolated commands cost 2,848 versus 3,894 tokens, a 26.9% reduction. Compared with VMV 1.6 at 2,882 tokens, the improvement was only 1.2%. Message boundaries and the six starting states are excluded.

The selected VMV learner reached the validation target after a median **8,640 training examples**. The tuned explicit version needed **6,480**. Both finished with every output correct on the held-out test. The explicit spelling tells the receiver exactly which operation goes in each position. Compression makes it learn how to assign those operations.

A useful control is to keep the architecture fixed and retrain it on each language. The selected architecture reads the length and final symbol to decide where to look. On the earlier grammar, important markers can occur in the middle. Final accuracy fell to **39.38%** with that architecture. Tuning the receiver for the earlier grammar restored **100%**. That contrast is evidence for a specific match between grammar and learner.

The results come from Pair 1.7, recorded in `runs/summary.csv`, `tokens.json` and `runs/bounds.json`. All three language versions share the same meanings and training draws within a paired seed. Eight seeds share 756 test programs, each with 16 starting vectors per seed. The 96,768 evaluations per system reuse those programs. The two external LLM studies and VMV use different tasks, budgets and metrics, so their reported savings cannot be ranked directly.

## Other useful precedents

- **New learners.** [Li and Bowling, NeurIPS 2019](https://papers.neurips.cc/paper_files/paper/2019/hash/b0cf188d74589db9b23d5d277238a929-Abstract.html) periodically replace agents to study how ease of teaching shapes languages. [Their implementation](https://github.com/FushanLi/Ease-of-teaching-and-language-structure) and [DeepMind’s experiments](https://github.com/google-deepmind/emergent_communication_at_scale) are good starting points for a new-listener test.
- **Grammar and efficiency.** [Lian, Bisazza and Verhoef, EMNLP 2021](https://aclanthology.org/2021.emnlp-main.794/) study word order, inflection and pressure for shorter messages. [EGG](https://github.com/facebookresearch/EGG) provides a broader toolkit for training communicating agents.
- **Verification.** [Gross et al., NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/file/90e73f3cf1a6c84c723a2e8b7fb2b2c1-Paper-Conference.pdf) prove performance bounds for small transformers on a maximum-finding task. VMV uses a narrower numerical check on the learned routing and action probabilities of a particular network family. Its weakest sufficient bound was 0.9267, above the 0.5 needed for a unique winner. This check assumes canonical input and the specified arithmetic.
- **Wire formats.** [EAP](https://github.com/kagioneko/esoteric-ai-protocol) and [A2AL](https://github.com/mcornelison/A2AL) specify compact agent messages. These projects are relevant to message design and parsing. Their existence alone says little about learning speed.
- **Internal reasoning.** [COCONUT](https://github.com/facebookresearch/coconut) studies reasoning in continuous latent states. A model's ability to read and write an external dialect does not identify the form of its private computation.

## A test that would move the project forward

Freeze the action meanings and let two agents develop a convention on training tasks. Replace the receiver with a fresh one. Give it only message examples and observable outcomes, withholding the dictionary and grammar. Compare against VMV 1.7, explicit six-word commands and a randomly relabeled VMV control. Use the same held-out meanings, learner budgets and multiple seeds.

Count total communication, including teaching and corrections. Track examples to 95% accuracy, compute on both sides, exact execution on unseen commands and performance after another receiver swap. A compelling result would be a shorter convention that also costs less to teach and execute on a second task.

## Scope

This was a targeted search of papers, conference proceedings, preprints and public repositories covering language emergence, protocol efficiency, architecture search, neural execution and model verification. It identified strong precedents for each ingredient. I found no exact match for this six-channel experiment and its controls in the sources reviewed. The search cannot establish priority or uniqueness. External results are author reports. Only VMV was rerun for this review.
