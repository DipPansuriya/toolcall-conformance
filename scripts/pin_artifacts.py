"""Record the exact model artifacts and server builds behind the v4 runs.

    python scripts/pin_artifacts.py data/v4

Writes data/v4/artifacts.json: for every configuration, the model files with their SHA-256 hashes
(chat templates are part of these files: GGUF metadata, tokenizer_config.json, or an Ollama
template layer), the Hugging Face revision where one exists, the Ollama manifest digest, and the
server version. Run it on the machine that produced the results; paths match the author's machine.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
HF = HOME / ".cache/huggingface/hub"
LMS_MODELS = HOME / ".lmstudio/models"
OLLAMA = HOME / ".ollama/models"
GGUF = HOME / "models/gguf"

GPU_IMAGES = {"vllm": ("vllm/vllm-openai", "v0.34.0"), "sglang": ("lmsysorg/sglang", "v0.5.23")}
GPU_REVISIONS = {"qwen3-4b": ("Qwen/Qwen3-4B", "1cfa9a7208912126459214e8b04321603b3df60c"),
                 "qwen3-8b": ("Qwen/Qwen3-8B", "9c925d64d72725edaf899c6cb9c377fd0709d9c5")}

_cache: dict[Path, str] = {}


def sha256(path: Path) -> str:
    path = path.resolve()
    if path not in _cache:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for block in iter(lambda: f.read(1 << 24), b""):
                h.update(block)
        _cache[path] = h.hexdigest()
    return _cache[path]


def describe(path: Path, root: Path) -> dict:
    real = path.resolve()
    stat = real.stat()
    return {"file": str(path.relative_to(root)), "bytes": stat.st_size, "sha256": sha256(real),
            "modified": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(timespec="seconds")}


def files_in(directory: Path) -> list[dict]:
    return [describe(p, directory) for p in sorted(directory.rglob("*"))
            if p.is_file() or (p.is_symlink() and p.resolve().is_file())]


def gguf(path: Path) -> dict:
    return {"kind": "gguf", "files": [describe(path, path.parent)]}


def hf_snapshot(repo: str, only: str | None = None) -> dict:
    base = HF / f"models--{repo.replace('/', '--')}"
    revision = (base / "refs/main").read_text().strip()
    snapshot = base / "snapshots" / revision
    files = files_in(snapshot)
    if only:
        files = [f for f in files if f["file"] == only]
    return {"kind": "huggingface", "repo": repo, "revision": revision, "files": files}


def lmstudio(rel: str) -> dict:
    path = LMS_MODELS / rel
    if path.is_file():
        return {"kind": "lmstudio", "path": rel, "files": [describe(path, path.parent)]}
    return {"kind": "lmstudio", "path": rel, "files": files_in(path)}


def ollama(tag: str) -> dict:
    name, version = tag.split(":")
    manifest = OLLAMA / "manifests/registry.ollama.ai/library" / name / version
    data = json.loads(manifest.read_text())
    return {"kind": "ollama", "tag": tag, "manifest_sha256": sha256(manifest),
            "layers": [{"mediaType": layer["mediaType"], "digest": layer["digest"], "bytes": layer["size"]}
                       for layer in data["layers"]]}


def docker_digest(repo: str, tag: str) -> str | None:
    url = f"https://hub.docker.com/v2/repositories/{repo}/tags/{tag}"
    try:
        with urllib.request.urlopen(url, timeout=20) as reply:
            return json.load(reply).get("digest")
    except OSError:
        return None


def version(cmd: list[str], contains: str = "") -> str:
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"
    lines = [line.strip() for line in (out.stdout + out.stderr).splitlines() if contains in line and line.strip()]
    return lines[0] if lines else "unknown"


LLAMA32 = "ollama-import/llama3.2-3b/llama3.2-3b-q4_k_m.gguf"
LOCAL = {
    "llamacpp-qwen3-4b": lambda: hf_snapshot("ggml-org/Qwen3-4B-GGUF", "Qwen3-4B-Q4_K_M.gguf"),
    "llamacpp-qwen3-4b-f16": lambda: gguf(GGUF / "Qwen3-4B-f16.gguf"),
    "llamacpp-llama3.2-3b": lambda: lmstudio(LLAMA32),
    "llamacpp-gemma4-e4b": lambda: gguf(GGUF / "gemma-4-E4B-it-Q4_0.gguf"),
    "llamacpp-gpt-oss-20b": lambda: gguf(GGUF / "gpt-oss-20b-MXFP4.gguf"),
    "lmstudio-qwen3-4b": lambda: lmstudio("lmstudio-community/Qwen3-4B-MLX-4bit"),
    "lmstudio-qwen3-4b-f16": lambda: lmstudio("local/qwen3-4b-f16/Qwen3-4B-f16.gguf"),
    "lmstudio-llama3.2-3b": lambda: lmstudio(LLAMA32),
    "lmstudio-gemma4-e4b": lambda: lmstudio("lmstudio-community/gemma-4-E4B-it-MLX-4bit"),
    "lmstudio-gpt-oss-20b": lambda: lmstudio("ggml-org/gpt-oss-20b-GGUF/gpt-oss-20b-MXFP4.gguf"),
    "mlx-0.32.2-qwen3-4b": lambda: hf_snapshot("mlx-community/Qwen3-4B-4bit"),
    "mlx-pr2116-qwen3-4b": lambda: hf_snapshot("mlx-community/Qwen3-4B-4bit"),
    "mlx-0.32.2-qwen3-4b-bf16": lambda: hf_snapshot("mlx-community/Qwen3-4B-bf16"),
    "mlx-0.32.2-gemma4-e4b": lambda: hf_snapshot("mlx-community/gemma-4-e4b-it-4bit"),
    "mlx-0.32.2-gpt-oss-20b": lambda: hf_snapshot("mlx-community/gpt-oss-20b-MXFP4-Q8"),
    "ollama-qwen3-4b": lambda: ollama("qwen3:4b"),
    "ollama-qwen3-4b-fp16": lambda: ollama("qwen3:4b-fp16"),
    "ollama-llama3.2-3b": lambda: ollama("llama3.2:3b"),
    "ollama-gemma4-e4b": lambda: ollama("gemma4:e4b"),
    "ollama-gpt-oss-20b": lambda: ollama("gpt-oss:20b"),
}


def main(out: Path) -> None:
    configs = {}
    for name, artifact in LOCAL.items():
        print(name, flush=True)
        configs[name] = {"model": artifact()}
    images = {engine: {"image": f"{repo}:{tag}", "digest": docker_digest(repo, tag)}
              for engine, (repo, tag) in GPU_IMAGES.items()}
    for engine in GPU_IMAGES:
        prefix = "vllm-0.34.0" if engine == "vllm" else "sglang-0.5.23"
        for size, (repo, revision) in GPU_REVISIONS.items():
            configs[f"{prefix}-{size}"] = {"model": {"kind": "huggingface", "repo": repo, "revision": revision},
                                           "image": images[engine]}
    servers = {
        "llama.cpp": version(["llama-server", "--version"], "version:"),
        "ollama": version(["ollama", "--version"]),
        "lmstudio": version(["defaults", "read", "/Applications/LM Studio.app/Contents/Info", "CFBundleShortVersionString"]),
        "lmstudio engines (selected)": [line.split()[0] for line in subprocess.run(
            [str(HOME / ".lmstudio/bin/lms"), "runtime", "ls"], capture_output=True, text=True).stdout.splitlines()
            if "\u2713" in line],
        "mlx-lm (release)": version([str(HOME / "oss/mlxrel-venv/bin/python"), "-c",
                                     "import mlx_lm; print(mlx_lm.__version__)"]),
        "mlx-lm (PR #2116)": version(["git", "-C", str(HOME / "oss/mlx-lm"), "rev-parse", "HEAD"]),
    }
    result = {"recorded": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "note": "Docker digests are what the tag resolves to on the recorded date.",
              "servers": servers, "configs": configs}
    (out / "artifacts.json").write_text(json.dumps(result, indent=1) + "\n")
    print("wrote", out / "artifacts.json")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
