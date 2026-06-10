# Elderly Care Assistant

A calm, accessible care dashboard built with Next.js and designed to connect to
a FastAPI backend.

## Frontend

### Requirements

- Node.js 20 or later
- npm 10 or later

### Setup

```bash
cd frontend
npm install
copy .env.example .env.local
npm run dev
```

Open `http://localhost:3000`.

Set `NEXT_PUBLIC_API_BASE_URL` in `frontend/.env.local` to the FastAPI server
origin. It defaults to `http://localhost:8000`.

### API contracts

The frontend uses these FastAPI endpoints:

- `GET /medications` - returns a list of medication objects
- `POST /medications` - creates a medication
- `POST /checkins` - saves a mood and optional note
- `POST /chat` - sends `{ "message": "..." }` and accepts a response containing
  `reply`, `response`, or `message`

The current `docs/HANDOFF.md` and backend files are empty, so these contracts
were inferred from the existing backend router filenames. The UI displays useful
local fallback data when the backend is unavailable.

### Production build

```bash
cd frontend
npm run build
npm start
```
