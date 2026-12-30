# VMV 2.3 · Grammar questions

## What is fixed

An operand changes one digit in 0–3. A command acts on six independent positions. Each operand is written once, can control multiple positions and must control at least one. Positions are numbered left to right. The number of operands and optional final marker select a rule. Letters and fixed three-digit groups are the existing word alphabet. The VMV 2.1 cycle, swap and merge primitives, model weights and command syntax are unchanged.

An external channel supplies the command, the word under discussion, turn boundaries and the distinction between a question and a reply. In the cold historical test both sides process words from left to right before discussing grammar. One exchange is one question and one answer. There are no extra word IDs in a question. The channel is assumed to be reliable.

All 62 code characters use this order, starting at zero.

```
0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz
```

These are integer encodings. The endpoints need the same convention. A reply can reveal substantial information even when it occupies only one token.

## Words

The questions `L` and `R` are the VMV 2.2 probes `014` and `234`. They ask about the active word's behavior on inputs 0 and 1, then 2 and 3. For either pair, encode the two ordered outputs a and b as character number 4a+b. The reader checks its own familiar words against each answer through its prediction interface. An unresolved match fails. This experiment concerns older readers with a full inventory of 256 actions. The 21-action composition search remains a separate 2.2 study.

## Grammar

Number the operands from zero in written order, omitting the ending marker. Let n be the operand count. The first question is `7`. Ask `8` if n exceeds 2 and `9` if n exceeds 4.

| Request | What the speaker tests |
|---|---|
| `7` | Which positions use an odd operand index? |
| `8` | Which positions use an index with the twos bit set? |
| `9` | Which positions use an index with the fours bit set? |

Each participant can find distinct familiar words that return 0 or 1 at input 0 by running its own network on isolated words. To answer, the speaker creates an otherwise identical command with distinct substitutes. An operand matching the question gets a word returning 1. Other operands get words returning 0. Run the command with six zeros. This reveals the six affected positions by observation. There is one full speaker prediction per grammar question after calibration.

Read the resulting six bits as a binary number, leftmost bit first. Both groups are nonempty, so only integers 1 through 62 can occur. Subtract one and send the corresponding character. At the reader, reverse the operation. Add the recovered bits in each position with weights 1, 2 and 4, treating omitted higher bits as zero. Reject invalid outputs, missing operands or indices outside 0 to n−1. The result is a complete assignment of command positions. It can be kept temporarily for another command of the same form within a stable session.

A simpler comparison asks `A`, `B`, and so on about individual operands, inferring the last by elimination. It costs n−1 exchanges.

## Example from lineage 1800, command 3

The word assignments for `q074v` become `m` and `074` in the old dialect. The ending `v` selects the rule. The grammar question `7` elicits `F`, character 15. Adding one gives 16, or `010000` in six bits. Only the second position uses operand 1. The other five use operand 0.

The reader has previously tested its own six-word form to determine the order of its six positions. In this case the order is unchanged. It executes `m074mmmm` on `110033` and obtains `300000`. The lexical repair by itself produces `000003`. Both words together cost four exchanges and the grammar costs one. That is ten extra payload tokens from scratch. Word focus, the command, initial digits, result and transport overhead are outside this count.

## Optional packing for five or six operands

The speaker can conduct the three probes locally, then rank the resulting route in lexicographic order among all six-position sequences that use each operand at least once. `G` and `H` ask for the high and low base-62 digits of the rank. The receiver unpacks the rank procedurally by counting possible completions of each prefix. No stored list of routes is needed.

For n labels, m labels still missing and k positions left, the number of completions is the alternating sum of binomial(m,i) times (n−i) to the power k for i from 0 through m. See packed.py. This option serializes the entire inferred rule. It saves a round trip but keeps all three local interventions. Use the default questions for two to four operands. The comparison assumes agreement on the mode in advance.

## Boundaries

The algorithms trust a single fixed rule per form and assume access to substitute-word predictions. They cannot detect all changes silently. Revalidate when the conversation changes dialect. No model training, interpreter sheet or prearranged word translation is used. Calibration does real work. Per participant it tests 256 isolated words in a batch to select substitutes. An old reader additionally runs three local tests of its six-word form. Word matching tests 256 candidates and then 16 more per cold word. The standalone routine supplies the policy for which questions to ask. Qwen's independent trial uses one local stop symbol `0` and separately measured prompt tokens.
