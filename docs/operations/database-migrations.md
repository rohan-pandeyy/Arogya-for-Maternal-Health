# Database Migrations (Alembic)

## Apply Latest Migrations

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m alembic upgrade head
```

## Check Migration State

```powershell
python -m alembic current
python -m alembic history --verbose
```

## Create a New Migration

```powershell
python -m alembic revision -m "describe-change"
```

## Best Practices

- Keep migration names small and descriptive.
- Prefer deterministic explicit constraint names within PostgreSQL identifier limits.
- Test upgrades from empty DB and from existing DB states.
- Run migrations before backend startup in fresh environments.
