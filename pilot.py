"""Optional feasibility experiment for the two bundled scripts, without a GUI."""
import csv
import json
import platform
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

import psutil

HERE = Path(__file__).resolve().parent
SCRIPTS = {"A": "baseline.py", "B": "candidate.py"}
ORDER = ("AB", "AB", "BA", "AB", "BA")  # first pair excluded
RUN_COLS = ("pair", "version", "wall_s", "sample_count", "mean_process_cpu_pct",
            "max_sampled_rss_mib", "longest_interval_s", "matched_expected")
SAMPLE_COLS = ("pair", "version", "sample", "dt_s", "process_cpu_pct",
               "host_cpu_pct", "rss_mib")


def sample(pid, stop, rows, errors):
    try:
        proc = psutil.Process(pid)
        psutil.cpu_percent(None)
        proc.cpu_percent(None)
        last = time.perf_counter()
        while not stop.wait(0.5):
            now = time.perf_counter()
            cpu = proc.cpu_percent(None)
            host = psutil.cpu_percent(None)
            rss = proc.memory_info().rss / 2**20
            rows.append((now - last, cpu, host, rss))
            last = now
    except psutil.NoSuchProcess:
        return
    except Exception as exc:
        errors.append(str(exc))


def execute(version, config, expected):
    rows, errors = [], []
    stop = threading.Event()
    args = [sys.executable, "-B", str(HERE / SCRIPTS[version]), str(config)]
    start = time.perf_counter_ns()
    proc = subprocess.Popen(args, stdout=subprocess.PIPE, shell=False)
    thread = threading.Thread(target=sample, args=(proc.pid, stop, rows, errors))
    thread.start()
    try:
        raw, _ = proc.communicate(timeout=300)
        wall = (time.perf_counter_ns() - start) / 1e9
    finally:
        stop.set()
        if proc.poll() is None:
            proc.kill()
            proc.communicate()
        thread.join()
    if proc.returncode or raw.strip() != expected:
        raise RuntimeError("A script failed or returned unexpected output.")
    if errors:
        raise RuntimeError("Sampling failed: " + errors[0])
    return rows, wall


def summarize(pair, version, wall, rows):
    mean = peak = longest = ""
    if rows:
        longest = max(row[0] for row in rows)
        if len(rows) >= 10 and longest <= 1:
            mean = sum(d * c for d, c, _, _ in rows) / sum(r[0] for r in rows)
            peak = max(r[3] for r in rows)
    return (pair, version, wall, len(rows), mean, peak, longest, True)


def write_csv(path, header, data):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(data)


def main():
    config = HERE / "benchmark.json"
    cfg = json.loads(config.read_text(encoding="utf-8"))
    if cfg["rows"] % 200:
        raise ValueError("Use a row count divisible by 200 for this pilot.")
    n = cfg["rows"] * cfg["passes"]
    totals = dict(events=n, errors=n // 20, slow=n // 4, latency_sum_ms=n * 199 // 2)
    expected = json.dumps(totals, sort_keys=True, separators=(",", ":")).encode()
    runs, samples = [], []
    for pair, order in enumerate(ORDER):
        for version in order:
            rows, wall = execute(version, config, expected)
            runs.append(summarize(pair, version, wall, rows))
            samples.extend((pair, version, i, *r) for i, r in enumerate(rows, 1))
            print(f"Pair {pair} {version}  {wall:.3f} s  {len(rows)} samples", flush=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    dest = HERE / ("pilot-" + stamp)
    dest.mkdir()
    write_csv(dest / "runs.csv", RUN_COLS, runs)
    write_csv(dest / "samples.csv", SAMPLE_COLS, samples)
    meta = dict(os=platform.system(), architecture=platform.machine(),
                python=platform.python_version(), psutil=psutil.__version__,
                settings=cfg, expected_output=totals, warmup_pair=0)
    (dest / "environment.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    a, b = [statistics.median(r[2] for r in runs if r[0] and r[1] == v) for v in "AB"]
    print(f"Median time A {a:.3f} s, B {b:.3f} s, change {100*(b/a-1):+.1f}%")
    print("Saved", dest)


if __name__ == "__main__":
    main()
