# Data, version 4 (used in the paper)

Checker: `llm-toolcall-check` 0.3.0, 23 checks, 10 runs per check (`-n 10`), control probes on
(`--controls`), temperature 0.

- `results/<config>.json`: one file per server, model and precision. Each check has its status, the
  number of passing runs, every problem labeled `server` or `model` with its run count, and for
  constraint checks the control outcome (`control.positive` of `control.runs`).
- `evidence/<config>/<check>.json` and `<check>.control.json`: every request and response for each
  check and control probe. Local file paths that servers echo back are shortened to `~/`.
- `analysis.json`: every number in the paper, written by `scripts/analyze.py`.
- `artifacts.json`: the exact model artifacts and server builds, written by `scripts/pin_artifacts.py`:
  SHA-256 of every model and tokenizer file (these carry the chat templates), Hugging Face revisions,
  Ollama manifest and layer digests, LM Studio app and engine versions, the mlx-lm PR commit, and the
  digests the vLLM/SGLang Docker tags resolved to when recorded. No model file was modified after
  the runs started.
- `run.log`, `gpu.log`: progress logs of the local and GPU runs (GPU endpoint URLs redacted).

Main set: the default-precision local configurations plus vLLM and SGLang with Qwen3-4B and
Qwen3-8B. Matched set: Qwen3-4B at 16 bits on all six servers (`*-f16`, `*-fp16`, `*-bf16`, and the
BF16 vLLM/SGLang runs). `mlx-pr2116-qwen3-4b` is mlx-lm with pull request #2116 applied and is
not part of either set.

## Re-runs

Two checks lost runs to infrastructure and were re-run with the same options. The re-run results
replace the original ones and are recorded in the `reruns` field of the result file.

| Configuration | Check | Original problem | Re-run |
|---|---|---|---|
| `vllm-0.34.0-qwen3-4b` | `nested-arguments` | 1 of 10 runs got HTTP 502 from the GPU host's gateway | 10/10 pass |
| `llamacpp-qwen3-4b-f16` | `allowed-tools` | all 10 runs hit the client's 120 s timeout (F16 at ~28 tok/s with long reasoning) | `--timeout 900`: 0/10, reply cut off at the 4096-token limit (model problem) |

No other result contains a timeout or gateway error.

## Reproduce

```sh
python scripts/analyze.py data/v4          # needs matplotlib
python scripts/run_local.py --out data/v4  # local servers; see the paths at the top of the script
ENGINE=vllm SIZE=4b modal serve scripts/modal_serve.py  # vLLM/SGLang on a Modal L40S
python scripts/merge_rerun.py <result.json> <rerun.json> "<reason>"
```
