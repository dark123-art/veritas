"""Status views: a package together with its approval status, as JSON and Markdown.

A view is derived. It is rebuilt from the unchanged package and the decision log, and written to ``status/`` beside the
package. The package stays the record of what was reviewed, and the log the record of what was decided.
"""
from __future__ import annotations

import json
from pathlib import Path

from .gate import approval_status, decision_for, load_package, read_log
from .package import inline, package_stem, render_markdown

STATUS_DIR = "status"
STATUS_TEXT = {"PENDING": "pending, no decision yet", "APPROVED": "approved", "REJECTED": "rejected",
               "INVESTIGATE_FURTHER": "sent back to investigate further"}
NOTE = ("Derived from the unchanged package and the decision log. An approval is a recorded decision: Veritas applied "
        "nothing.")


def build_view(package: dict, entries: list[dict]) -> dict:
    status = approval_status(package, entries)
    return {"approval_status": status, "approval_status_label": STATUS_TEXT[status],
            "decision": decision_for(package, entries), "note": NOTE, "package": package}


def render_view(view: dict) -> str:
    d, p = view["decision"], view["package"]
    out = [f"# Approval status: {view['approval_status_label']}", "", f"> {view['note']}", "",
           f"- Package: {inline(p['investigation_id'])}, revision {p.get('revision', 1)}",
           f"- Package hash (sha256): `{p['content_sha256']}`"]
    if d:
        out += [f"- Decided at: {d['ts']}",
                f"- Decided by: {inline(d['reviewer'])} (name as typed, not authenticated)",
                f"- Reason: {inline(d['reason'] or 'none given')}",
                f"- Log entry: {d['n']} (`{d['entry_sha256']}`)"]
    return "\n".join(out) + "\n\nThe package follows as it was written, before any decision.\n\n---\n\n" + render_markdown(p)


def write_views(package_path: Path, log: Path) -> tuple[Path, Path]:
    """Write both views for a package. Raises GateError if the package or the log does not verify."""
    package = load_package(package_path)
    view = build_view(package, read_log(log))
    out = Path(package_path).parent / STATUS_DIR
    out.mkdir(parents=True, exist_ok=True)
    stem = package_stem(package["investigation_id"], package.get("revision", 1))
    json_path, md_path = out / f"{stem}.json", out / f"{stem}.md"
    json_path.write_text(json.dumps(view, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    md_path.write_text(render_view(view), encoding="utf-8", newline="\n")
    return json_path, md_path
