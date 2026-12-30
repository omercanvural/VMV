# What can keep growing?

Three questions need separate answers. How many rules can one expression express? What can a stream remember? When do we know its answer is exact?

## A finite but complete local language

A local expression takes three digits from D = {0, 1, 2, 3} and returns one digit. There are 64 possible input triples. Even infinitely many different spellings could only give **4⁶⁴ = 2¹²⁸ different local functions**. VMV 2.6 can express every one of them.

To construct a spelling for an arbitrary target F, fix X and Y. The four outputs as Z varies are one of the 256 VMV 2.5 words. Write Z followed by that word. This gives 16 leaves. For each X choose among four leaves by testing Y against 0, 1 and 2 in order, defaulting to 3. Choose among those four results by the same construction on X. Each constant i is X followed by the unary word with all four outputs equal to i.

The result needs 16 leaves of three characters and 15 conditionals of five extra characters each, or 123 characters. This is an upper bound on spelling length. For unstructured functions a raw table in base 16 would take only 32 characters if both parties already agreed to that format. Short compositional rules can have much smaller spellings. [expansion.py](expansion.py) implements the construction as `spell`.

This count describes representational capacity. It does not count words discovered by training or meaningful concepts in the world.

## A growing family of stream operations

The rule `YYttZYC` returns Z when the input is 3 and Y otherwise. Use 0, 1 and 2 for data. For any positive k, consider the task of selecting item k from a sequence of length n ≥ k. Put the first item in the initial state. For i from 1 through n, read item i+1, using a zero at the end. Use mode b only at i = k, and mode a everywhere else. Finish with mode c and digit 3. The final output is item k because b saves the current value before updating it.

Every pair of indices k and j can be distinguished by a sequence with different values at those positions. This gives an unbounded family of distinct selection tasks on finite strings, using the same local rule and a single saved level. The sender supplies the position through the mode sequence. The reader does not infer an index from an unfamiliar word. The wire cost grows with n. See `retrieve` in [expansion.py](expansion.py).

A harder operation is reversal. Use b on all n data steps, then n returns with input 3. The return suffix emits the original sequence in reverse. At the boundary after the last save, X is always zero. There are 3ⁿ possible histories and the same future inputs must produce 3ⁿ different answers. An exact online reader that cannot review its past inputs or outputs must distinguish all of them. It needs at least n log₂(3) bits of internal memory at that boundary. Reversal demands growing memory even if the underlying local rule is perfect.

## Accuracy for arbitrary finite lengths

**Claim.** For every finite well-formed expression and balanced finite message in the [specified grammar](README.md), the abstract evaluator returns exactly the set of possible current digits at each step, provided all local primitive predictions are correct and each new input is chosen independently from its stated set. The claim assumes sufficient memory and a faithful implementation.

**Expression invariant.** Each stack entry during compilation is the table of the corresponding completed subexpression on all 64 triples (x, y, z). A variable projects the corresponding coordinate. A word maps each table entry by the specified unary function. A conditional evaluates its four operands on the *same* triple and uses the two comparison values to select an output. By induction this produces the exact table for the expression. Repeated occurrences of a variable share a value. There is no sampling of independent copies.

**Stream invariant.** At a level, let row R[z] contain exactly the current values reachable from entry digit z. The entry digit is the saved value for this level, or the initial digit at the root. Empty rows mark unreachable entry digits. Suspended relations connect these rows to enclosing levels. For any compatible outer history, the reachable values inside the level depend only on its entry digit, because outer memory is inaccessible until return and new inputs are independent. Initially the relation contains (z, z) for each allowed starting z.

- **Read.** Replace each x in each row by all F(x, y, x) for allowed y and take their union. This enumerates every allowed one-step continuation.
- **Save.** Suspend the parent relation P. Start a diagonal relation on its reachable current digits. Each such digit is both the saved value and the current value just before the new read. Perform the read above. The suspended rows keep the connection to the parent.
- **Return.** For each entry z compute T[z] as the union of F(x, y, z) over x in the current row R[z] and allowed y. Restore the parent with row w equal to the union of T[z] over z in P[w]. Every legal path appears in this union. Conversely, every output in this union has a witnessing parent path to z and a child path from that same z. These paths can be concatenated because deeper history cannot affect the child and the new inputs are independent.

Thus the invariant holds by induction. The union of the rows is the required possible set at each prefix. A reader that instead keeps separate possible sets for saved and current digits can combine incompatible witnesses. The smallest example in [the results](RESULTS.md) shows exactly that error.

## Costs and limits

For an expression with p operations and n frames, compilation takes O(64p) time and execution O(n) time for the fixed four-digit alphabet. The compiler holds up to h pending tables for postfix stack height h. Each materialized table has 64 bytes of values, and references may be shared. The abstract stream uses one 16-bit relation per open level plus constant working storage. The measured Python stack uses two payload bytes per level on the test machine. Arrays, object headers, buffered input and returned strings cost extra. `Program.stream` can consume and yield incrementally. An unfinished save becomes an error at end of input.

The claim is about sets of possible values at individual prefixes. It provides neither probabilities nor the joint distribution of multiple outputs. Dependencies between new inputs would require extra state. The argument does not cover unknown primitives, faulty tables, noisy transmission, or spontaneous grammar acquisition. The short and long tests check implementations. The length-independent argument comes from the invariants.
