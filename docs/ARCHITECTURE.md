# MediSense AI — Architecture Overview

## Layered Design

MediSense AI enforces strict separation across four layers:

1. **Presentation Layer (`frontend/`)**  
   React 18 + TypeScript + Vite + Tailwind CSS single-page application. All network requests go through typed Axios services in `frontend/src/services/`. Shared system readiness lives in `SystemStatusContext`, and in-memory session activity lives in `SessionActivityContext`.
2. **HTTP / API Layer (`backend/app/api/v1/`)**  
   Thin FastAPI routers (`health`, `system`, `xray`, `laboratory`, `chatbot`). Route handlers validate uploads (`backend/app/utils/file_validation.py`) and Pydantic payloads, then delegate to dependency-injected services.
3. **Service Layer (`backend/app/services/`)**  
   App-scoped `ServiceContainer` exposing `XrayService`, `LaboratoryService`, and `ChatbotService`. Maps domain exceptions to structured JSON error responses without leaking stack traces or PHI.
4. **Independent AI Modules (`modules/`)**  
   - `modules/xray/` — Radiograph validation, DenseNet121 model builder & checkpoint loader, Grad-CAM explainability, patient-level training loop, scikit-learn evaluation.
   - `modules/lab_reports/` — PyMuPDF/Pillow document loader, interchangeable PaddleOCR/EasyOCR adapters, deterministic text cleaner, Regex/NLP parameter parser, printed reference-range classifier, CER/WER/field accuracy metrics.
   - `modules/rag_chatbot/` — Provenance-preserving loader, Unicode/Devanagari-aware chunker, multilingual embeddings interface, FAISS/NumPy cosine vector store, bilingual prompts, configurable LLM providers, citation verifier, retrieval metrics.

## Key Engineering Decisions

- **Stateless privacy-by-design:** No patient records or uploaded files are stored in a database. Logs are structured JSON with explicit redaction of sensitive fields (`query`, `raw_text`, `ocr_text`, `api_key`, etc.).
- **Two-tier dependency manifests:** Core runtime (`requirements.txt`) stays lightweight and CI-friendly; heavy ML/OCR/vector stacks live in `requirements-ml.txt`.
- **Zero fabricated results:** Every module reports explicit readiness states (`model_not_configured`, `ocr_not_configured`, `not_configured`, `abstained`, `retrieval_only`) whenever external weights, OCR engines, vector indices, or LLM credentials are absent.
