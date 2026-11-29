from __future__ import annotations

import importlib.util
import json
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scripts" / "constant_floor_passk.py"
spec = importlib.util.spec_from_file_location("constant_floor_passk", SCRIPT)
cf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cf)


def test_constant_policy_is_flat_in_k():
    c = cf.curve(cf.simulate(3, 16)["constant"], 8)
    assert set(c.values()) == {0.3}


def test_stochastic_decays_and_is_deterministic():
    a = cf.curve(cf.simulate(3, 16)["stochastic"], 8)
    assert a == cf.curve(cf.simulate(3, 16)["stochastic"], 8)
    assert a["k8"] < a["k1"]


def test_cli_writes_metric_and_provenance(tmp_path):
    p = tmp_path / "r.json"
    assert cf.main(["--seed", "7", "--n", "16", "--k-max", "8", "--out", str(p)]) == 0
    d = json.loads(p.read_text())
    assert d["passk"]["constant"]["k8"] == 0.3
    assert d["provenance"]["started_at"] and d["provenance"]["seeds"] == [7]
