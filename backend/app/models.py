from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


Role = Literal["admin", "user"]
AssessmentType = Literal["SAST", "DAST", "PT", "OWASP", "OPA", "Manual Review"]
ReviewStatus = Literal["Pending", "Approved", "Needs Clarification"]


class User(BaseModel):
    username: str
    password: str
    role: Role
    full_name: str


class LoginRequest(BaseModel):
    username: str
    password: str


class SessionUser(BaseModel):
    username: str
    role: Role
    full_name: str


class ApplicationCreate(BaseModel):
    client_name: str = Field(min_length=2)
    application_name: str = Field(min_length=2)
    business_owner: str = Field(min_length=2)
    environment: Literal["Production", "Staging", "Internal"]
    internet_facing: bool
    has_login: bool
    handles_pii: bool
    handles_financial_data: bool
    criticality: Literal["Low", "Medium", "High", "Critical"]
    architecture: Literal["Web", "API", "Mobile", "Desktop", "Mixed"]
    third_party_integrations: bool
    public_file_upload: bool
    privileged_functions: bool
    cloud_native: bool
    open_source_dependency_risk: Literal["Low", "Medium", "High"]
    owasp_score: int = Field(ge=0, le=100)
    opa_policy_compliance: int = Field(ge=0, le=100)
    contract_requires_pt: bool = False
    client_requested_manual_checks: bool = False
    notes: str = ""


class AssessmentDecision(BaseModel):
    recommended_assessments: list[AssessmentType]
    risk_score: int = Field(ge=0, le=100)
    confidence: Literal["Low", "Medium", "High"]
    rationale: list[str]
    owasp_rating: Literal["Poor", "Needs Improvement", "Good", "Strong"]
    opa_rating: Literal["Poor", "Needs Improvement", "Good", "Strong"]


class ApplicationRecord(ApplicationCreate):
    id: int
    created_by: str
    created_at: datetime
    status: ReviewStatus = "Pending"
    decision: AssessmentDecision


class ReviewUpdate(BaseModel):
    status: ReviewStatus
