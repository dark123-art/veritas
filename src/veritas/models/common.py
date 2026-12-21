"""Shared pydantic base classes and the FailureClass enum."""
from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)


class FailureClass(str, Enum):
    PIPELINE = "pipeline"
    SCHEMA_CONTRACT = "schema_contract"
    SQL_TRANSFORM = "sql_transform"
    GCP_PLATFORM = "gcp_degradation_misconfig"
    AUTH_CONNECTIVITY = "auth_permissions_connectivity"
    INFRA_CONFIG = "infra_config_change"
    API_DEPENDENCY = "api_rate_limit_dependency"
    DATA_QUALITY = "data_quality"
    APP_CODE = "framework_app_code_defect"
    UNKNOWN = "unknown"
