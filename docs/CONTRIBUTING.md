# Contributing Guide

## Branching

- Create feature branches from main.
- Keep commits focused and descriptive.

## Local Validation Before PR

Backend:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m compileall app
```

Frontend:

```powershell
cd frontend
npm run lint
npm run typecheck
npm run build
```

## Documentation Rule

Any new feature, env var, integration, or operational step must be reflected under `docs/` in the appropriate section.
