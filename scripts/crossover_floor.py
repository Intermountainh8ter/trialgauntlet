#!/usr/bin/env python3
"""SIMULATED crossover of a skilled responder's pass^k interval with a seeded random responder's interval on
two-option tasks. Standard library plus the package only."""

from __future__ import annotations

import argparse
import json
import platform
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

from trialgauntlet.metrics import mean, pass_hat_k  # noqa: E402

TASKS = 200
BOOT = 1000


def simulate(seed: int, n: int, tasks: int = TASKS) -> dict:
    """Per-task success counts: random responder p=0.5, skilled responder p ~ Beta(7,3)."""
    rng = random.Random(seed)
    rand = [sum(1 for _ in range(n) if rng.random() < 0.5) for _ in range(tasks)]
    skilled = []
    for _ in range(tasks):
        p = rng.betavariate(7, 3)
        skilled.append(sum(1 for _ in range(n) if rng.random() < p))
    return {"random": rand, "skilled": skilled}


def interval(counts: list[int], n: int, k: int, rng: random.Random, boot: int = BOOT) -> tuple[float, float, float]:
    vals = [pass_hat_k(n, c, k) for c in counts]
    means = sorted(mean([vals[rng.randrange(len(vals))] for _ in vals]) for _ in range(boot))
    return mean(vals), means[int(0.025 * boot)], means[int(0.975 * boot) - 1]


def crossover(seed: int, n: int, k_max: int) -> dict:
    sim = simulate(seed, n)
    rng = random.Random(seed + 1)
    curve = {}
    first = k_max + 1
    for k in range(1, k_max + 1):
        r = interval(sim["random"], n, k, rng)
        s = interval(sim["skilled"], n, k, rng)
        overlap = s[1] <= r[2]
        if overlap and first == k_max + 1:
            first = k
        curve[f"k{k}"] = {
            "random": {"mean": round(r[0], 6), "lo": round(r[1], 6), "hi": round(r[2], 6)},
            "skilled": {"mean": round(s[0], 6), "lo": round(s[1], 6), "hi": round(s[2], 6)},
            "overlap": overlap,
        }
    return {"crossover_k": first, "curve": curve}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--n", type=int, default=32)
    ap.add_argument("--k-max", type=int, default=16)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.n < a.k_max:
        ap.error("n must be at least k-max")
    t0 = time.time()
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    floor = crossover(a.seed, a.n, a.k_max)
    doc = {
        "label": "SIMULATED skilled Beta(7,3) responder vs random responder; pass^k bootstrap intervals, no model",
        "config": {"tasks": TASKS, "bootstrap": BOOT, "n": a.n, "k_max": a.k_max, "none_value": a.k_max + 1},
        "floor": floor,
        "provenance": {
            "started_at": started,
            "seeds": [a.seed],
            "command": "python3 scripts/crossover_floor.py "
            + " ".join(argv if argv is not None else sys.argv[1:]),
            "hardware": f"{platform.machine()} {platform.system()} python {platform.python_version()}, cpu only",
            "wall_s": round(time.time() - t0, 3),
            "data_sources": [],
        },
    }
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
