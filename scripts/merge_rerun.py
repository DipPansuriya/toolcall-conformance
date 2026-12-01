"""Replace checks in a result file with a targeted re-run, and record why.

    python3 scripts/merge_rerun.py data/v4/results/NAME.json RERUN.json "reason"

Used only for runs lost to infrastructure (client timeouts, hosting-gateway errors); see data/README.md.
"""

import json
import sys
from pathlib import Path

target, rerun, reason = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()), sys.argv[3]
data = json.loads(target.read_text())
new = {r["id"]: r for r in rerun["results"]}
data["results"] = [new.get(r["id"], r) for r in data["results"]]
s = data["summary"]
s["passed"] = sum(r["passed"] == r["runs"] for r in data["results"])
s["server_problems"] = [r["id"] for r in data["results"] if any(p["kind"] == "server" for p in r["problems"])]
s["model_problems"] = [r["id"] for r in data["results"] if any(p["kind"] == "model" for p in r["problems"])]
s["inconclusive_passes"] = [
    r["id"] for r in data["results"]
    if r.get("control") and r["passed"] == r["runs"] and not r["control"]["positive"]
]
data.setdefault("reruns", []).append({"checks": sorted(new), "reason": reason,
                                      "options": {k: rerun.get(k) for k in ("runs", "controls")}})
target.write_text(json.dumps(data, indent=2) + "\n")
print(target.name, "passed", s["passed"], "server", s["server_problems"])
