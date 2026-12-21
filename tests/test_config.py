import hashlib
from pathlib import Path

import pytest
import yaml

from veritas.core.config import REQUIRED_ROLES, ConfigError, load_config

REPO_CONFIG = Path(__file__).resolve().parents[1] / "config" / "models.yaml"


def valid_data():
    return {
        "version": 1,
        "calibration_version": "c0",
        "roles": {
            r: {"model": f"pinned-{r}-2026-01-01", "temperature": 0.0, "top_p": 1.0, "seed": i}
            for i, r in enumerate(REQUIRED_ROLES)
        },
    }


def write(tmp_path, data):
    p = tmp_path / "models.yaml"
    p.write_text(yaml.safe_dump(data) if not isinstance(data, str) else data, encoding="utf-8")
    return p


def test_repo_config_loads():
    cfg = load_config(REPO_CONFIG)
    assert set(cfg.roles) == set(REQUIRED_ROLES)
    assert cfg.config_sha256 == hashlib.sha256(REPO_CONFIG.read_bytes()).hexdigest()


def test_default_path_is_repo_config():
    assert load_config().config_sha256 == load_config(REPO_CONFIG).config_sha256


def test_valid_config_accessors(tmp_path):
    cfg = load_config(write(tmp_path, valid_data()))
    assert cfg.model_ids()["triage"] == "pinned-triage-2026-01-01"
    assert cfg.sampling()["verifier"] == {"temperature": 0.0, "top_p": 1.0, "seed": 4}
    assert cfg.calibration_version == "c0"


def test_missing_role_rejected(tmp_path):
    d = valid_data()
    del d["roles"]["verifier"]
    with pytest.raises(ConfigError, match="missing roles"):
        load_config(write(tmp_path, d))


def test_unknown_role_rejected(tmp_path):
    d = valid_data()
    d["roles"]["extra"] = d["roles"]["triage"]
    with pytest.raises(ConfigError, match="unknown roles"):
        load_config(write(tmp_path, d))


@pytest.mark.parametrize("model", ["", "gpt latest", "some-model-latest", " padded "])
def test_unpinned_model_rejected(tmp_path, model):
    d = valid_data()
    d["roles"]["triage"]["model"] = model
    with pytest.raises(ConfigError):
        load_config(write(tmp_path, d))


def test_missing_model_field_has_no_default(tmp_path):
    d = valid_data()
    del d["roles"]["triage"]["model"]
    with pytest.raises(ConfigError):
        load_config(write(tmp_path, d))


def test_bad_sampling_values_rejected(tmp_path):
    d = valid_data()
    d["roles"]["triage"]["top_p"] = 0
    with pytest.raises(ConfigError):
        load_config(write(tmp_path, d))


def test_extra_fields_rejected(tmp_path):
    d = valid_data()
    d["roles"]["triage"]["api_key"] = "nope"
    with pytest.raises(ConfigError):
        load_config(write(tmp_path, d))


def test_malformed_yaml_and_wrong_shape(tmp_path):
    with pytest.raises(ConfigError, match="malformed"):
        load_config(write(tmp_path, "roles: [unclosed"))
    with pytest.raises(ConfigError, match="mapping"):
        load_config(write(tmp_path, "- a\n- b\n"))


def test_missing_file(tmp_path):
    with pytest.raises(ConfigError, match="cannot read"):
        load_config(tmp_path / "nope.yaml")


def test_config_sha_cannot_be_configured(tmp_path):
    d = valid_data()
    d["config_sha256"] = "x"
    with pytest.raises(ConfigError, match="computed"):
        load_config(write(tmp_path, d))
