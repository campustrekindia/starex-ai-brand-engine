# Starex AI Brand Engine

A production-grade AI-native university branding automation MVP.

## Purpose

Build cinematic university social media content with AI, store it in Google Drive and Sheets, send it for approval on Telegram, and publish through Meta.

## Phase 1 Status

- FastAPI server with health and generation endpoints
- Claude branding copy generation
- OpenAI image generation stub
- Google Drive upload skeleton
- Google Sheets logging skeleton
- Telegram preview and approval buttons
- Supabase persistence stub
- LangGraph-style orchestration pipeline
- Rolling 7-day planned queue foundation

## Setup

1. Create a Python virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Add environment variables in `.env`.
4. Place a valid Google service account JSON file at `service-account.json`.

## Run

```bash
uvicorn backend.main:app --reload
```

## Endpoints

- `GET /health`
- `POST /generate`
- `POST /telegram/callback`
- `POST /approve/{post_id}`

## Next Steps

- Implement Meta Graph publish
- Complete Telegram approval workflow
- Add analytics collection
- Build daily APScheduler automation
