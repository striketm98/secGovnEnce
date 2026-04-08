# Security Governance Dashboard

A starter full-stack application for onboarding client applications and deciding whether they need:

- `SAST` static analysis
- `DAST` dynamic analysis
- `PT` penetration testing
- `OWASP` review
- `OPA` policy validation
- `Manual Review`

It includes:

- `FastAPI` backend with Python decision logic
- `React` + `Vite` frontend with a professional dashboard
- 2 demo user roles: `admin` and `normal user`
- built-in seeded dataset of multiple client application scenarios

## Demo users

- `admin / admin123`
- `analyst / user123`

## Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend runs on `http://127.0.0.1:8000`.

## Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on `http://127.0.0.1:5173`.

## Docker

Build and run everything with one Docker image:

```bash
docker build -t security-governance-dashboard .
docker run -p 8089:8089 security-governance-dashboard
```

Open `http://localhost:8089`.

## Decision logic

The Python rules engine evaluates onboarding conditions such as:

- internet exposure
- authentication
- sensitive data handling
- business criticality
- cloud and third-party integrations
- public upload capability
- privileged workflows
- OWASP score
- OPA policy compliance
- manual client requests

These rules produce:

- recommended assessment types
- risk score
- confidence level
- human-readable rationale

## Main files

- `backend/app/main.py`
- `backend/app/rules.py`
- `backend/app/store.py`
- `frontend/src/App.jsx`
- `frontend/src/styles.css`
