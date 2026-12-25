from datetime import datetime, timezone

import pytest

from veritas.models import EvidenceDraft, EvidenceKind, Observability

T0 = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)


def make_draft(content: str = "job failed with exit code 1", **over) -> EvidenceDraft:
    fields = dict(
        run_id="run-1",
        kind=EvidenceKind.LOG,
        probe="error_cluster@1",
        tool="logs.query",
        request={"filter": "severity>=ERROR"},
        retrieved_at=T0,
        observability=Observability.FOUND,
        content=content,
        raw_sha256="0" * 64,
    )
    fields.update(over)
    return EvidenceDraft(**fields)


@pytest.fixture
def draft():
    return make_draft


# ---- scenario helpers (step 3) -------------------------------------------------------------
from datetime import timedelta  # noqa: E402

from veritas.bench.scenarios import by_category  # noqa: E402
from veritas.core.evidence_store import EvidenceStore  # noqa: E402
from veritas.firewall import Firewall, Masker  # noqa: E402
from veritas.tools.adapters import build_file_tools  # noqa: E402


class Rig:
    """A scenario wired to adapters, a firewall and a fresh evidence store."""

    def __init__(self, category: str):
        self.sc = by_category(category)
        self.fw = Firewall(Masker(b"t" * 32))
        self.tools = build_file_tools(self.sc.path, self.fw)
        self.store = EvidenceStore()
        self.run_id = "run-test"
        self.onset = self.sc.onset
        self.entity = self.sc.entity

    def params(self, cls, *, hours_before=24, hours_after=0, **extra):
        return cls(run_id=self.run_id, entity=extra.pop("entity", self.entity),
                   window_start=self.onset - timedelta(hours=hours_before),
                   window_end=self.onset + timedelta(hours=hours_after), **extra)

    def run(self, probe, params):
        from veritas.probes import run_probe
        return run_probe(probe, params, self.tools, self.store)


@pytest.fixture
def rig():
    return Rig


@pytest.fixture(autouse=True)
def _no_writes_outside_tmp(tmp_path, monkeypatch):
    """No test may write run output, samples or decisions into the repository."""
    from veritas.approval import cli as review
    from veritas.bench import cli, runner
    monkeypatch.setattr(runner, "TRACES", tmp_path / "_traces")
    monkeypatch.setattr(cli, "SAMPLE_RUNS_DIR", tmp_path / "_samples")
    for module in (cli, review):
        monkeypatch.setattr(module, "DEFAULT_LOG", tmp_path / "_decisions" / "decisions.jsonl")
