# TaskFlow — Full-Stack Task Management Platform

A multi-stack application used to stress-test CodeSense's stack detection.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      TaskFlow Platform                       │
├──────────────┬──────────────┬──────────────┬────────────────┤
│   Backend    │   Frontend   │    Mobile    │   CLI / GW     │
│   Python     │   React/TS   │    Expo/RN   │   Go  / Java   │
│   FastAPI    │   Vite       │   TypeScript │   Cobra/Spring │
│   Pydantic   │   TailwindCSS│              │   Cloud GW     │
└──────────────┴──────────────┴──────────────┴────────────────┘
         │                              │
    PostgreSQL                        Redis
```

## Stack Breakdown

| Directory   | Language   | Framework         | Purpose                    |
|-------------|------------|-------------------|----------------------------|
| `backend/`  | Python 3.12| Pydantic + pytest | Core business logic + API  |
| `frontend/` | TypeScript | React 18 + Vite   | Web dashboard              |
| `mobile/`   | TypeScript | Expo + React Native| iOS/Android app           |
| `cli/`      | Go 1.22    | Cobra             | Developer CLI tool         |
| `gateway/`  | Java 21    | Spring Cloud GW   | API Gateway / auth proxy   |

## Running Tests

```bash
# Backend (Python)
cd backend && pip install -r requirements.txt && pytest tests/ -v

# Frontend
cd frontend && npm install && npm test

# CLI
cd cli && go test ./...
```

## CodeSense Integration

CodeSense auto-detects the backend stack (`backend/requirements.txt`) and
runs pytest against the Python service layer. The other stacks are present
but are not the primary test target.
