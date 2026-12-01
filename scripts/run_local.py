"""Run llm-toolcall-check against every local server and model in the study.

Each configuration starts its server, runs all checks with controls, saves the JSON result and every
request/response pair, and stops the server. Finished configurations are skipped, so the script can be
re-run after an interruption.

    python scripts/run_local.py --out data/v4 [--runs 10] [--only NAME,...]

Paths below match the author's machine (Apple M4 Pro, 48 GB). Adjust them to reproduce elsewhere.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HOME = Path.home()
CHECKER = [str(HOME / "oss/llm-toolcall-check/.venv/bin/python"), "-m", "llm_toolcall_check"]
GGUF = HOME / "models/gguf"
LLAMA32_GGUF = HOME / ".lmstudio/models/ollama-import/llama3.2-3b/llama3.2-3b-q4_k_m.gguf"
MLX_RELEASE = HOME / "oss/mlxrel-venv/bin/mlx_lm.server"  # mlx-lm 0.32.2 from PyPI
MLX_PR = HOME / "oss/mlx-lm/.venv/bin/mlx_lm.server"  # ml-explore/mlx-lm#2116
LMS = HOME / ".lmstudio/bin/lms"


def llamacpp(*model_args):
    return {"server": "llamacpp", "url": "http://localhost:8080/v1", "model": "local",
            "cmd": ["llama-server", *model_args, "--jinja", "--port", "8080", "-c", "16384"]}


def mlx(binary, model):
    return {"server": "mlx", "url": "http://localhost:8092/v1", "model": model,
            "cmd": [str(binary), "--model", model, "--port", "8092"]}


def ollama(model):
    return {"server": "ollama", "url": "http://localhost:11434/v1", "model": model}


def lmstudio(key):
    return {"server": "lmstudio", "url": "http://localhost:1234/v1", "model": key}


CONFIGS = {
    # Qwen3-4B, the model shared by all servers, at the quantization each server uses by default.
    "ollama-qwen3-4b": ollama("qwen3:4b"),
    "llamacpp-qwen3-4b": llamacpp("-hf", "ggml-org/Qwen3-4B-GGUF:Q4_K_M"),
    "lmstudio-qwen3-4b": lmstudio("qwen/qwen3-4b"),
    "mlx-0.32.2-qwen3-4b": mlx(MLX_RELEASE, "mlx-community/Qwen3-4B-4bit"),
    "mlx-pr2116-qwen3-4b": mlx(MLX_PR, "mlx-community/Qwen3-4B-4bit"),
    # Qwen3-4B in 16-bit weights, to match the BF16 weights served by vLLM and SGLang.
    "ollama-qwen3-4b-fp16": ollama("qwen3:4b-fp16"),
    "llamacpp-qwen3-4b-f16": llamacpp("-m", str(GGUF / "Qwen3-4B-f16.gguf")),
    "lmstudio-qwen3-4b-f16": lmstudio("qwen3-4b"),
    "mlx-0.32.2-qwen3-4b-bf16": mlx(MLX_RELEASE, "mlx-community/Qwen3-4B-bf16"),
    # Other model families.
    "ollama-llama3.2-3b": ollama("llama3.2:3b"),
    "llamacpp-llama3.2-3b": llamacpp("-m", str(LLAMA32_GGUF)),
    "lmstudio-llama3.2-3b": lmstudio("llama3.2-3b"),
    "ollama-gemma4-e4b": ollama("gemma4:e4b"),
    "llamacpp-gemma4-e4b": llamacpp("-m", str(GGUF / "gemma-4-E4B-it-Q4_0.gguf")),
    "lmstudio-gemma4-e4b": lmstudio("google/gemma-4-e4b"),
    "mlx-0.32.2-gemma4-e4b": mlx(MLX_RELEASE, "mlx-community/gemma-4-e4b-it-4bit"),
    "ollama-gpt-oss-20b": ollama("gpt-oss:20b"),
    "llamacpp-gpt-oss-20b": llamacpp("-m", str(GGUF / "gpt-oss-20b-MXFP4.gguf")),
    "lmstudio-gpt-oss-20b": lmstudio("gpt-oss-20b"),
    "mlx-0.32.2-gpt-oss-20b": mlx(MLX_RELEASE, "mlx-community/gpt-oss-20b-MXFP4-Q8"),
}


def log(message: str) -> None:
    print(f"{time.strftime('%H:%M:%S')} {message}", flush=True)


def wait_ready(url: str, timeout: float = 900) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url + "/models", timeout=5) as reply:
                if reply.status == 200:
                    return
        except OSError:
            pass
        time.sleep(3)
    raise TimeoutError(f"{url} not ready after {timeout}s")


def run_one(name: str, config: dict, out: Path, runs: int) -> None:
    result = out / "results" / f"{name}.json"
    if result.exists():
        log(f"skip {name}: done")
        return
    process = None
    if config["server"] == "lmstudio":
        subprocess.run([str(LMS), "unload", "--all"], check=False, capture_output=True)
        subprocess.run([str(LMS), "load", config["model"], "--context-length", "16384", "-y"], check=True)
    elif "cmd" in config:
        server_log = open(out / "logs" / f"{name}.server.log", "w")
        process = subprocess.Popen(config["cmd"], stdout=server_log, stderr=subprocess.STDOUT)
    try:
        wait_ready(config["url"])
        log(f"run {name}")
        start = time.monotonic()
        command = [*CHECKER, "--base-url", config["url"], "-m", config["model"], "-n", str(runs), "--controls",
                   "--json", "--save-exchanges", str(out / "evidence" / name)]
        reply = subprocess.run(command, capture_output=True, text=True)
        if reply.returncode not in (0, 1):
            raise RuntimeError(f"checker exited {reply.returncode}: {reply.stderr[-2000:]}")
        data = json.loads(reply.stdout)
        data["config"] = {"name": name, **{k: v for k, v in config.items() if k != "cmd"},
                          "command": [str(c).replace(str(HOME), "~") for c in config.get("cmd", [])]}
        tmp = result.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=2))
        tmp.rename(result)
        s = data["summary"]
        log(f"done {name} in {(time.monotonic() - start) / 60:.0f} min: passed {s['passed']}/{s['checks']}, "
            f"server {len(s['server_problems'])}, inconclusive {len(s['inconclusive_passes'])}")
    finally:
        if process:
            process.terminate()
            process.wait(timeout=60)
        if config["server"] == "ollama":
            subprocess.run(["ollama", "stop", config["model"]], check=False, capture_output=True)
        if config["server"] == "lmstudio":
            subprocess.run([str(LMS), "unload", "--all"], check=False, capture_output=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--runs", type=int, default=10)
    parser.add_argument("--only")
    args = parser.parse_args()
    for sub in ("results", "evidence", "logs"):
        (args.out / sub).mkdir(parents=True, exist_ok=True)
    names = args.only.split(",") if args.only else list(CONFIGS)
    failed = []
    for name in names:
        try:
            run_one(name, CONFIGS[name], args.out, args.runs)
        except Exception as error:  # keep going; a re-run retries this configuration
            log(f"FAILED {name}: {error}")
            failed.append(name)
    log(f"all done; failed: {failed or 'none'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
