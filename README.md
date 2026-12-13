# Ward Sewa — starter project

A beginner-friendly multi-ward municipal service portal starter.

## Stack
- Frontend: React + Vite
- Backend: FastAPI
- Local database: SQLite (development only)
- Roles: `municipality_admin`, `ward_admin`, `ward_staff`, `citizen`

## Run locally

### 1. Backend
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs

### 2. Frontend
Open another terminal:
```bash
cd frontend
npm install
npm run dev
```
Open the URL printed by Vite (usually http://localhost:5173).

## Important
This is an educational MVP scaffold. It intentionally does not include production-grade login,
password reset, audit logging, file scanning, rate limiting, backups, or official government API
integration. Do not publish real citizen personal data using this starter.

Before deployment:
- replace SQLite with PostgreSQL;
- implement secure authentication and role/tenant authorization;
- use HTTPS and secret management;
- have the municipality verify all service requirements, fees, and notices;
- add audit logs, backups, retention rules, and security testing.

The sample service and notice records are clearly illustrative only.
