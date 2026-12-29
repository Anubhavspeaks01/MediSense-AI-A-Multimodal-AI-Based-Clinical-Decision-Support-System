# MediSense AI — Deployment Guide

## Option A: Local Development

### Backend
```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Optional for trained weights, image OCR, embeddings & FAISS:
# pip install -r requirements-ml.txt
cp .env.example .env
uvicorn backend.app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173`. Vite proxies `/api/*` requests to `http://localhost:8000`.

## Option B: Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

- Frontend (Nginx + SPA + `/api/` reverse proxy): `http://localhost:3000`
- Backend FastAPI + Swagger UI: `http://localhost:8000/docs`

To include heavy ML/OCR/RAG packages in the backend container, change `INSTALL_ML: "true"` in `docker-compose.yml` (increases image size substantially). Mount trained checkpoints into `./models/` and built vector indices into `./knowledge_base/index/`.

> Never bake `.env` secrets, API keys, or patient datasets into Docker images.
