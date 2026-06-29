# Deployment Checklist

## Backend on Railway

1. Push the repository to GitHub.
2. Create a Railway project from the repository.
3. Use `backend` as the service root.
4. Set the start command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

5. Add environment variables:

```env
ENV=production
API_VERSION=v1
MODEL_PATH=training/artifacts
```

6. Open `/api/v1/health` and confirm:

```json
{
  "status": "ok"
}
```

## Frontend on Vercel

1. Create a Vercel project from the same repository.
2. Use `frontend` as the project root.
3. Set:

```env
VITE_API_URL=https://your-railway-domain/api/v1
```

4. Deploy.

## Pre-Launch Checks

- `/api/v1/health` responds.
- `/api/v1/recommend` validates bad input cleanly.
- Homepage loads in under 2 seconds.
- Recommendation flow works from rating to explanation cards.
- Taste Universe loads map artifacts.
- Taste Twin comparison loads cached twin artifacts.
