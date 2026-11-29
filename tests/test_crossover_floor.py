from __future__ import annotations

import importlib.util
import json
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scripts" / "crossover_floor.py"
spec = importlib.util.spec_from_file_location("crossover_floor", SCRIPT)
cx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cx)


def test_deterministic():
    assert cx.crossover(3, 16, 4) == cx.crossover(3, 16, 4)


def test_random_floor_decays_below_skilled():
    c = cx.crossover(3, 16, 4)["curve"]
    assert c["k4"]["random"]["mean"] < c["k4"]["skilled"]["mean"]
    assert c["k1"]["random"]["mean"] < 0.6


def test_cli_writes_metric_and_provenance(tmp_path):
    p = tmp_path / "r.json"
    assert cx.main(["--seed", "7", "--n", "16", "--k-max", "4", "--out", str(p)]) == 0
    d = json.loads(p.read_text())
    assert 1 <= d["floor"]["crossover_k"] <= 5
    assert d["provenance"]["started_at"] and d["provenance"]["seeds"] == [7]
