"""Run exact-output checks. This is a correctness test, not the analyzer."""
import json
from pathlib import Path
import subprocess
import sys

directory = Path(__file__).resolve().parent
for name in ("smoke.json", "benchmark.json") if "--full" in sys.argv else ("smoke.json",):
    outputs = []
    cfg = json.loads((directory / name).read_text(encoding="utf-8"))
    size = cfg["rows"] * cfg["passes"]
    if cfg["rows"] % 200:
        raise ValueError("This independent oracle requires rows divisible by 200.")
    expected = dict(events=size, errors=size // 20, slow=size // 4,
                    latency_sum_ms=size * 199 // 2)
    for script in ("baseline.py", "candidate.py"):
        raw = subprocess.check_output([sys.executable, str(directory / script),
                                       str(directory / name)], timeout=300)
        if json.loads(raw) != expected:
            raise SystemExit(f"Unexpected totals for {script} on {name}")
        outputs.append(raw.strip())
    if outputs[0] != outputs[1]:
        raise SystemExit("Output mismatch")
    print("PASS", name, outputs[0].decode("ascii"))
