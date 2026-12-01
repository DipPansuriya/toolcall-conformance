"""Serve Qwen3-8B or Qwen3-4B with vLLM or SGLang on Modal for llm-toolcall-check runs.

  ENGINE=vllm   SIZE=8b modal serve serve.py
  ENGINE=sglang SIZE=4b modal serve serve.py
"""

import os
import subprocess

import modal

ENGINE = os.environ.get("ENGINE", "vllm")
SIZE = os.environ.get("SIZE", "8b")
MODEL, REVISION = {
    "8b": ("Qwen/Qwen3-8B", "9c925d64d72725edaf899c6cb9c377fd0709d9c5"),
    "4b": ("Qwen/Qwen3-4B", "1cfa9a7208912126459214e8b04321603b3df60c"),
}[SIZE]
PORT = 8000

IMAGES = {
    "vllm": "vllm/vllm-openai:v0.34.0",
    "sglang": "lmsysorg/sglang:v0.5.23",
}
COMMANDS = {
    "vllm": [
        "vllm", "serve", MODEL, "--revision", REVISION,
        "--served-model-name", f"qwen3-{SIZE}",
        "--host", "0.0.0.0", "--port", str(PORT),
        "--max-model-len", "16384",
        "--enable-auto-tool-choice", "--tool-call-parser", "hermes",
        "--reasoning-parser", "qwen3",
    ],
    "sglang": [
        "python3", "-m", "sglang.launch_server",
        "--model-path", MODEL, "--revision", REVISION,
        "--served-model-name", f"qwen3-{SIZE}",
        "--host", "0.0.0.0", "--port", str(PORT),
        "--context-length", "16384",
        "--tool-call-parser", "qwen", "--reasoning-parser", "qwen3",
    ],
}

image = (
    modal.Image.from_registry(IMAGES[ENGINE])
    .entrypoint([])
    .run_commands(
        "ln -sf $(command -v python3) /usr/local/bin/python",
        "python --version",
    )
    .env({"HF_HOME": "/hf", "ENGINE": ENGINE, "SIZE": SIZE})
)
hf_cache = modal.Volume.from_name("hf-cache", create_if_missing=True)
app = modal.App(f"ltc-{ENGINE}-{SIZE}")


@app.function(
    image=image,
    gpu="L40S",
    volumes={"/hf": hf_cache},
    timeout=60 * 60,
    scaledown_window=10 * 60,
    max_containers=1,
)
@modal.concurrent(max_inputs=32)
@modal.web_server(port=PORT, startup_timeout=20 * 60)
def serve():
    subprocess.Popen(COMMANDS[ENGINE])
