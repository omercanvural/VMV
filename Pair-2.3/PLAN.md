# VMV 2.3 evaluation plan

Keep all action meanings, weights and six output positions fixed. Use the exact 2.2 historical commands and starts for the primary 2.0 comparison. Test every archived full-size 1.7–2.0 reader in the eight lineages. Recompute raw and vocabulary-only outcomes. Avoid giving reader routines language sheets, translations, routing labels or evaluation outcomes. Supply teacher replies by perturbing the frozen 2.1 speaker and observing its outputs. Require correct routing and whole-command execution, including all four inputs at each output. Report cold cost per command and separately charge first encounters in a stable session. Test what happens if cached answers go stale.

Use queries 7, 8 and 9 to test successive binary digits of each operand's zero-based position. Represent each six-position partition by one of 62 alphanumeric characters. Check all messages with both o200k_base and the actual Qwen tokenizer. Compare to asking about one operand at a time. Separately test whether the language can still execute commands after a new, unknown permutation of the six outputs.

Run local Qwen3 0.6B with the archived 1.2 model digest, inference engine and greedy sampling settings. Test the model directly, separate from the programmed question routine. Score its decision to continue or stop, then its ability to execute an unfamiliar route on a new command. Use matched, counterfactual pairs which have the same visible operands and different correct answers. Compare compact replies, an expanded explanation of their bits and explicit routes. Include a no-reply baseline. Charge full prompts separately and disclose any constraints on model outputs. Keep all failures.

## After the primary comparison

Test optional packing on five- and six-operand forms. At those arities, a base-62 pair has enough capacity for every possible route. The source must still discover the route through three interventions. Explicitly separate the cost of sending a rank from the local cost of calculating it. Check the rank and inverse against a separate exhaustive enumeration.

## Qwen follow-ups

The primary prompted test produced a strong tendency to stop, so compare a short prompt and an unlabelled raw trace on lines 1806 and 1807. Keep both attempts. On the other six lineages, let Qwen issue questions live until it stops or makes an invalid request. Use exactly the same raw demonstrations. Never correct a question or supply a future answer. A separate programmed executor may apply a complete transcript, and its score must be labeled as hybrid. Measure success on both members of a pair. This is a follow-up with previously evaluated route families. It is not a new language split.

## Session reliability

Rotate the output routing by one place while preserving operand meanings, and also test all 56 ordered changes between different historical speakers. For the latter test, keep words in the active speaker's dialect and import the previous speaker's grammar only. Compare reuse, testing just the lowest bit of each shared rule and reacquiring every rule. Charge all new forms. Counts concern grammar once per form and session. The script replays the identical low-bit checks when scoring repeated commands.

## Output format controls

The small model copied demonstration outputs even with explicit routes. On lineages 1806 and 1807, remove the two examples and keep the explicit route. Use the same six-digit output constraint on a literal copy control with no routing demand. Report these diagnostic outcomes separately from the primary results.
