#!/usr/bin/env python3
"""SIMULATED constant-answer floor under pass^k: a policy that always answers "no action" scores the share of
no-action tasks at every k, while a stochastic policy matched to the same pass@1 decays. Standard library plus
the package only."""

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

TASKS = 200
NO_ACTION_SHARE = 0.30


def _task(i: int, n: int, c: int) -> TaskOutcome:
    return TaskOutcome("sim", i, "T1", "act", "sim", n, c, c)


def simulate(seed: int, n: int, tasks: int = TASKS, share: float = NO_ACTION_SHARE) -> dict:
    """Return per-task success counts for the constant and the stochastic policy."""
    rng = random.Random(seed)
    n_no_action = round(tasks * share)
    constant = [_task(i, n, n if i < n_no_action else 0) for i in range(tasks)]
    # per-task success probability uniform on [0, 2*share] has mean `share`, so pass@1 matches in expectation
    stoch = []
    for i in range(tasks):
        p = rng.uniform(0.0, 2 * share)
        stoch.append(_task(i, n, sum(1 for _ in range(n) if rng.random() < p)))
    return {"constant": constant, "stochastic": stoch}


def curve(outcomes: list[TaskOutcome], k_max: int) -> dict:
    return {f"k{k}": round(mean([pass_hat_k(o.n, o.c, k) for o in outcomes]), 6) for k in range(1, k_max + 1)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--n", type=int, default=32)
    ap.add_argument("--k-max", type=int, default=8)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.n < a.k_max:
        ap.error("n must be at least k-max")
    t0 = time.time()
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    sim = simulate(a.seed, a.n)
    passk = {name: curve(out, a.k_max) for name, out in sim.items()}
    km = f"k{a.k_max}"
    doc = {
        "label": "SIMULATED constant-answer vs matched stochastic policy; pass^k curve, no model involved",
        "config": {"tasks": TASKS, "no_action_share": NO_ACTION_SHARE, "n": a.n, "k_max": a.k_max},
        "passk": passk,
        "contrast": {
            "constant_flat_gap": round(abs(passk["constant"]["k1"] - passk["constant"][km]), 6),
            "stochastic_drop_at_kmax": round(passk["constant"][km] - passk["stochastic"][km], 6),
            "matched_pass_at_1_diff": round(passk["constant"]["k1"] - passk["stochastic"]["k1"], 6),
        },
        "provenance": {
            "started_at": started,
            "seeds": [a.seed],
            "command": "python3 scripts/constant_floor_passk.py "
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
