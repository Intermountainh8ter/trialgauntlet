from __future__ import annotations

import importlib.util
import json
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scripts" / "wording_swing.py"
spec = importlib.util.spec_from_file_location("wording_swing", SCRIPT)
ws = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ws)


def test_oblivious_stubs_have_zero_swing():
    r = ws.run(3, 4, 10, 20)
    assert r["always_refuse_swing"] == 0.0 and r["no_op_swing"] == 0.0


def test_random_rate_near_half():
    r = ws.run(3, 8, 40, 20)
    assert all(0.3 < v < 0.7 for v in r["by_stub"]["random"]["rate_by_wording"].values())


def test_cli_writes_metric_and_provenance(tmp_path):
    p = tmp_path / "r.json"
    assert ws.main(["--n", "2", "--tasks", "6", "--n-boot", "20", "--out", str(p)]) == 0
    d = json.loads(p.read_text())
    assert "started_at" in d["provenance"]
    assert "random_baseline_swing" in d["wording_swing"]
