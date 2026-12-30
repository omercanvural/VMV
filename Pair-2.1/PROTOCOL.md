# VMV 2.1 wire and learning protocol

## The fixed part

Operations transform one of four digit values. A complete program has six independent positions. The three fixed operation tables in slot order are 1230, 1023 and 0122. Apply an operation by indexing its table with the current digit, starting at index zero.

The portable receiver starts from the identity 0123. For each known table in discovery order, append each primitive in slot order and retain a new table on its first occurrence. This produces 256 unique tables. Their discovery indices are the operation IDs. If the loaded primitives fail the coverage check, compilation stops. Coverage alone cannot establish that the three slots have the intended meanings. Confirm the slot order and the calibration results.

The core includes a programmed interpreter for this composition procedure, the six output positions and wire framing. Three primitive meanings are learned. Names for the primitives are fixed within a lineage, and may differ across lineages. The three positions for an archived model are obtained from its original sender mapping. The portable path reads the argmax over each selected action row, then uses the interpreter in place of the model's original routing.

## Alphanumeric body

Read an ASCII letter as one symbol and a group of three decimal digits as one symbol. Take the ordered list of word names from alphabet.json at zero-based positions 4–24 and 33–267. The eight reserved ending letters occupy positions 25–32. Each distinct operand occurs once in an alphanumeric body. A routing rule is selected by operand count and final marker. Message boundaries and the chosen transport are external.

A definition sheet begins with 256 three-digit operation IDs, in word name order. The remaining six-character records each hold an ending letter or 0 for no ending, then a five-digit decimal number. Convert that number into six base-six digits with leading zeros. Each digit selects a zero-based word position in the message. The word count is the highest selector plus one. The pair of word count and marker must be unique. A full sheet contains nine records in the main experiment and fifteen in the new-form test.

An update requires the exact previous sheet. Send a three-digit count followed by that many three-digit slot indices. For each cycle add 256 to the last slot to mark its end. Each slot receives the next slot's old value, with the first value wrapping into the last. Append the complete new routing section. A stale or wrong base may silently change semantics. Use a full sheet when uncertain.

## Self-contained transport

The simple inline control uses the first-occurrence order of distinct operations. Map those positions to labels 0, 1, and so on. Enumerate all six-position patterns by starting with 0 and appending each possible label from zero to the largest seen plus one. There are 203 patterns. Send the three-digit pattern index in lexicographic order followed by the distinct three-digit operation IDs.

The packed version sorts the same patterns first by number of distinct labels and then lexicographically. Give each pattern with n labels a successive interval of size 256 to the power n, starting at zero. Add the big-endian integer formed from the n operation IDs as bytes to the start of the interval. Transmit that integer in decimal without padding. Reject duplicated IDs, unused encodings, malformed strings and out-of-range values. Use integer arithmetic. A JavaScript implementation should use BigInt. These commands need the fixed interpreter and primitive meanings, with no version-specific sheet.

## How the dialects changed

Each line starts with its saved VMV 2.0 policy. Each handoff teaches a new neural reader using commands, starting states and six correctness bits per attempt. A compiler converts that model back to a speaker only if all 256 action names and nine routing rules are recovered exactly. Promotion is separate from the novice threshold.

Each generation proposes inheritance plus 24 edits, including rare-word swaps, larger permutations, reassignment of short spellings, reordered terms and reassigned endings. The guarded branch evaluates candidates on all earlier readers in its own line, including the saved 2.0 model. Its 96% cutoff applies only to development programs. After the screen, up to five candidates receive three paired 6,048-trial probes each. Candidate loss gives 60% weight to normalized token count, 25% to mean learning time and 15% to the slowest time. The search cannot access held-out reader outcomes. The additional grammar test starts after selection, samples six unused equality patterns per free line and chooses from 16 order and ending proposals each using 48 development meanings. It holds out 84 more per pattern.

## Training and evaluation

The original corpus, task generator, receiver and optimizer come from Pair 2.0. Native learners process 54 examples per batch. After 864 examples the teacher favors underrepresented operation and state combinations. It softens logits and restarts the optimizer after 4,320 and 8,640 attempts. Every 432 examples a separate 432-example validation check measures exact six-digit answers.

The reduced calibration uses randomly initialized receiver weights on three action slots. Each six-command batch balances all 12 primitive and state combinations, three times each. The only training updates use correctness bits. The stopping check examines all 12 action argmax values against the calibration key after every batch. Three consecutive perfect checks are required. This is a diagnostic that uses the teacher's key, with no label gradients. Native learning and calibration do not have interchangeable success criteria.

Both the old and new readers route independently of starting values. Testing each of the four possible values on every output channel therefore suffices to check every possible six-digit start. The reported sampled accuracies use 16 starting vectors per program. The original 756 held-out meanings are reused across lineages and versions. The study reports descriptive comparisons across eight related lines. It does not measure general intelligence, general-purpose language learning or internal reasoning.
