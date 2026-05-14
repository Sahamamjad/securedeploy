# SecureDeploy — DevSecOps Security Scanner

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-61DAFB?style=flat&logo=react&logoColor=black)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)
![DevSecOps](https://img.shields.io/badge/DevSecOps-5C6BC0?style=flat)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)

SecureDeploy is a full-stack DevSecOps security dashboard that scans GitHub repositories for exposed secrets, insecure code patterns, dependency risks, and Dockerfile misconfigurations. It generates severity-based findings, security scores, scan history, and exportable reports to help developers identify risks before deployment.

---

## Overview

SecureDeploy clones **public** GitHub repositories into an isolated temporary directory, runs **static** analyzers only (no execution of repository code), persists results to SQLite, and surfaces them through a React dashboard with charts, tables, and PDF/JSON exports.

**Portfolio pitch:** “SecureDeploy is a full-stack DevSecOps security dashboard that scans GitHub repositories for exposed secrets, insecure code patterns, dependency risks, and Dockerfile misconfigurations. It generates severity-based findings, security scores, scan history, and exportable reports to help developers identify risks before deployment.”

---

## Features

- **Secrets:** Gitleaks when installed; hardened regex fallback with **masked** previews only.
- **Python SAST:** Bandit (`bandit -r … -f json`) when `.py` files exist.
- **Dependencies:** `requirements.txt` hygiene checks + **pip-audit** when available.
- **Dockerfiles:** Static checks for root users, `latest` tags, broad `COPY`, sensitive ports, missing `USER`/`HEALTHCHECK`, etc.
- **Repo hygiene:** Flags risky filenames (for example `.env`, key material names).
- **Scoring:** Weighted deductions from 100 by severity (critical/high/medium/low).
- **Exports:** JSON and PDF reports per scan.
- **History:** SQLite-backed scan list with drill-down.

---

## Tech Stack

| Layer    | Technologies                                      |
|----------|---------------------------------------------------|
| Frontend | React, TypeScript, Vite, Tailwind CSS, Recharts  |
| Backend  | FastAPI, Pydantic, SQLAlchemy, Uvicorn, SQLite   |
| Security | Bandit, Gitleaks (optional), pip-audit (optional)|
| DevOps   | Docker, docker-compose, GitHub Actions           |

---

## Screenshots
<img width="2880" height="1800" alt="Screenshot 2026-05-14 at 00 50 33" src="https://github.com/user-attachments/assets/eeebabc2-e722-4046-a56c-4f919b445717" />
<img width="2880" height="1649" alt="Screenshot 2026-05-14 at 00 50 41" src="https://github.com/user-attachments/assets/b85e4520-9d5b-4e9b-97f6-08ceafd28c5d" />
<img width="2880" height="1800" alt="Screenshot 2026-05-14 at 00 59 30" src="https://github.com/user-attachments/assets/438c22bf-d94b-4e07-8963-dc23d62b76fe" />
<img width="1889" height="1776" alt="Screenshot 2026-05-14 at 01 03 47" src="https://github.com/user-attachments/assets/71cf620f-960c-4723-8c07-ebe431a464f1" />
<img width="1316" height="1182" alt="Screenshot 2026-05-14 at 01 04 22" src="https://github.com/user-attachments/assets/1600474a-0d66-4390-85d6-5c7bd357ffef" />
<img width="2385" height="1295" alt="Screenshot 2026-05-14 at 01 07 37" src="https://github.com/user-attachments/assets/55782614-c07a-4194-8bfa-49e98b2b68aa" />






---

## Architecture

```text
Browser (React)
    │  HTTPS / same-origin `/api`
    ▼
FastAPI — routers (`/health`, `/api/scans`, reports)
    │
    ├── SQLite (Scan, Finding)
    └── Services
          ├── git_service (bounded `git clone`)
          ├── scanner_service (orchestration)
          ├── bandit_scanner | secret_scanner | dependency_scanner
          ├── dockerfile_scanner | repo_risk_scanner
          ├── scoring_service
          └── report_service (JSON + PDF)
```

---

## How It Works

1. User submits a **validated** `https://github.com/owner/repo` URL.
2. Backend rejects non-GitHub schemes/hosts and URLs with embedded credentials.
3. Repository is **shallow-cloned** with a **timeout** into a **temporary directory**.
4. Static scanners walk files (with size limits); output is normalized into findings.
5. Severity counts drive the **security score** (minimum 0).
6. Results are stored; the UI charts severity distribution and lists remediation text.
7. Users download **JSON** or **PDF** reports.

---

## Installation

### Prerequisites

- Python **3.12+**
- Node.js **20+**
- **Git** (for cloning targets)
- Optional: **Bandit**, **Gitleaks**, **pip-audit** for fuller results

---

## Running Locally

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API: `http://127.0.0.1:8000` · OpenAPI: `http://127.0.0.1:8000/docs`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

UI: `http://localhost:5173` — Vite proxies `/api` and `/health` to the backend.

---

## Running with Docker

From this directory (`securedeploy`):

```bash
docker-compose up --build
```

- Frontend: `http://localhost:5173` (nginx serving the SPA and proxying `/api` to the backend container).
- Backend API: `http://localhost:8000`

Persisted SQLite lives in the `backend-data` Docker volume.

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness / service name |
| POST | `/api/scans` | Body: `{ "repo_url": "https://github.com/org/repo" }` |
| GET | `/api/scans` | List scans (summary) |
| GET | `/api/scans/{id}` | Scan detail + findings |
| GET | `/api/scans/{id}/report/json` | JSON download |
| GET | `/api/scans/{id}/report/pdf` | PDF download |

---

## Security Considerations

- **Scope:** Only scan repositories **you own or are authorized** to analyze (warning shown in the UI).
- **No code execution:** Analysis uses external CLI tools and parsers only.
- **Injection safety:** Subprocess calls use argument lists (`shell=False`).
- **Clone isolation:** Repositories are deleted after processing (`TemporaryDirectory`).
- **Resource limits:** Clone timeout and maximum extracted size reduce abuse risk.
- **Secrets display:** Matches are **masked** in descriptions.
- **Transport:** Use HTTPS in production; configure `CORS_ORIGINS` explicitly.

---

## Deployment

Typical split deployment:

| Component | Suggested hosts |
|-----------|-----------------|
| Backend | Render, Railway, Fly.io, AWS ECS/Fargate |
| Frontend | Vercel, Netlify, Cloudflare Pages, S3+CloudFront |
| Database | SQLite for MVP; Postgres for multi-instance backends |

Set environment variables from `backend/.env.example`. Point the frontend `VITE_API_URL` at the **public API URL** only when the UI and API live on different origins.

---

## Deployment Proof

Use this block on your portfolio or résumé site:

| Item | Your value |
|------|------------|
| **Live Demo** | Add your deployed URL here |
| **Backend Platform** | Render / Railway / Fly.io |
| **Frontend Platform** | Vercel / Netlify |
| **Containerization** | Docker |
| **CI/CD** | GitHub Actions |
| **Reports** | JSON and PDF export |

**Where to put URLs**

- **README:** Replace the “Live Demo” table cell above with `https://your-app.example`.
- **Portfolio site:** Add the same link next to the project card and a one-line architecture note (React + FastAPI + SQLite).
- **LinkedIn / résumé:** Link the demo and mention static analysis scope (no exploit tooling).

---

## Future Improvements

- OAuth GitHub access for **authorized private** repos (explicit user consent).
- PostgreSQL + Alembic migrations for HA deployments.
- Async task queue (Redis/RQ or Celery) for long scans.
- SARIF export and GitHub Advanced Security–compatible uploads.
- SBOM generation (for example CycloneDX) alongside dependency scanning.
- Scheduled rescans and drift alerts.

---

## GitHub Actions CI

| Location | When to use |
|----------|-------------|
| `securedeploy/.github/workflows/ci.yml` | **Standalone** SecureDeploy repository (this folder is the Git root). |
| `.github/workflows/securedeploy-ci.yml` (repository root) | **Monorepo** layout where SecureDeploy lives under `securedeploy/`. |

**Important:** GitHub loads workflows from the **repository root** `.github` folder only. If SecureDeploy is nested inside another project, keep the root workflow (or merge its jobs into your existing CI) so checks still run.

CI runs backend `pytest` and frontend `npm run build` (`tsc --noEmit` followed by `vite build`).

---

## Tests

```bash
cd backend
pytest
```

---

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE).
