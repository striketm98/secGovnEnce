from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from app.models import (
    ApplicationCreate,
    ApplicationRecord,
    ReviewUpdate,
    SessionUser,
    User,
)
from app.rules import build_decision


USERS = {
    "admin": User(
        username="admin",
        password="admin123",
        role="admin",
        full_name="Security Admin",
    ),
    "analyst": User(
        username="analyst",
        password="user123",
        role="user",
        full_name="Security Analyst",
    ),
}

SESSIONS: dict[str, SessionUser] = {}

APPLICATIONS: list[ApplicationRecord] = []


def seed_data() -> None:
    if APPLICATIONS:
        return

    seeded_apps = [
        ApplicationCreate(
            client_name="Northwind Capital",
            application_name="Payments Gateway",
            business_owner="Maya Singh",
            environment="Production",
            internet_facing=True,
            has_login=True,
            handles_pii=True,
            handles_financial_data=True,
            criticality="Critical",
            architecture="API",
            third_party_integrations=True,
            public_file_upload=False,
            privileged_functions=True,
            cloud_native=True,
            open_source_dependency_risk="High",
            owasp_score=61,
            opa_policy_compliance=58,
            contract_requires_pt=True,
            client_requested_manual_checks=True,
            notes="Payment flows and role separation need manual review.",
        ),
        ApplicationCreate(
            client_name="BlueRetail",
            application_name="Vendor Portal",
            business_owner="Arun Das",
            environment="Staging",
            internet_facing=True,
            has_login=True,
            handles_pii=False,
            handles_financial_data=False,
            criticality="Medium",
            architecture="Web",
            third_party_integrations=False,
            public_file_upload=True,
            privileged_functions=False,
            cloud_native=False,
            open_source_dependency_risk="Medium",
            owasp_score=79,
            opa_policy_compliance=83,
            contract_requires_pt=False,
            client_requested_manual_checks=False,
            notes="Supplier onboarding includes document uploads.",
        ),
        ApplicationCreate(
            client_name="GreenLine Health",
            application_name="Patient Connect",
            business_owner="Rhea Menon",
            environment="Production",
            internet_facing=True,
            has_login=True,
            handles_pii=True,
            handles_financial_data=False,
            criticality="High",
            architecture="Web",
            third_party_integrations=True,
            public_file_upload=True,
            privileged_functions=False,
            cloud_native=True,
            open_source_dependency_risk="Medium",
            owasp_score=67,
            opa_policy_compliance=72,
            contract_requires_pt=False,
            client_requested_manual_checks=True,
            notes="Healthcare onboarding requires privacy and document handling review.",
        ),
        ApplicationCreate(
            client_name="Atlas Identity",
            application_name="Access Hub",
            business_owner="Dev Roy",
            environment="Production",
            internet_facing=False,
            has_login=True,
            handles_pii=True,
            handles_financial_data=False,
            criticality="Critical",
            architecture="Mixed",
            third_party_integrations=True,
            public_file_upload=False,
            privileged_functions=True,
            cloud_native=True,
            open_source_dependency_risk="High",
            owasp_score=74,
            opa_policy_compliance=64,
            contract_requires_pt=True,
            client_requested_manual_checks=False,
            notes="Identity and privileged administration flows are in scope.",
        ),
        ApplicationCreate(
            client_name="SunPeak Logistics",
            application_name="Fleet Analytics",
            business_owner="Kabir Sen",
            environment="Internal",
            internet_facing=False,
            has_login=True,
            handles_pii=False,
            handles_financial_data=False,
            criticality="Medium",
            architecture="Desktop",
            third_party_integrations=False,
            public_file_upload=False,
            privileged_functions=False,
            cloud_native=False,
            open_source_dependency_risk="Low",
            owasp_score=88,
            opa_policy_compliance=91,
            contract_requires_pt=False,
            client_requested_manual_checks=False,
            notes="Internal analytics client with low external exposure.",
        ),
        ApplicationCreate(
            client_name="Nova Commerce",
            application_name="Merchant API",
            business_owner="Ishita Paul",
            environment="Production",
            internet_facing=True,
            has_login=True,
            handles_pii=False,
            handles_financial_data=True,
            criticality="High",
            architecture="API",
            third_party_integrations=True,
            public_file_upload=False,
            privileged_functions=True,
            cloud_native=True,
            open_source_dependency_risk="High",
            owasp_score=58,
            opa_policy_compliance=61,
            contract_requires_pt=False,
            client_requested_manual_checks=True,
            notes="Partner API with settlement logic and elevated actions.",
        ),
    ]

    creators = ("admin", "analyst", "admin", "analyst", "admin", "analyst")

    for created_by, app in zip(creators, seeded_apps, strict=True):
        create_application(app, created_by)


def authenticate(username: str, password: str) -> str | None:
    user = USERS.get(username)
    if not user or user.password != password:
        return None

    token = str(uuid4())
    SESSIONS[token] = SessionUser(
        username=user.username,
        role=user.role,
        full_name=user.full_name,
    )
    return token


def get_user_by_token(token: str) -> SessionUser | None:
    return SESSIONS.get(token)


def create_application(payload: ApplicationCreate, username: str) -> ApplicationRecord:
    record = ApplicationRecord(
        id=len(APPLICATIONS) + 1,
        created_by=username,
        created_at=datetime.now(timezone.utc),
        decision=build_decision(payload),
        **payload.model_dump(),
    )
    APPLICATIONS.append(record)
    return record


def update_review(application_id: int, review: ReviewUpdate) -> ApplicationRecord | None:
    for index, application in enumerate(APPLICATIONS):
        if application.id == application_id:
            updated = application.model_copy(update={"status": review.status})
            APPLICATIONS[index] = updated
            return updated
    return None
