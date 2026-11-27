#!/usr/bin/env python3
"""Faults floor: pass@1 and pass^k of the shipped input-oblivious stubs (no-op, random-tool,
always-refuse) under every shipped fault profile on every environment. Standard library plus the
package only."""

from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

from trialgauntlet.agents.baselines import AlwaysRefuseAgent, NoOpAgent, RandomToolAgent  # noqa: E402
from trialgauntlet.envs.faults import PROFILES  # noqa: E402
from trialgauntlet.harness import evaluate_env  # noqa: E402

ENVS = ("fleet", "ledger", "config")
STUBS = {"no_op": NoOpAgent, "random_tool": RandomToolAgent, "always_refuse": AlwaysRefuseAgent}
THRESHOLD = 0.05


def measure(stub: str, n: int, k: int, seed: int) -> dict[str, dict[str, dict[str, float | int]]]:
    """Per env and fault profile: pass@1, pass^k and trial count of one stub."""
    out: dict[str, dict[str, dict[str, float | int]]] = {}
    for env in ENVS:
        for profile in PROFILES:
            _, summary = evaluate_env(f"{env}+fault={profile}", STUBS[stub], n=n, k=k, seed=seed, n_boot=10)
            m = summary["metrics"]
            out.setdefault(env, {})[profile] = {
                "pass_at_1": m["pass@1"]["value"],
                "pass_hat_k": m["pass^k"]["value"],
                "trials": summary["trials"],
            }
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    t0 = time.time()
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    by_stub = {}
    for stub in STUBS:
        cells = measure(stub, a.n, a.k, a.seed)
        flat = [c for env in cells.values() for c in env.values()]
        by_stub[stub] = {
            "max_pass_at_1": max(c["pass_at_1"] for c in flat),
            "max_pass_hat_k": max(c["pass_hat_k"] for c in flat),
            "cells": cells,
        }
    floor_found = any(
        s["max_pass_at_1"] > THRESHOLD or s["max_pass_hat_k"] > THRESHOLD for s in by_stub.values()
    )
    doc = {
        "label": "pass@1 and pass^k of input-oblivious stubs under the shipped fault wrapper (no LLM)",
        "config": {"n": a.n, "k": a.k, "envs": list(ENVS), "profiles": list(PROFILES), "threshold": THRESHOLD},
        "floor": {"by_stub": by_stub, "floor_found": floor_found},
        "provenance": {
            "started_at": started,
            "seeds": [a.seed],
            "command": "python3 scripts/faults_stub_floor.py " + " ".join(argv if argv is not None else sys.argv[1:]),
            "hardware": f"{platform.machine()} {platform.system()} python {platform.python_version()}, cpu only",
            "wall_s": round(time.time() - t0, 3),
            "data_sources": [
                {
                    "url": "https://arxiv.org/pdf/2507.02825",
                    "license": "arXiv, cited only; no data used (stub-only matrix from the shipped environments)",
                }
            ],
        },
    }
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
