# VMV · Pair 2.3

This private experiment asks whether a frozen reader can resolve unfamiliar grammar through interventions on a speaker and whether a small Qwen model can manage the exchange itself.

Open [Pair-2.3.html](Pair-2.3.html) offline. The first tab runs historical networks in the browser, with a button to simulate an unexpected grammar change. The second replays actual Qwen predictions and a separate online question test. The model files used for Qwen are external. No service, account or network is required for the lab.

Read [results](RESULTS.md), [protocol](PROTOCOL.md) and [evaluation plan](PLAN.md). The earlier releases remain unchanged. Keep the code and results private until release is authorized.

## One example and the independent verifier

Use Python 3.12 in this directory with assertions enabled. The saved results and historical networks are included.

```sh
python -m pip install -r requirements.txt
python demo.py
python demo.py --reader v17 --line 1805 --command 755 --shift --packed
python verify.py runs
python supplement.py runs
```

The default example is the third command in lineage 1800. Its unmodified reader produces `000123`, a word-only repair gives `000003`, and the extra grammar question `7` with reply `F` gives `300000`. The verifier checks every native command with unoptimized inference at every local input, independently tests alternate substitutions on the 2.1 speaker, enumerates the possible routing rules and checks the saved Qwen prompts and responses.

## Reproduce the historical runs

Use a separate directory to preserve the recorded trials. The primary evaluation imports the exact holdout generator used in 2.2 and uses the same random starting vectors. The release includes 88 frozen networks and 16 policies. Only the evaluator has access to the original policies. From a full repository checkout, `python sources.py` compares imported files to their 2.2 source.

```sh
python study.py repeat --workers 3
python switch.py repeat
python verify.py repeat --models
```

With no model names after `--models`, verification skips Qwen. With no `--models` flag it expects both Qwen runs. For token accounting use Node 24 and the locked js-tiktoken dependency.

```sh
npm ci
python report.py repeat
```

## Reproduce local Qwen inference

Use llama.cpp b11541 on CPU. The version printed by the server includes commit `f2918cabb`. The tested [Linux archive](https://github.com/ggml-org/llama.cpp/releases/download/b11541/llama-b11541-bin-ubuntu-x64.tar.gz) has SHA-256 `36ca310be4405acb7ba59b32dbdce32bb9cd7b1ef95358997b7eaed2c6f0188b`. Place the GGUF files outside the project. No Qwen weights or executable are redistributed.

| Model | SHA-256 |
|---|---|
| [Qwen3 0.6B Q4_K_M](https://huggingface.co/unsloth/Qwen3-0.6B-GGUF/resolve/main/Qwen3-0.6B-Q4_K_M.gguf) | `ac2d97712095a558e31573f62f466a3f9d93990898b0ec79d7c974c1780d524a` |
| [Qwen3 0.6B Q8_0](https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/resolve/main/Qwen3-0.6B-Q8_0.gguf) | `9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031` |

The original Pair 1.2 local server harness runs on loopback. Use the actual local paths for the following environment variables.

```sh
ENGINE=/path/to/llama-server
Q4=/path/to/Qwen3-0.6B-Q4_K_M.gguf
Q8=/path/to/Qwen3-0.6B-Q8_0.gguf
python qwen.py --engine "$ENGINE" --model "$Q4" --root repeat
python qwen.py --engine "$ENGINE" --model "$Q8" --root repeat
python prompting.py --engine "$ENGINE" --model "$Q4" --root repeat
python interactive.py --engine "$ENGINE" --model "$Q4" --root repeat
python control.py --engine "$ENGINE" --model "$Q4" --root repeat
python verify.py repeat
python supplement.py repeat
python report.py repeat
python build.py repeat
```

The Q4 primary run uses six CPU threads. The higher-precision control and Q4 follow-ups use two threads. Q8 reuses only exact duplicate prompt strings within a condition. Reused rows are flagged and have zero new inference time. Logical token totals charge every call. The two GGUF files come from different conversions, so differences cannot be attributed solely to numerical precision. Timing may vary with hardware and contention. The running mode uses greedy sampling, seed 42, no reasoning mode, a one-digit choice constraint or exactly six output digits. The raw prompt variants bypass the chat template.

To check the offline lab with Playwright, install the optional browser dependencies and run the following commands. For an existing Chromium binary pass `--browser /path/to/chromium` to test_ui.py.

```sh
python -m pip install playwright
python -m playwright install chromium
python test_ui.py
```

## Data map

- `exchange.py` and `packed.py` contain the programmed protocol. `talk.py` retains the 2.2 word matcher. The inference path calls no training routines.
- `baseline.csv` holds the original 2.2 historical comparison. `manifest.json` contains source hashes. `runs/readers.csv` holds one row per reader. `runs/summary.json` pools the primary and full results. `runs/supplement.json` covers extra controls.
- In each `runs/1800` through `runs/1807` directory the compressed JSON arrays hold command text, word and grammar exchanges, the local command, and the first of sixteen example starts and predictions. `all_inputs` checks all starts. `new` and the last field of each word record track first encounters. `charged` counts the exchanges billed in a persistent session. The shift file stores the alternative dialogue for the V2 reader.
- `runs/packed.csv` holds the optional packed replies. `runs/switch.csv` contains ordered cross-speaker controls. `runs/token_costs.json` and the per-model `tokens.json` files give measured payload lengths and actual Qwen token IDs.
- `runs/q4` and `runs/q8` include model identities, all paired stimuli, prompts, output and summary files. Decompress any `.json.gz` file with Python gzip or an archive utility. The Q4 directory also includes the short and raw prompt trials, the online agent transcripts and two output controls. In question records, step zero is the initial decision. A zero response is a stop, separate from a speaker reply.
