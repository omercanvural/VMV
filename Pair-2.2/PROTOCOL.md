# VMV 2.2 · Asking about one word

The VMV action core is unchanged. The new layer provides turn-taking around one word. It requires no operation IDs, definition sheets or spelling patches on the wire. A programmed routine supplies this layer to frozen readers that cannot process conversation directly.

## Framing

One operation changes a single digit in {0, 1, 2, 3}. Commands have six independent positions. The existing alphabet treats each ASCII letter and each three-digit group as one symbol. Each distinct operand appears once. The pattern and optional ending determine which positions use each operand. Synthetic focus words use randomly assigned names in the range 600 through 999, outside the existing alphabet.

The channel has one active word and one outstanding question at a time. Focus selection, turn boundaries and the distinction between a command and a question are external. A new word can be pointed out in an observed command or sent alone. Both participants must agree on the focus. A request always concerns that word in isolation. No hidden characters, natural-language glosses, or semantic labels are needed.

## Questions

| Form | Reader request | Speaker reply |
|---|---|---|
| `x4` | Evaluate input x | One result digit |
| `xy4` | Evaluate distinct inputs x and y | Two digits in that order |
| `d6` | Evaluate the three inputs other than d | Three digits in ascending input order |
| `xb5` | Return bit b of the output at x | One binary digit, with b=0 for low and b=1 for high |

Here x, y and d are digits 0 through 3. The last digit marks the request type. The 5 form serves as a comparison. The usual strategy needs only 4 and 6. Leading zeros matter. Reject malformed questions, duplicate inputs and invalid replies. Do not combine messages before counting tokens.

The speaker repeats its active spelling in all six network input positions, supplies the requested starting digits in order and pads unused inputs with zero. In an isolated word, each routing choice produces the same action distribution. The fast path takes the maximum directly from the action logits. The verification script checks this against full neural inference for every word and input.

## Receiver procedures

**No example.** Ask `014`, then `234`. The two replies determine all four outputs. A receiver with a complete action inventory filters all known words by the replies. A receiver with a smaller inventory searches for a short sequence using the same four outputs.

**With an example.** Start with the observed command and its six starting and final digits. Substitute possible actions in the focus position and run the old reader. Variation between predictions reveals which positions depend on the word. If three inputs remain unknown, request the complement of the known input with `d6`. For one or two, request exactly those inputs with the 4 form. Stop when the result is determined. A fresh episode always starts empty.

**Complete inventory.** For new spellings of old actions, exclude existing command operands from consideration since operands in this task have distinct meanings. A candidate must predict the observed outcome and agree with later replies. A missing or ambiguous match is an abstention. A confidently wrong match still counts as a failure. The immediate-execution alternative asks only about starting digits that affect disagreement on one pending command.

**Small inventory.** Start with the four inputs in order. Run each of the 21 familiar actions in isolation, in batches. Extend surviving states in breadth-first order up to four actions. Keep the earliest path to each state. Discard any state that merges two inputs required to have different outputs. A deterministic suffix cannot separate equal values. Search is temporary and stores no cross-episode lookup. If no sequence matches, report failure.

**Execution.** For a new command, infer affected positions by varying the substitution. Apply the sequence prefix to those positions, insert its final action in the command and run the reader on the adjusted start. For a single known match just substitute that word. Erase the binding after the four transfer commands. No prediction weights change.

## Limits

The four-input contract is strong. The accumulated evidence can be written as the complete truth table of one operation. Context-sensitive actions and unfamiliar routing rules require other tests. The sender and receiver assume honest, noiseless replies and correct turn boundaries. Neither focus discovery nor transport cost is included in clarification tokens.
