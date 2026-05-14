"""Pydantic schemas for API requests and responses."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


Severity = Literal["CRITICAL", "HIGH", "MEDIUM", "LOW"]


class ScanCreate(BaseModel):
    repo_url: str = Field(..., min_length=1, max_length=2048)


class FindingOut(BaseModel):
    id: str
    tool: str
    severity: Severity
    title: str
    description: str
    file_path: str
    line_number: int | None = None
    recommendation: str

    model_config = {"from_attributes": True}


class ScanOut(BaseModel):
    id: int
    repo_url: str
    repo_name: str
    security_score: int
    total_findings: int
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    created_at: datetime
    findings: list[FindingOut] = []

    model_config = {"from_attributes": True}


class ScanSummary(BaseModel):
    """Scan without full findings list (for history lists)."""

    id: int
    repo_url: str
    repo_name: str
    security_score: int
    total_findings: int
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    created_at: datetime

    model_config = {"from_attributes": True}


class HealthResponse(BaseModel):
    status: str
    service: str


class ErrorResponse(BaseModel):
    detail: str
