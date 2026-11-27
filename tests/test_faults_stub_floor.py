from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location("faults_stub_floor", SCRIPTS / "faults_stub_floor.py")
fsf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fsf)


def test_measure_covers_every_cell():
    cells = fsf.measure("no_op", 1, 1, 7)
    assert set(cells) == set(fsf.ENVS)
    assert all(set(v) == set(fsf.PROFILES) for v in cells.values())


def test_cli_writes_metric_and_provenance(tmp_path):
    p = tmp_path / "r.json"
    assert fsf.main(["--seed", "7", "--n", "1", "--k", "1", "--out", str(p)]) == 0
    d = json.loads(p.read_text())
    assert "started_at" in d["provenance"]
    assert "max_pass_at_1" in d["floor"]["by_stub"]["random_tool"]
