import json

import pytest

from veritas.tools.backend import SOURCE_FILES, Backend, FileBackend, SourceUnavailable


def make(tmp_path, **files):
    for name, text in files.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    return FileBackend(tmp_path)


def test_reads_jsonl_and_json(tmp_path):
    b = make(tmp_path, **{"logs.jsonl": '{"a": 1}\n\n{"a": 2}\n', "lineage.json": '{"edges": []}'})
    assert isinstance(b, Backend)
    assert b.read("logs") == [{"a": 1}, {"a": 2}]
    assert b.read("lineage") == {"edges": []}


def test_empty_source_is_empty_list_not_unavailable(tmp_path):
    assert make(tmp_path, **{"logs.jsonl": ""}).read("logs") == []


def test_missing_source_is_unavailable(tmp_path):
    with pytest.raises(SourceUnavailable, match="not configured"):
        make(tmp_path).read("audit")


def test_unavailable_marker_carries_reason(tmp_path):
    b = make(tmp_path, **{"audit.jsonl": '{"x": 1}\n', "unavailable.json": json.dumps({"audit": "permission denied"})})
    with pytest.raises(SourceUnavailable, match="permission denied"):
        b.read("audit")


@pytest.mark.parametrize("bad", ["../secrets", "logs/../../x", "C:/windows/win.ini", "unavailable", ""])
def test_callers_cannot_choose_paths(tmp_path, bad):
    with pytest.raises(KeyError):
        make(tmp_path).read(bad)


def test_source_table_has_no_path_separators():
    assert all("/" not in f and "\\" not in f and ".." not in f for f in SOURCE_FILES.values())


def test_backend_exposes_no_write_surface():
    public = {n for n in dir(FileBackend) if not n.startswith("_")}
    assert public == {"read", "uri"}


def test_missing_root_rejected(tmp_path):
    with pytest.raises(FileNotFoundError):
        FileBackend(tmp_path / "nope")
