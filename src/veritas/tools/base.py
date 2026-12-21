"""Read-only Tool base class: an explicit allow-list of operations, enforced on every call."""
from __future__ import annotations

from typing import Any, ClassVar

from .readonly import ReadOnlyViolation, assert_read_only, is_write_op_name


class Tool:
    """Base for adapters. Subclasses declare ``name`` and ``allowed_ops`` and implement ``_execute``.

    ``call`` is the only public entry point; it rejects (1) ops not on the allow-list and
    (2) any op/argument that carries a write or exec verb, *before* ``_execute`` runs.
    """

    name: ClassVar[str] = ""
    allowed_ops: ClassVar[frozenset[str]] = frozenset()

    def __init_subclass__(cls, **kw: Any) -> None:
        super().__init_subclass__(**kw)
        if cls.__dict__.get("name") is None and cls.__dict__.get("allowed_ops") is None:
            return  # intermediate abstract subclass
        if not cls.name:
            raise TypeError(f"{cls.__name__} must define a non-empty `name`")
        ops = frozenset(cls.allowed_ops)
        if not ops:
            raise TypeError(f"{cls.__name__} must allow-list at least one operation")
        bad = sorted(o for o in ops if is_write_op_name(o))
        if bad:
            raise TypeError(f"{cls.__name__} allow-lists write-like operations: {bad}")
        cls.allowed_ops = ops

    def call(self, op: str, **params: Any) -> Any:
        if op not in self.allowed_ops:
            raise ReadOnlyViolation(
                f"{self.name}.{op} is not an allow-listed operation; allowed: {sorted(self.allowed_ops)}"
            )
        assert_read_only(op, params)
        return self._execute(op, params)

    def _execute(self, op: str, params: dict[str, Any]) -> Any:  # pragma: no cover - abstract
        raise NotImplementedError
