# VMV 2.2 evaluation plan

## What counts as understanding?

An episode contains one novel spelling, assigned independently of its meaning, for a deterministic four-state operation. Ask about that word in VMV. Bind it temporarily to a word the reader already knows. Require a unique, correct match, then test whether the actual frozen network can execute it in four fresh six-position programs. All 24 outputs must match and all four local inputs must be tested. Count abstentions as failures. Also measure the stricter criterion of all starting vectors in all four new programs.

A frozen 2.1 and earlier reader does not implement dialogue. A fixed search routine may replay candidate spellings through that reader and send short behavioral questions. It cannot see the task tables, historical dialect rules, sender weights or target labels. It gets a public alphabet, the old prediction interface, one optional ordinary example and the teacher's answers. No interpreter from 2.1, supplied translation table, optimizer, model update or long-lived word cache. All six-position test predictions must come from the historical network. Separate the search cost from the token cost.

## Fixed comparisons

- Use all 176 full-vocabulary frozen readers imported or trained during VMV 2.1. Keep the eight newer free-branch checkpoints as speakers. Run one episode for each of 256 meanings per reader. Pair tasks within a lineage. Report each generation separately and give pooled counts without treating the trials as independent languages.
- Compare cold questions with one prior contextual example. Count the initial evidence separately. Compare active two-input questions, single-input questions, one-bit contrast questions, random sampling with replacement, and context alone. Never request a full four-entry definition in one reply. One question and its answer cost one round trip. Count both sides separately using isolated o200k_base strings, including the question marker. No headers or separators for contextual focus.
- Reserve the original program splits and generate disjoint support and transfer meanings. Pass ordinary six-digit results as context evidence. Balance the nine historical patterns and vary which operand receives a new spelling. Measure success at every question budget and report the number of unresolved trials.
- Use an independent stress test on genuine 2.0 to 2.1 spelling changes with and without additional grammar drift. Treat isolation of a changed word as an explicit focus cue. Include a control for context-dependent meanings outside the four-state unary family.
- Freeze the design before scoring. Save the release, traces, full measurements and verification code privately.

## Follow-up after initial comparisons

The two-input protocol left up to three unobserved inputs after an example. Test a shorter question, d6, requesting effects on the three inputs other than d. This fits in one request token and one reply token. If the context routine yields several survivors, probe the remaining inputs only when another round is allowed. Record errors and abstentions at the one-exchange budget on the original episodes and on new episodes with independent seeds. Never answer with four outcomes at once.

Add a separate one-command test. Run the possible words on a fresh command and ask only about uncertain input digits in that command. Require agreement on the entire result. Do not count immediate execution as identifying the word. Hold out three further commands from this task.

## Stronger semantic holdout

The 256-operation panel necessarily tests new names for existing meanings. A separate test uses 80 archived 21-operation readers from the 2.0 release. Withhold all 235 operations outside their familiar set. An exploratory calculation with the task inventory found that four familiar actions suffice in principle. The independent receiver will have no access to this inventory or any prebuilt composition data. Allow up to four calls in sequence, with the fixed search and routing routine documented separately. Compare single-word matches against compositions and score fresh tasks in the old syntax. Count local work and wire traffic separately.

## Post-study checks and optimization

After the composition run, repeat the small-reader tasks without an example. Count all compatible held-out actions in a separate scoring pass to check whether any questions were redundant. Replay each search with and without discarding irreversible collisions between inputs. Record the work and CPU times in alternating order and require identical sequences. Keep the original unpruned trial data. Independently replay the archived readers in a browser and compare the Python and JavaScript results.
