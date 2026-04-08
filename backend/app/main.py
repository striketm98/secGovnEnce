from __future__ import annotations

from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.models import (
    ApplicationCreate,
    LoginRequest,
    ReviewUpdate,
    SessionUser,
)
from app.store import (
    APPLICATIONS,
    authenticate,
    create_application,
    get_user_by_token,
    seed_data,
    update_review,
)

app = FastAPI(title="Security Governance Dashboard", version="1.0.0")

BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIST = BASE_DIR / "frontend_dist"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_current_user(authorization: str = Header(default="")) -> SessionUser:
    token = authorization.removeprefix("Bearer ").strip()
    user = get_user_by_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return user


@app.on_event("startup")
def startup_event() -> None:
    seed_data()


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/login")
def login(payload: LoginRequest) -> dict[str, object]:
    token = authenticate(payload.username, payload.password)
    if not token:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    user = get_user_by_token(token)
    return {"token": token, "user": user}


@app.get("/api/me")
def me(user: SessionUser = Depends(get_current_user)) -> SessionUser:
    return user


@app.get("/api/dashboard")
def dashboard(user: SessionUser = Depends(get_current_user)) -> dict[str, object]:
    user_apps = [
        app for app in APPLICATIONS if user.role == "admin" or app.created_by == user.username
    ]
    total = len(user_apps)
    high_risk = len([app for app in user_apps if app.decision.risk_score >= 80])
    pending = len([app for app in user_apps if app.status == "Pending"])
    pt_needed = len(
        [app for app in user_apps if "PT" in app.decision.recommended_assessments]
    )

    return {
        "summary": {
            "totalApplications": total,
            "highRisk": high_risk,
            "pendingReview": pending,
            "ptRequired": pt_needed,
        },
        "applications": user_apps,
    }


@app.post("/api/applications")
def create_new_application(
    payload: ApplicationCreate, user: SessionUser = Depends(get_current_user)
) -> dict[str, object]:
    record = create_application(payload, user.username)
    return {"application": record}


@app.post("/api/applications/{application_id}/review")
def review_application(
    application_id: int,
    payload: ReviewUpdate,
    user: SessionUser = Depends(get_current_user),
) -> dict[str, object]:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    updated = update_review(application_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Application not found")
    return {"application": updated}


if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")


@app.get("/{full_path:path}", include_in_schema=False)
def frontend_app(full_path: str) -> FileResponse:
    index_file = FRONTEND_DIST / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    raise HTTPException(status_code=404, detail="Frontend build not found")
