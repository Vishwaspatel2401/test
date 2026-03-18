# Full-Stack Calculator

A full-stack calculator app to test CodeSense multi-stack detection.

## Structure

```
backend/         ← Python API (Flask/pytest)
  app.py
  requirements.txt
  tests/
    test_api.py

frontend/        ← React frontend
  package.json
  src/
```

## Running Tests

**Backend:**
```bash
cd backend
pip install -r requirements.txt
pytest tests/
```

**Frontend:**
```bash
cd frontend
npm install
npm test
```
