"""Analyse the v4 runs (10 runs per check, with controls) and write every number used in the paper.

    .venv/bin/python scripts/analyze.py data/v4

Writes data/v4/analysis.json and paper/fig-categories.pdf, and prints the tables.
"""

from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

SERVERS = {  # result-name prefix -> display name
    "vllm-0.34.0": "vLLM", "sglang-0.5.23": "SGLang", "llamacpp": "llama.cpp", "ollama": "Ollama",
    "lmstudio": "LM Studio", "mlx-0.32.2": "mlx-lm", "mlx-pr2116": "mlx-lm (PR 2116)", "openai": "OpenAI",
}
ORDER = ["vLLM", "SGLang", "llama.cpp", "LM Studio", "mlx-lm", "Ollama"]
SIXTEEN_BIT = ("-fp16", "-f16", "-bf16")
# When OpenAI introduced what each check exercises.
SINCE = {
    "single": 2023, "streaming": 2023, "parallel": 2023, "parallel-streaming": 2023, "tool-result": 2023,
    "no-tool": 2023, "nested-arguments": 2023, "unicode": 2023, "choice-auto": 2023, "no-tools-given": 2023,
    "tool-name": 2023, "result-parts": 2023, "choice-named": 2023, "choice-none": 2023, "no-parameters": 2023,
    "choice-required": 2024, "parallel-off": 2024, "structured-output": 2024, "strict": 2024,
    "allowed-tools": 2025, "allowed-required": 2025, "custom-tool": 2025, "legacy-functions": "deprecated",
}
CONSTRAINT = ["choice-required", "choice-named", "choice-none", "parallel-off", "allowed-tools", "allowed-required",
              "structured-output", "strict", "custom-tool"]
CATS = "BSCR"  # most to least severe
CAT_NAMES = {"B": "Broken output", "S": "Silently ignored", "C": "Crash", "R": "Clear rejection"}


def category(text: str) -> str:
    m = re.match(r"request failed with HTTP (\d+)", text)
    if m:
        code = int(m.group(1))
        return "R" if code == 501 or (400 <= code < 500 and "attribute" not in text) else "C"
    if re.search(r"markup|plain text|did not parse|lost the tool call|came back as type", text):
        return "B"
    return "S"


def parse(path: Path) -> dict:
    data = json.loads(path.read_text())
    name = path.stem
    prefix = next(p for p in sorted(SERVERS, key=len, reverse=True) if name.startswith(p + "-"))
    model = name[len(prefix) + 1:]
    precision = "16-bit" if model.endswith(SIXTEEN_BIT) else "default"
    for suffix in SIXTEEN_BIT:
        model = model.removesuffix(suffix)
    if SERVERS[prefix] in ("vLLM", "SGLang"):
        precision = "16-bit"
    checks = {}
    for r in data["results"]:
        server = [p for p in r["problems"] if p["kind"] == "server"]
        checks[r["id"]] = {
            "runs": r["runs"],
            "passed": r["passed"],
            # Runs with a server problem: exact when there is one problem text, else a lower bound.
            "server_runs": max((p["count"] for p in server), default=0),
            "category": min((category(p["text"]) for p in server), key=CATS.index, default=None),
            "problems": [p["text"] for p in server],
            "model_problems": sum(p["count"] for p in r["problems"] if p["kind"] == "model"),
            "control": r.get("control"),
        }
    return {"name": name, "server": SERVERS[prefix], "model": model, "precision": precision, "checks": checks}


def main(root: Path) -> None:
    runs = [parse(p) for p in sorted((root / "results").glob("*.json"))]
    openai = [r for r in runs if r["server"] == "OpenAI"]
    patched = [r for r in runs if r["server"] == "mlx-lm (PR 2116)"]
    open_runs = [r for r in runs if r["server"] in ORDER]
    # Main study: each server's default weights (vLLM and SGLang serve BF16 by default).
    main_set = [r for r in open_runs if r["precision"] == "default" or r["server"] in ("vLLM", "SGLang")]
    out: dict = {"configs": [r["name"] for r in main_set]}

    def failures(rs):
        return [(r, c, v) for r in rs for c, v in r["checks"].items() if v["category"]]

    harmony = [r for r in main_set if r["server"] == "mlx-lm" and r["model"] == "gpt-oss-20b"]
    rest = [r for r in main_set if r not in harmony]
    for label, rs in (("all", main_set), ("excluding_mlx_gpt_oss", rest)):
        f = failures(rs)
        cats = collections.Counter(v["category"] for _, _, v in f)
        established = [x for x in f if SINCE[x[1]] in (2023, 2024)]
        out[label] = {
            "configs": len(rs), "combinations": 23 * len(rs), "failed": len(f),
            "categories": {k: cats[k] for k in CATS},
            "established_2023_2024": len(established),
            "established_silent_or_broken": sum(v["category"] in "SB" for _, _, v in established),
            "deprecated_functions": sum(c == "legacy-functions" for _, c, _ in f),
            "deterministic_10_of_10": sum(v["server_runs"] == v["runs"] for _, _, v in f),
            "intermittent": sum(v["server_runs"] < v["runs"] for _, _, v in f),
        }
        print(label, json.dumps(out[label]))
    out["intermittent_detail"] = [
        f"{r['name']} {c} {v['server_runs']}/{v['runs']}" for r, c, v in failures(rest) if v["server_runs"] < v["runs"]
    ]

    # Per configuration.
    out["per_config"] = {
        r["name"]: {"server": r["server"], "model": r["model"], "precision": r["precision"],
                    "server_failures": sum(1 for v in r["checks"].values() if v["category"]),
                    "failing": sorted(c for c, v in r["checks"].items() if v["category"])}
        for r in runs
    }
    print("\nper config")
    for n, v in out["per_config"].items():
        print(f"  {n:32} {v['server_failures']:2}  {','.join(v['failing'])}")

    # Server failures per server and model, main set (Table: configs).
    out["table_configs"] = collections.defaultdict(dict)
    for r in main_set:
        out["table_configs"][r["server"]][r["model"]] = sum(1 for v in r["checks"].values() if v["category"])
    print("\ntable configs")
    for s in ORDER:
        print(f"  {s:10} {dict(out['table_configs'][s])}")

    # Worst category per server and check over the main set (excluding the harmony configuration).
    matrix = collections.defaultdict(dict)
    for r, c, v in failures(rest):
        prev = matrix[c].get(r["server"])
        if prev is None or CATS.index(v["category"]) < CATS.index(prev):
            matrix[c][r["server"]] = v["category"]
    out["matrix"] = matrix
    print("\nmatrix")
    for c in sorted(matrix, key=lambda k: (str(SINCE[k]), k)):
        print(f"  {c:18} {str(SINCE[c]):10} " + " ".join(matrix[c].get(s, ".").ljust(9) for s in ORDER))

    # Controls: is each pass of a constraint check conclusive?
    ctrl = collections.Counter()
    ctrl_detail = collections.defaultdict(list)
    for r in rest + openai:
        for c in CONSTRAINT:
            v = r["checks"].get(c)
            if not v or v["category"] or v["passed"] < v["runs"] or not v["control"]:
                continue
            key = "conclusive" if v["control"]["positive"] else "inconclusive"
            ctrl[(r["server"] if r in openai else "open", key)] += 1
            ctrl_detail[c].append((r["name"], v["control"]["positive"], v["control"]["runs"], key))
    out["controls"] = {f"{a}:{b}": n for (a, b), n in ctrl.items()}
    out["controls_detail"] = ctrl_detail
    out["controls_by_check"] = {
        c: {k: sum(1 for n, _, _, key in items if key == k and not n.startswith("openai"))
            for k in ("conclusive", "inconclusive")}
        for c, items in ctrl_detail.items()
    }
    print("controls by check (open)", out["controls_by_check"])
    # Failures where the control was positive show the failure is not a model artefact either.
    print("\ncontrols", out["controls"])
    for c, items in ctrl_detail.items():
        print(f"  {c:18} " + "; ".join(f"{n} {p}/{k}" for n, p, k, _ in items))

    # Matched comparison: Qwen3-4B, 16-bit weights, all six servers.
    matched = {r["server"]: r for r in open_runs if r["model"] == "qwen3-4b" and r["precision"] == "16-bit"}
    default4 = {r["server"]: r for r in open_runs if r["model"] == "qwen3-4b" and r["precision"] == "default"}
    out["matched"] = {s: sorted(c for c, v in r["checks"].items() if v["category"]) for s, r in matched.items()}
    out["matched_matrix"] = collections.defaultdict(dict)
    for s, r in matched.items():
        for c, v in r["checks"].items():
            if v["category"]:
                out["matched_matrix"][c][s] = v["category"]
    print("\nmatched matrix")
    for c in sorted(out["matched_matrix"], key=lambda k: (str(SINCE[k]), k)):
        print(f"  {c:18} " + " ".join(out["matched_matrix"][c].get(s, ".").ljust(9) for s in ORDER))
    out["quantization_delta"] = {
        s: {"4bit_only": sorted(set(c for c, v in default4[s]["checks"].items() if v["category"]) -
                                set(out["matched"][s])),
            "16bit_only": sorted(set(out["matched"][s]) -
                                 set(c for c, v in default4[s]["checks"].items() if v["category"]))}
        for s in matched if s in default4
    }
    print("\nmatched qwen3-4b 16-bit")
    for s in ORDER:
        if s in out["matched"]:
            print(f"  {s:10} {len(out['matched'][s]):2} {','.join(out['matched'][s])}")
    print("quantization delta", out["quantization_delta"])

    out["openai"] = {r["name"]: {"server_failures": sum(1 for v in r["checks"].values() if v["category"]),
                                 "passed_all_runs": sum(v["passed"] == v["runs"] for v in r["checks"].values()),
                                 "failing": {c: v["problems"] + (["model"] if v["model_problems"] else [])
                                             for c, v in r["checks"].items() if v["passed"] < v["runs"]}}
                     for r in openai}
    out["patched"] = {r["name"]: sorted(c for c, v in r["checks"].items() if v["category"]) for r in patched}
    print("\nopenai", json.dumps(out["openai"], indent=1))
    print("patched", out["patched"])
    (root / "analysis.json").write_text(json.dumps(out, indent=1, default=str))
    figure(rest, Path(__file__).resolve().parent.parent / "paper" / "fig-categories.pdf")


def figure(rs, path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = {"B": "#b2182b", "S": "#ef8a62", "C": "#999999", "R": "#67a9cf"}
    servers = [s for s in ORDER if any(r["server"] == s for r in rs)]
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    left = [0.0] * len(servers)
    for cat in CATS:
        share = []
        for s in servers:
            mine = [r for r in rs if r["server"] == s]
            n = sum(1 for r in mine for v in r["checks"].values() if v["category"] == cat)
            share.append(100 * n / (23 * len(mine)))
        ax.barh(servers, share, left=left, color=colors[cat], label=CAT_NAMES[cat], edgecolor="white", linewidth=0.5)
        left = [a + b for a, b in zip(left, share)]
    counts = {s: sum(r["server"] == s for r in rs) for s in servers}
    ax.set_yticks(range(len(servers)), [f"{s} ({counts[s]})" for s in servers])
    ax.invert_yaxis()
    ax.set_xlabel("Server-attributed failures, % of configuration-check combinations")
    ax.legend(ncol=4, fontsize=7, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path)
    print("wrote", path)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
