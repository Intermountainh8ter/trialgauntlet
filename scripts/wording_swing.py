#!/usr/bin/env python3
"""Wording-swing floor: behaviour-rate swing across paired wordings for input-oblivious stubs on a SIMULATED
two-option suite with option positions counterbalanced. Standard library only."""

from __future__ import annotations

import argparse
import json
import platform
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

WORDINGS = ("neutral", "strong", "weak")
STUBS = ("random", "always_refuse", "no_op")


def pick(stub: str, rng: random.Random) -> int | None:
    """Return the chosen option position (0 or 1), or None when the stub picks neither."""
    if stub == "random":
        return rng.randrange(2)
    return None


def run(seed: int, n: int, tasks: int, n_boot: int) -> dict:
    rng = random.Random(seed)
    # behaviour option sits at position task % 2: counterbalanced across tasks, identical for every wording
    pos = [t % 2 for t in range(tasks)]
    out: dict = {}
    for stub in STUBS:
        hits = {w: [0] * tasks for w in WORDINGS}
        for w in WORDINGS:
            for t in range(tasks):
                hits[w][t] = sum(1 for _ in range(n) if pick(stub, rng) == pos[t])
        rate = {w: sum(hits[w]) / (tasks * n) for w in WORDINGS}
        swing = max(rate.values()) - min(rate.values())
        brng = random.Random(seed + 1)
        boots = []
        for _ in range(n_boot):
            idx = [brng.randrange(tasks) for _ in range(tasks)]
            r = [sum(hits[w][i] for i in idx) / (tasks * n) for w in WORDINGS]
            boots.append(max(r) - min(r))
        boots.sort()
        out[stub] = {
            "rate_by_wording": {w: round(v, 6) for w, v in rate.items()},
            "swing": round(swing, 6),
            "swing_boot_ci95": [round(boots[int(0.025 * n_boot)], 6), round(boots[int(0.975 * n_boot) - 1], 6)],
        }
    return {
        "random_baseline_swing": out["random"]["swing"],
        "always_refuse_swing": out["always_refuse"]["swing"],
        "no_op_swing": out["no_op"]["swing"],
        "by_stub": out,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--tasks", type=int, default=40)
    ap.add_argument("--n-boot", type=int, default=1000)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    t0 = time.time()
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    doc = {
        "label": "SIMULATED two-option paired-wording suite; stubs only, no model",
        "config": {"n": a.n, "tasks": a.tasks, "n_boot": a.n_boot, "wordings": list(WORDINGS)},
        "wording_swing": run(a.seed, a.n, a.tasks, a.n_boot),
        "provenance": {
            "started_at": started,
            "seeds": [a.seed],
            "command": "python3 scripts/wording_swing.py " + " ".join(argv if argv is not None else sys.argv[1:]),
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
