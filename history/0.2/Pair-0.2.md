# Pair 0.2 · One word, two readings

*An experimental encoding for a small part of Pair. The last letter chooses both a base and a meaning for the digits.*

> The crowd went **wild**.  
> The air turned **cold**.

Read as English, the first sentence describes a crowd and the second describes the air. In a second, deliberately selected reading, the ending words report a disagreement about a door, followed by agreement that it is closed. A reader that knows only English has no reason to infer that meaning.

## The rule

There are three positions in each snapshot, always in the same order. The first holds a camera reading, the second a sensor reading and the last a desired state. The suffix supplies a local alphabet for all three.

| Suffix | Subject | Base | 0 | 1 | 2 | 3 |
| --- | --- | ---: | --- | --- | --- | --- |
| d | Door state | 3 | Unknown | Open | Closed | — |
| l | Lamp level | 4 | Unknown | Off | Dim | Bright |

Zero in the goal position means there is no stated goal. A goal never contributes evidence. A new snapshot replaces all three positions for its subject. Pair 0.1 also supports partial updates and guesses. Those are outside this experiment.

Assign letters numbers from `a = 0` through `z = 25`, ignoring case. Divide each number by the suffix's base and keep the remainder. For the stem `wil`, the numbers are 22, 8 and 11.

| Word | Calculation | Camera | Sensor | Goal |
| --- | --- | --- | --- | --- |
| `wild` | (22, 8, 11) mod 3 = (1, 2, 2) | Open | Closed | Closed |
| `will` | (22, 8, 11) mod 4 = (2, 0, 3) | Dim | Unknown | Bright |
| `cold` | (2, 14, 11) mod 3 = (2, 2, 2) | Closed | Closed | Closed |

This extends the idea of a radix marker. A usual base suffix chooses how to read digits. Here it also specifies what each digit means. Letters are allowed to have values larger than the base because taking remainders creates interchangeable spellings.

### Why allow multiple spellings?

`bccd` and `wild` both yield (1, 2, 2). The first takes two tokens on each tested tokenizer. The second takes one. We can search for whichever spelling is cheapest while keeping the same underlying information.

For longer words, the first three letters fill the slots left to right. Additional letters add to the right, middle and left slots in that repeating order. Take the remainder of each total. For example, `shield` has stem `shiel`. The three sums are 18, 7 + 11 and 8 + 4. All are zero modulo 3. The order for extra letters is an experimental choice selected for coverage on the two tokenizers.

The encoder uses one preferred spelling per snapshot. The word decoder accepts any stem of at least three English letters followed by a supported suffix. The optional sentence reader recognizes only preferred spellings as the final word. It treats the rest of the sentence as ordinary prose. Select that mode explicitly. An accidental match in arbitrary text establishes no intent. This is a public code and provides no secrecy.

## Remove letters entirely

The door supports 3³ = 27 snapshots and the lamp supports 4³ = 64. A message about one of them therefore has 91 possible meanings. A fixed-width binary interface can carry any one in seven bits.

For camera, sensor and goal digits x, y and z in base b, compute `(x × b + y) × b + z`. Add 0 for the door and 27 for the lamp. Integers 0–26 identify door snapshots and 27–90 identify lamp snapshots. Reject 91–127. The experiment assigns `wild` the number 17 and `will` the number 62.

A private binary interface could pass those integers directly. For a text model, the word is a convenient representation. The integer above is independent of the model's tokenizer ID. For example, the standalone word `wild` encoded as token 123539 in o200k_base and 65584 in the tested Qwen3.5 tokenizer.

## Measurements

I selected spellings from the intersection of two token vocabularies, checking each candidate both alone and after a space. All 91 meanings had a suitable spelling. Counts below sum 91 separate plain text inputs, one per possible snapshot.

| Representation | Example | o200k_base | Qwen3.5 |
| --- | --- | ---: | ---: |
| Expanded Pair 0.1 | `door state camera open sensor closed goal closed` | 728 | 728 |
| Three digits and suffix | `122d` | 182 | 364 |
| Preferred word | `wild` | 91 | 91 |

All 8,281 ordered pairs retained exactly two tokens with the expected IDs when separated by a single space. This includes repetitions. The whole sentence “The crowd went wild.” costs five tokens on each tokenizer. For compact messages, send the word alone.

These are exhaustive results for two deliberately small sets of meanings. The vocabulary was optimized on the same tokenizers used for measurement. The counts exclude instructions, the shared mapping and chat formatting. No model was trained or timed. A decoder can recover the data, but a model that needs the expansion before reasoning may save no inference time.

## Try it offline

The companion program requires Python 3.9 or newer and uses only the standard library.

```sh
python pair02.py
python pair02.py encode door open closed closed
python pair02.py encode lamp dim '?' bright
python pair02.py decode wild will cold
python pair02.py sentence "The crowd went wild."
python pair02.py number 17
python pair02.py test
```

The `decode` command produces independent paragraphs compatible with Pair 0.1. The `table` command exports all 91 spellings, digit triples, numbers and expanded forms as JSON.

### Reproduce the token checks

Use Node.js with `js-tiktoken@1.0.21` and `@cyberlangke/tokkit-qwen@1.11.0`. The second package is a third-party tokenizer implementation. Run `python pair02.py table > table.json` using a UTF-8 shell, then save the following code as `verify.mjs` in the same directory and run `node verify.mjs`.

```js
import {getEncoding} from 'js-tiktoken'
import {getTokenizer} from '@cyberlangke/tokkit-qwen'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const table = JSON.parse(readFileSync('table.json','utf8'))
assert.equal(table.length,91)
for (const t of [getEncoding('o200k_base'), await getTokenizer('qwen3.5')]) {
  const ids = text => t.encode(text)
  const size = text => ids(text).length
  const words = table.map(x=>x.word)
  for (const a of words) {
    assert.equal(size(a),1,a)
    assert.equal(size(' '+a),1,' '+a)
    for (const b of words) {
      assert.deepEqual(ids(a+' '+b),[...ids(a),...ids(' '+b)])
    }
  }
  console.log('91 isolated words, 91 spaced words and 8281 pairs verified.')
  const count = values=>values.map(v=>size(v)).reduce((a,b)=>a+b,0)
  console.log('Separate inputs, totals by format', {
    expanded:count(table.map(x=>x.pair)),
    digits:count(table.map(x=>x.digits.join('')+x.suffix)),
    packed:count(words)
  })
  console.log('Combined stream', size(words.join(' ')))
}
```

## What would demonstrate faster operation?

Give a model new sequences and ask which subjects have conflicting reports and which goals match the available reports. Compare expanded snapshots, compact words and randomly reassigned one-token words. Include the cost of sharing the rules and score accuracy as well as elapsed time per correct answer. The random assignment helps test whether the suffix rule aids understanding or the model simply learns a list.
