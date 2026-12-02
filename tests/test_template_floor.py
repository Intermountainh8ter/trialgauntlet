from __future__ import annotations

import importlib.util
import json
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scripts" / "template_floor.py"
spec = importlib.util.spec_from_file_location("template_floor", SCRIPT)
tf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tf)


def test_study_is_deterministic():
    assert tf.study(3, 8, 4, 40) == tf.study(3, 8, 4, 40)


def test_diff_matches_rows_and_noise_reported():
    s = tf.study(3, 8, 4, 40)
    d = abs(s["baseline_template"]["pass_hat_k"] - s["noop_template"]["pass_hat_k"])
    assert abs(s["noop_template"]["pass_hat_k_abs_diff"] - d) < 1e-5
    assert s["replicate_noise"]["sd_pass_hat_k"] >= 0


def test_cli_writes_metric_and_provenance(tmp_path):
    p = tmp_path / "r.json"
    assert tf.main(["--seed", "7", "--n", "8", "--k", "4", "--tasks", "40", "--out", str(p)]) == 0
    d = json.loads(p.read_text())
    assert 0.0 <= d["template_floor"]["noop_template"]["pass_hat_k_abs_diff"] <= 1.0
    assert d["provenance"]["started_at"] and d["provenance"]["seeds"] == [7]
