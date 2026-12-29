# MediSense AI — REST API Reference

Base prefix: `/api/v1`  
Interactive OpenAPI / Swagger UI: `http://localhost:8000/docs`

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/v1/health` | Service liveness check (no heavy ML checks). |
| `GET` | `/api/v1/system/status` | Module readiness, installed dependencies, missing prerequisites, and upload limits. |
| `POST` | `/api/v1/xray/analyze` | Multipart PNG/JPEG radiograph upload → validation, preprocessing, DenseNet121 + Grad-CAM (or `model_not_configured`). |
| `POST` | `/api/v1/laboratory/analyze` | Multipart PDF/PNG/JPEG lab report upload (optional `ocr_engine` form field) → structured parameter table + raw text (or `ocr_not_configured`). |
| `POST` | `/api/v1/chatbot/query` | JSON query (`query`, `language`, optional `top_k`, `conversation_history`) → grounded citation-backed Hindi/English answer (or `abstained` / `retrieval_only` / `not_configured`). |

## Consistent Error Envelope

All error responses (`400`, `413`, `415`, `422`, `429`, `500`, `502`, `503`) follow:

```json
{
  "error": {
    "code": "unsupported_media_type",
    "message": "Unsupported file extension '.txt'. Allowed: .jpeg, .jpg, .png.",
    "details": {}
  },
  "request_id": "a1b2c3...",
  "timestamp": "2026-12-30T00:00:00Z"
}
```

Every HTTP response also sets `X-Request-ID`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: strict-origin-when-cross-origin`.
