# Pair 0.1

*An experimental language for sharing state between language models and tools.*

What does the next model need to know? If a goal says “closed” and the camera says “open,” both pieces of information matter. Pair gives each a place and lets a later message change just one of them.

## Read a conversation

```text
door state camera open sensor closed goal closed
camera closed
sensor ?
camera ? maybe closed
```

| After line | Current reports | Evidence | Compared with the goal |
| --- | --- | --- | --- |
| 1 | Camera open, sensor closed | Conflict | Unresolved |
| 2 | Camera closed, sensor closed | Agreement | Match |
| 3 | Camera closed | Single source | Match |
| 4 | No reports | Unknown | Unresolved |

The goal stays closed through all four lines. On line 4 the model also guesses closed. Matching the goal with its own guess gives it zero new evidence.

## Grammar

```
frame   = entity property pair+ (newline pair+)*
pair    = source value
```

Each field occupies one whitespace-delimited word. A word can cost several model tokens. Use a shared identifier such as `front_door` for a multiword name. Case matters. A blank line starts a fresh frame, even if the next entity and property are the same.

- The first two words name one entity and one property. The remaining words come in pairs. Further lines in that frame carry pairs alone.
- An ordinary source gives a report. A later value replaces only that source’s previous value. Read pairs from left to right in arrival order.
- The reserved source `goal` holds the desired value. It grants no permission to act. The reserved source `maybe` holds one tentative hypothesis. Both persist until updated or cleared. Neither participates in evaluating the reports.
- The value `?` withdraws the named entry. It is invalid as an entity, property or source. Silence leaves earlier entries untouched within a frame.
- No current reports means **unknown**. One means **single**. Two or more with identical values mean **agreement**. Two or more distinct values mean **conflict**, even with a majority. Agreement alone cannot establish truth or independence.
- With no goal, comparison is **absent**. With a goal and zero or multiple distinct reported values, comparison is **unresolved**. Otherwise compare the sole distinct value with the goal using exact string equality.

### Where the verb went

```text
game gpu monitor 3060 goal 5060
monitor 5060
```

The first line gives the current report and the desired GPU. The second supplies a new reading. The change is visible from the two states. Nothing in the exchange says who changed the GPU or how.

Compare a gift and a theft. They can produce identical changes in possession. When the distinction matters, give the event its own identity and properties, keeping the source attached.

```text
event7 item witness book

event7 recipient witness Bo

event7 kind witness gift owner theft
```

The last frame preserves disagreement about what happened. This draft has no built-in clock, causal reasoning, source authentication, reliability weights or general instruction language. The caller supplies ordered updates with a shared vocabulary. A reader cannot detect every missing frame boundary.

## Short instruction for a model

The token experiment uses this exact text. The reader implements the fuller grammar above.

> Each paragraph starts with entity property then source value pairs. Keep latest per source, preserving conflicts. ? clears. Exclude goal (target) and maybe (guess) from evidence.

## What costs tokens?

The following counts come from running the strings through two tokenizers. In the first two rows, replacing three verbs with punctuation saved zero tokens. Keeping the relation implicit in word order saved space. The word `goal` cost as much as `!` here, so Pair keeps the readable word.

| Text | o200k_base | Qwen3.5 |
| --- | ---: | ---: |
| `Door. Camera shows open. Sensor reports closed. Goal is closed.` | 14 | 14 |
| `Door. Camera: open. Sensor: closed. Goal: closed.` | 14 | 14 |
| `Door. Camera open. Sensor closed. Goal closed.` | 11 | 11 |
| `door state camera open sensor closed goal closed` | 8 | 8 |
| `door state camera open sensor closed ! closed` | 8 | 8 |

A standalone update `camera closed` takes two tokens on both. Appending it to the first Pair line costs three including the newline. Even simple verbs can win. `Close door.` takes three tokens and `door state goal closed` takes four. The imperative also carries a request to act, which a goal alone does not convey.

### Twelve hand-written cases

| Input for the whole batch | o200k_base | Qwen3.5 |
| --- | ---: | ---: |
| Full English | 165 | 183 |
| Terse English | 95 | 114 |
| Pair with rules already shared | 86 | 93 |
| Pair with the short instruction included once | 122 | 129 |

With the rules already shared, the reduction against terse English was **9.5%** and **18.4%** respectively. For a fresh context, terse English won on both. Repeating this exact batch with one instruction, Pair first beat terse English at five batches on o200k_base and two on Qwen3.5. Those thresholds depend on this particular text.

These are message lengths. No model ran the task. There are no measurements of understanding, generated tokens, hidden computation or elapsed time. The cases emphasize reports and goals, and the English paraphrases aim to preserve the task-relevant distinctions. They are not a representative sample of conversation.

| # | Full English | Terse English | Pair |
| ---: | --- | --- | --- |
| 1 | The camera shows the door open. The sensor reports it closed. The goal is a closed door. | Door: camera open, sensor closed. Goal: closed. | `door state camera open sensor closed goal closed` |
| 2 | The monitor shows the game running on the 3060. The target is the 5060. | Game GPU: monitor 3060, target 5060. | `game gpu monitor 3060 goal 5060` |
| 3 | The studio lists the video as private. The goal is to make it public. | Video: studio private, target public. | `video visibility studio private goal public` |
| 4 | The logs say the server is up. The probe says it is down. | Server: logs up, probe down. | `server status logs up probe down` |
| 5 | I suspect the cable is the cause of the outage. | Outage cause possibly cable. | `outage cause maybe cable` |
| 6 | The ledger lists Ada as the owner of the book. The desired owner is Bo. | Book owner: ledger Ada, target Bo. | `book owner ledger Ada goal Bo` |
| 7 | The map places the train in Izmir. The station places it in Ankara. | Train: map Izmir, station Ankara. | `train location map Izmir station Ankara` |
| 8 | I want the fan to stop. | Stop fan. | `fan state goal stopped` |
| 9 | I want the audio muted. | Mute audio. | `audio state goal muted` |
| 10 | The dashboard shows the build is ready. | Dashboard: build ready. | `build status dashboard ready` |
| 11 | The meter shows the battery at 87 percent. The target is 100 percent. | Battery %: meter 87, target 100. | `battery percent meter 87 goal 100` |
| 12 | The forecast predicts rain for tomorrow. My guess is sun. | Tomorrow: forecast rain, guess sun. | `tomorrow weather forecast rain maybe sun` |

### Reproduce the counts

Use Node.js with `js-tiktoken@1.0.21` and `@cyberlangke/tokkit-qwen@1.11.0`. The latter is a third-party implementation of the Qwen3.5 tokenizer. The code below reads the table from this document. Save it beside the document as `count.mjs` and run `node count.mjs` with both packages installed. The counts use plain strings without chat wrappers or special tokens.

```js
import {readFileSync} from 'node:fs'
import {getEncoding} from 'js-tiktoken'
import {getTokenizer} from '@cyberlangke/tokkit-qwen'

const doc = readFileSync('Pair-0.1.md', 'utf8')
const rows = doc.split('### Twelve hand-written cases')[1].split('\n').filter(line => /^\| \d+ \|/.test(line))
  .map(line => line.split('|').slice(2,5).map(x => x.trim().replaceAll('`','')))
if (rows.length !== 12) throw Error('Expected the twelve example rows')
const key = doc.split('\n').find(line => line.startsWith('> ')).slice(2)
const enc = [getEncoding('o200k_base'), await getTokenizer('qwen3.5')]
for (const n of [1,2,3,4,5]) {
  const blocks = [0,1,2].map(i => Array(n).fill(rows.map(r=>r[i])).flat().join('\n\n'))
  blocks.push(key+'\n\n'+blocks[2])
  console.log(n, blocks.map(b => enc.map(e => e.encode(b).length)))
}
```

## Try the reader

With Python 3.9 or later, run `python pair.py` for a demonstration, `python pair.py --test` for the checks or `python pair.py --rules` for the short instruction. Run `python pair.py sample.txt` on your own UTF-8 text. Each output line is a JSON snapshot. The program uses only the standard library.

## Next experiment

Give a model unseen examples in both formats with the same output requirement. Include cases where sources disagree, a goal matches a guess, a source retracts a claim, and a later report changes the answer. Compare each answer with the reference reader. Measure time per correct answer, including instruction overhead, and count how often the model mistakes a desired outcome for a reported one. Reject a faster version if it increases those mistakes.
