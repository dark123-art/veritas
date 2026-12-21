"""tools.adapters: backend-driven, read-only adapters."""
from __future__ import annotations

from ...firewall import Firewall
from ..backend import Backend, FileBackend
from ..readonly import ReadOnlyTools
from .audit import AuditAdapter
from .composer import RunsAdapter
from .config_snapshot import ConfigSnapshotAdapter
from .git import GitAdapter
from .lineage import LineageAdapter
from .logs import LogsAdapter
from .monitoring import MetricsAdapter
from .past_incidents import PastIncidentsAdapter

ALL_ADAPTERS = (LogsAdapter, MetricsAdapter, GitAdapter, RunsAdapter, AuditAdapter,
                ConfigSnapshotAdapter, LineageAdapter, PastIncidentsAdapter)


def build_tools(backend: Backend, firewall: Firewall | None = None) -> ReadOnlyTools:
    """One ReadOnlyTools facade over every adapter, sharing one Firewall (one masking key)."""
    fw = firewall or Firewall()
    return ReadOnlyTools(cls(backend, fw) for cls in ALL_ADAPTERS)


def build_file_tools(root, firewall: Firewall | None = None) -> ReadOnlyTools:
    return build_tools(FileBackend(root), firewall)
