from __future__ import annotations

from app.models import ApplicationCreate, AssessmentDecision


def score_to_rating(score: int) -> str:
    if score < 50:
        return "Poor"
    if score < 70:
        return "Needs Improvement"
    if score < 85:
        return "Good"
    return "Strong"


def build_decision(application: ApplicationCreate) -> AssessmentDecision:
    recommended: list[str] = []
    rationale: list[str] = []
    score = 20

    if application.architecture in {"Web", "API", "Mixed"}:
        recommended.append("SAST")
        rationale.append("Application includes code paths that benefit from static analysis.")
        score += 10

    if application.internet_facing:
        recommended.append("DAST")
        rationale.append("Internet-facing exposure increases runtime attack surface.")
        score += 15

    if application.contract_requires_pt:
        recommended.append("PT")
        rationale.append("Penetration testing is contractually required by the client.")
        score += 20
    elif application.criticality in {"High", "Critical"} and application.internet_facing:
        recommended.append("PT")
        rationale.append("High criticality plus external exposure warrants penetration testing.")
        score += 15

    if application.handles_pii or application.handles_financial_data:
        recommended.append("OWASP")
        rationale.append("Sensitive data handling requires stronger OWASP-aligned controls.")
        score += 10

    if application.cloud_native or application.third_party_integrations:
        recommended.append("OPA")
        rationale.append("Policy-as-code validation helps govern cloud and integration risk.")
        score += 10

    if application.client_requested_manual_checks or application.notes.strip():
        recommended.append("Manual Review")
        rationale.append("Manual review was requested or context notes require analyst validation.")
        score += 10

    if application.public_file_upload:
        recommended.extend(["DAST", "Manual Review"])
        rationale.append("Public upload functionality needs runtime and manual abuse-case validation.")
        score += 10

    if application.privileged_functions:
        recommended.extend(["PT", "Manual Review"])
        rationale.append("Privileged workflows justify deeper manual and offensive review.")
        score += 10

    if application.has_login:
        rationale.append("Authentication flows should be validated for authorization and session risk.")
        score += 5

    if application.open_source_dependency_risk == "High":
        recommended.append("SAST")
        rationale.append("High dependency risk increases the value of secure code review tooling.")
        score += 10

    if application.owasp_score < 70:
        recommended.append("OWASP")
        rationale.append("OWASP scorecard result shows gaps that need formal remediation review.")
        score += 10

    if application.opa_policy_compliance < 70:
        recommended.append("OPA")
        rationale.append("OPA policy compliance is below target and needs governance validation.")
        score += 10

    unique_recommended = sorted(set(recommended))
    bounded_score = min(score, 100)

    if bounded_score >= 80:
        confidence = "High"
    elif bounded_score >= 55:
        confidence = "Medium"
    else:
        confidence = "Low"

    return AssessmentDecision(
        recommended_assessments=unique_recommended,
        risk_score=bounded_score,
        confidence=confidence,
        rationale=rationale,
        owasp_rating=score_to_rating(application.owasp_score),
        opa_rating=score_to_rating(application.opa_policy_compliance),
    )
