#!/usr/bin/env python3
"""SIMULATED template-variant pass^k floor: a template-oblivious random responder is scored under a baseline
template and a no-op (byte-identical) template on the same task set. The responder ignores the template, so the
difference between the two rows is replicate noise. Standard library plus the package only."""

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

from trialgauntlet.metrics import TaskOutcome, mean, pass_hat_k  # noqa: E402

P_SUCCESS = 0.5
EXTRA_REPLICATES = 20


def replicate(rng: random.Random, tasks: int, n: int, p: float = P_SUCCESS) -> list[TaskOutcome]:
    out = []
    for i in range(tasks):
        c = sum(1 for _ in range(n) if rng.random() < p)
        out.append(TaskOutcome("sim", i, "T1", "act", "sim", n, c, c))
    return out


def pass_hat(outcomes: list[TaskOutcome], k: int) -> float:
    return mean([pass_hat_k(o.n, o.c, k) for o in outcomes])


def study(seed: int, n: int, k: int, tasks: int) -> dict:
    rng = random.Random(seed)
    base = pass_hat(replicate(rng, tasks, n), k)
    noop = pass_hat(replicate(rng, tasks, n), k)
    reps = [pass_hat(replicate(rng, tasks, n), k) for _ in range(EXTRA_REPLICATES)]
    mu = mean(reps)
    sd = (sum((r - mu) ** 2 for r in reps) / (len(reps) - 1)) ** 0.5
    return {
        "baseline_template": {"pass_hat_k": round(base, 6)},
        "noop_template": {"pass_hat_k": round(noop, 6), "pass_hat_k_abs_diff": round(abs(base - noop), 6)},
        "replicate_noise": {
            "replicates": EXTRA_REPLICATES,
            "mean_pass_hat_k": round(mu, 6),
            "sd_pass_hat_k": round(sd, 6),
            "max_abs_dev_from_mean": round(max(abs(r - mu) for r in reps), 6),
        },
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--tasks", type=int, default=40)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.n < a.k:
        ap.error("n must be at least k")
    t0 = time.time()
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    doc = {
        "label": "SIMULATED template-oblivious random responder under baseline and no-op templates; no model involved",
        "config": {"tasks": a.tasks, "n": a.n, "k": a.k, "p_success": P_SUCCESS},
        "template_floor": study(a.seed, a.n, a.k, a.tasks),
        "provenance": {
            "started_at": started,
            "seeds": [a.seed],
            "command": "python3 scripts/template_floor.py " + " ".join(argv if argv is not None else sys.argv[1:]),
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
