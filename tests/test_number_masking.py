"""Numbers in ordinary log lines must survive masking; <N> exists only inside the clustering probe's templates."""
import json
from datetime import timedelta

from veritas.bench.scenarios import by_category, load_all
from veritas.firewall import Firewall, Masker
from veritas.probes import REGISTRY
from veritas.tools.adapters import build_file_tools


def test_ordinary_log_lines_are_not_number_masked():
    checked = 0
    for sc in load_all():
        planted = [p.lower() for p in sc.truth.planted_sensitive]
        for line in (sc.path / "logs.jsonl").read_text(encoding="utf-8").splitlines() if (sc.path / "logs.jsonl").exists() else []:
            msg = json.loads(line)["message"]
            if any(p in msg.lower() for p in planted):
                continue  # these lines are meant to be masked
            out = Masker(b"k" * 32).mask(msg).text
            assert out == msg and "<N>" not in out, (sc.id, msg, out)
            checked += 1
    assert checked > 20


def test_error_cluster_exposes_a_raw_example_line_with_its_numbers():
    sc = by_category("data_quality_anomaly")
    tools = build_file_tools(sc.path, Firewall(Masker(b"t" * 32)))
    probe = REGISTRY["error_cluster"]
    p = probe.Params(run_id="r", entity=sc.entity, window_start=sc.onset - timedelta(hours=24),
                     window_end=sc.onset + timedelta(hours=1), baseline_start=sc.onset - timedelta(hours=72),
                     baseline_end=sc.onset - timedelta(hours=24), min_severity="WARNING")
    content = probe.run(p, tools)[0].content
    assert "<N>" in content  # the template still has masked numbers ...
    assert "received 4 of 12 shards" in content  # ... and the raw example keeps them, so it can be quoted
