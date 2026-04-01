# Frontend Setup

## Stack

- Next.js (App Router)
- React
- TypeScript
- shadcn/ui components

## Install

```powershell
cd frontend
npm install
```

## Configuration

Create `frontend/.env.local` and set:

- `NEXT_PUBLIC_BASE_URL=http://localhost:3000`
- `NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1`
- Auth-related keys (`BETTER_AUTH_*`, `DATABASE_URL`, etc.)

## Run

```powershell
npm run dev
```

## Quality Checks

```powershell
npm run lint
npm run typecheck
npm run build
```

## Notes

- Telegram option in UI depends on backend endpoint: `GET /api/v1/integrations/telegram/bot-link`.
- Ensure backend is running before testing chat method selection.
