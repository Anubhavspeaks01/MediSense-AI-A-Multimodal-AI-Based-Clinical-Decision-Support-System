<!-- Section 1: Project Title and Introduction -->

# MediSense AI

**Multimodal Clinical Assistant for Early Disease Detection using Medical Imaging, Lab Reports and RAG-based Chatbot**

MediSense AI is a B.Tech final-year research-oriented capstone project in the Department of Computer Science & Engineering (Artificial Intelligence & Machine Learning) at **KIET Group of Institutions, Ghaziabad, Uttar Pradesh, India** (Academic Year 2026–27). The project aims to investigate and build an integrated, explainable multimodal clinical decision-support prototype combining chest radiograph analysis, automated laboratory report structuring, and bilingual (Hindi/English) citation-backed medical question answering.

> **Repository Status Note:** MediSense AI now has a complete, modular **full-stack application scaffold and implemented pipelines** across `backend/`, `frontend/`, `modules/`, `scripts/`, `docker/`, and `docs/`. Automated backend tests pass (`35/35`). Optional heavy ML assets—trained DenseNet121 weights, PaddleOCR/EasyOCR runtimes, and populated FAISS knowledge-base indices—are intentionally **not fabricated or bundled**; until configured, each module reports an explicit, honest setup state. Experimental metrics remain **`Evaluation pending`**.

---

<!-- Section 2: Professional Project Banner Placeholder -->

## Banner

> **Banner Placeholder**
>
> A project banner image (recommended: `docs/assets/medisense-banner.png`, 1280×360 px PNG/SVG showing the MediSense AI title and three core modules) has not been added yet.
> Replace this block once the asset is created:
>
> ```markdown
> ![MediSense AI Banner](docs/assets/medisense-banner.png)
> ```

---

<!-- Section 3: Badges -->

## Badges

Only verifiable, non-fabricated informational badges are included below. Dynamic badges (CI status, code coverage, releases, license, stars) should be added only after the corresponding workflows and repository metadata are configured on GitHub.

![Project Status](https://img.shields.io/badge/Status-Active%20Development-0f766e)
![Capstone](https://img.shields.io/badge/B.Tech%20Capstone-2026--27-blue)
![Institution](https://img.shields.io/badge/KIET%20Group%20of%20Institutions-CSE%20(AI%20%26%20ML)-informational)
![Languages](https://img.shields.io/badge/Target%20Languages-English%20%7C%20Hindi-success)
![License](https://img.shields.io/badge/License-Not%20Yet%20Set-yellow)

---

## Table of Contents

- [1. Project Title and Introduction](#medisense-ai)
- [2. Banner](#banner)
- [3. Badges](#badges)
- [4. Project Overview](#4-project-overview)
- [5. Problem Statement](#5-problem-statement)
- [6. Motivation](#6-motivation)
- [7. Research Objectives](#7-research-objectives)
- [8. Key Features and Project Status](#8-key-features-and-project-status)
- [9. Three Core AI Modules](#9-three-core-ai-modules)
- [10. System Architecture](#10-system-architecture)
- [11. Detailed Workflow Diagrams](#11-detailed-workflow-diagrams)
- [12. Technology Stack](#12-technology-stack)
- [13. Repository Directory Structure](#13-repository-directory-structure)
- [14. Installation and Setup Instructions](#14-installation-and-setup-instructions)
- [15. Environment Configuration](#15-environment-configuration)
- [16. Running the Application](#16-running-the-application)
- [17. API Documentation](#17-api-documentation)
- [18. Dataset Sources and Preparation](#18-dataset-sources-and-preparation)
- [19. Medical Knowledge Base](#19-medical-knowledge-base)
- [20. Model Training Instructions](#20-model-training-instructions)
- [21. Evaluation Metrics and Methodology](#21-evaluation-metrics-and-methodology)
- [22. Experimental Results](#22-experimental-results)
- [23. Screenshots and Demo](#23-screenshots-and-demo)
- [24. Research Background and Related Work](#24-research-background-and-related-work)
- [25. Privacy and Ethical Considerations](#25-privacy-and-ethical-considerations)
- [26. Medical Safety Disclaimer](#26-medical-safety-disclaimer)
- [27. Future Development Roadmap](#27-future-development-roadmap)
- [28. Team Members and Contributions](#28-team-members-and-contributions)
- [29. Faculty Supervisor](#29-faculty-supervisor)
- [30. How to Contribute](#30-how-to-contribute)
- [31. References and Research Papers](#31-references-and-research-papers)
- [32. License](#32-license)

---

## 4. Project Overview

Clinical workflows rarely rely on a single data modality in isolation. Physicians synthesize imaging findings, structured laboratory measurements, and authoritative medical guidelines before reaching an assessment. **MediSense AI** explores a unified, modular architecture that brings three complementary AI pipelines under a single prototype interface:

1. **Chest X-ray Analysis (`Planned`):** Transfer-learning-based multi-label thoracic abnormality classification with DenseNet121 and visual explanations via Grad-CAM.
2. **Laboratory Report Intelligence (`Planned`):** OCR-driven extraction of structured clinical parameters, values, units, and reference ranges from PDF and scanned pathology reports, highlighting out-of-range measurements.
3. **Bilingual Medical RAG Chatbot (`Planned`):** Retrieval-Augmented Generation (RAG) answering medical queries in **Hindi** and **English**, grounded strictly in curated authoritative medical sources with explicit source citations.

The project is explicitly designed as an **academic decision-support and educational prototype**—not a replacement for licensed clinicians or diagnostic software.

---

## 5. Problem Statement

Modern early-disease screening and patient-facing health literacy tools face four recurring technical and usability limitations:

1. **Siloed unimodal systems:** Most academic and open-source healthcare prototypes analyze only a single modality (either an X-ray image, a document, or text Q&A), leaving users to manually cross-reference findings across fragmented tools.
2. **Opaque imaging predictions:** Deep learning classifiers for chest radiographs frequently output raw probabilities without interpretable visual evidence, limiting clinician trust and error auditing.
3. **Unstructured clinical documents:** Pathology and diagnostic laboratory reports are commonly distributed as scanned images or inconsistent PDFs, making automated extraction of parameters, units, and reference intervals error-prone without robust OCR and post-processing.
4. **Hallucination and language barriers in medical Q&A:** General-purpose large language models (LLMs) may generate unverified medical claims without source attribution and often deliver lower accuracy or poorer readability in non-English languages such as Hindi.

---

## 6. Motivation

- **Clinical accessibility:** Primary and rural healthcare environments—particularly in multilingual regions such as India—experience high patient-to-physician ratios and linguistic barriers that limit timely understanding of diagnostic reports.
- **Trustworthy AI engineering:** Combining explainable computer vision (Grad-CAM), deterministic range-checking against extracted reference intervals, and source-grounded RAG offers an opportunity to study practical transparency patterns in clinical AI.
- **Reproducible academic research:** Establishing clean baselines, disciplined data splits, error metrics across all three modalities, and honest documentation creates a rigorous foundation for capstone evaluation and potential subsequent research publication.

---

## 7. Research Objectives

The proposed research objectives of MediSense AI are to:

1. **Design and benchmark a multi-label chest X-ray classifier** using transfer learning with DenseNet121, paired with Grad-CAM heatmaps to examine spatial alignment between predicted abnormalities and image regions.
2. **Develop and evaluate an OCR + NLP extraction pipeline** capable of parsing PDF and scanned laboratory reports into structured records (parameter name, value, unit, reference interval, and out-of-range flag) across heterogeneous report layouts.
3. **Build and assess a bilingual (Hindi and English) medical RAG pipeline** using curated authoritative documents, dense semantic embeddings, FAISS retrieval, and citation-backed response generation.
4. **Integrate all three modules** behind a modular FastAPI backend and interactive frontend interface to inspect multimodal outputs in a unified workflow.
5. **Conduct rigorous, reproducible quantitative evaluation** across each module using domain-standard metrics, documenting failure modes, biases, and limitations without overclaiming performance.

---

## 8. Key Features and Project Status

Every feature is tracked strictly against the **actual state of this repository**.

### Status Legend

- **Implemented:** Present, inspected, and verified in this repository.
- **In Progress:** Partially implemented or actively being built.
- **Planned:** Part of the approved project scope; not yet created in code.
- **Not Implemented:** Not started and no placeholder implementation exists.

### Feature Status Tracking Table

| Area | Feature | Status | Repository Evidence / Notes |
| --- | --- | --- | --- |
| Documentation | Project `README.md` and `docs/` technical guides | Implemented | [README.md](./README.md), [docs/](./docs/) |
| Repository | Git repo, `.gitignore`, `.env.example`, `pyproject.toml`, Docker | Implemented | `.gitignore`, `.env.example`, `docker-compose.yml` (`LICENSE` pending) |
| Module 1: X-ray | Image validation & preprocessing (Pillow, NumPy, optional OpenCV CLAHE) | Implemented | `modules/xray/preprocessing/image_processor.py` |
| Module 1: X-ray | DenseNet121 architecture, checkpoint I/O & training pipeline | Implemented | `modules/xray/models/densenet.py`, `modules/xray/training/`, `scripts/train_xray.py` (weights pending) |
| Module 1: X-ray | Grad-CAM explainability heatmap & overlay generator | Implemented | `modules/xray/explainability/gradcam.py` |
| Module 1: X-ray | Evaluation script (Precision, Recall, F1, ROC-AUC, confusion matrix) | Implemented | `modules/xray/evaluation/metrics.py` (dataset run: Evaluation pending) |
| Module 2: Lab Reports | PDF (`PyMuPDF`) and JPG/PNG ingestion | Implemented | `modules/lab_reports/ingestion/document_loader.py` |
| Module 2: Lab Reports | Interchangeable OCR interface (`PaddleOCR` / `EasyOCR` adapters) | Implemented | `modules/lab_reports/ocr/` (optional installs via `requirements-ml.txt`) |
| Module 2: Lab Reports | Regex / NLP parameter, value, unit, and interval extraction | Implemented | `modules/lab_reports/extraction/parser.py` |
| Module 2: Lab Reports | Deterministic Low / Normal / High / Indeterminate flagging | Implemented | `modules/lab_reports/extraction/reference_range.py` |
| Module 2: Lab Reports | Evaluation helpers (CER, WER, field extraction accuracy) | Implemented | `modules/lab_reports/evaluation/metrics.py` (benchmark: Evaluation pending) |
| Module 3: RAG Chatbot | Source registry & ingestion loader with metadata provenance | Implemented | `knowledge_base/sources.json`, `modules/rag_chatbot/ingestion/` (full corpus pending) |
| Module 3: RAG Chatbot | Devanagari-aware chunking & multilingual embeddings interface | Implemented | `modules/rag_chatbot/chunking/`, `modules/rag_chatbot/embeddings/` |
| Module 3: RAG Chatbot | FAISS vector store + cosine retrieval + abstention gate | Implemented | `modules/rag_chatbot/retrieval/faiss_store.py`, `scripts/build_rag_index.py` (index pending) |
| Module 3: RAG Chatbot | Bilingual prompts, configurable LLM providers & citation verifier | Implemented | `modules/rag_chatbot/prompts/`, `modules/rag_chatbot/generation/` |
| Module 3: RAG Chatbot | Retrieval & citation validity evaluation helpers | Implemented | `modules/rag_chatbot/evaluation/metrics.py` (benchmark: Evaluation pending) |
| Platform | FastAPI backend service & 5 versioned REST endpoints | Implemented | `backend/app/main.py`, `backend/app/api/v1/` |
| Platform | React + Vite + TypeScript + Tailwind dashboard (8 pages) | Implemented | `frontend/src/` |
| Experiments | Trained checkpoints & verified benchmark metrics | Not Implemented | Evaluation pending |
| Deployment | Dockerfiles, Nginx reverse proxy & Docker Compose | Implemented | `docker/`, `docker-compose.yml` (cloud deployment pending) |

---

## 9. Three Core AI Modules

> All three modules below are currently **Planned** and are not yet implemented in source code.

### Module 1: Chest X-ray Analysis (`Planned`)

- **Objective:** Multi-label classification of common thoracic abnormalities from frontal chest radiographs with visual explanations.
- **Proposed Architecture:** Pretrained `DenseNet121` backbone (transfer learning) adapted with a multi-label classification head and sigmoid activations.
- **Preprocessing:** Image loading, format normalization, resizing, contrast/intensity preprocessing, and tensor normalization using `OpenCV`, `Pillow`, and `PyTorch` transforms.
- **Explainable AI:** `Grad-CAM` gradient-weighted activation maps overlaid onto input radiographs to highlight regions influencing a predicted label.
- **Planned Evaluation:** Accuracy, Precision, Recall, F1-score, and ROC-AUC (per-label and aggregate) using `Scikit-learn`.
- **Important Caveat:** Grad-CAM heatmaps provide coarse spatial attributions and do not establish causal clinical localization or diagnostic certainty.

### Module 2: Laboratory Report Intelligence (`Planned`)

- **Objective:** Convert unstructured PDF and scanned pathology reports into structured, interpretable clinical test tables.
- **Proposed Pipeline:** PDF/image rendering → optical character recognition (`EasyOCR` / `PaddleOCR`, to be benchmarked empirically) → layout-aware text cleaning → regex and NLP-based extraction of test names, numeric/qualitative values, units, and printed reference intervals → deterministic out-of-range flagging.
- **Unit & Reference Handling:** Must preserve original printed reference ranges whenever available rather than substituting generic defaults, because lab intervals vary by assay, laboratory, age, and biological sex.
- **Planned Evaluation:** Character Error Rate (CER), Word Error Rate (WER), and end-to-end field extraction accuracy across test name, value, unit, reference range, and abnormality flag.

### Module 3: Bilingual Medical RAG Chatbot (`Planned`)

- **Objective:** Answer general medical and report-related questions in **Hindi** and **English** grounded strictly in retrieved authoritative guidance.
- **Proposed Knowledge Sources:** Curated public health and patient education documents from WHO, MedlinePlus, NHS, and ICMR (subject to source licensing and attribution verification).
- **Proposed Pipeline:** Document ingestion → cleaning & metadata tagging → chunking → multilingual dense embeddings (`Sentence Transformers` / `BGE`) → `FAISS` vector index → top-k context retrieval → grounded LLM generation with inline source citations.
- **Planned Evaluation:** Retrieval relevance, answer faithfulness/groundedness, and citation accuracy evaluated separately for English and Hindi query sets.
- **Safety Requirement:** Queries outside retrieved evidence should trigger explicit abstention / uncertainty statements rather than unsupported claims.

---

## 10. System Architecture

The diagram below illustrates the **proposed target architecture** for MediSense AI. Because this repository is currently pre-implementation, every component except documentation is labeled `[Planned]`.

```mermaid
flowchart LR
    User["User Input (X-ray, Lab PDF/Image, Hindi/English Query)"]
    UI["Frontend UI - React or Streamlit [Planned]"]
    API["FastAPI Backend Gateway [Planned]"]

    subgraph Modules["Three Core AI Modules [Planned]"]
        M1["Module 1: Chest X-ray Analysis (DenseNet121 + Grad-CAM)"]
        M2["Module 2: Lab Report Intelligence (OCR + NLP Extraction)"]
        M3["Module 3: Bilingual Medical RAG Chatbot (FAISS + LLM)"]
    end

    Dash["Unified Results Dashboard [Planned]"]

    User --> UI
    UI --> API
    API --> M1
    API --> M2
    API --> M3
    M1 --> Dash
    M2 --> Dash
    M3 --> Dash
    Dash --> UI
```

### Design Principles

- **Modularity:** Each AI pipeline is isolated behind a clean service interface so models, OCR engines, or embedding backbones can be benchmarked and swapped independently.
- **Stateless Prototyping & Data Minimization:** Uploaded radiographs and lab reports should be processed in memory or ephemeral temporary storage and discarded after inference unless explicitly consented in a future controlled study.
- **Traceability:** Every output should carry provenance metadata—predicted probability + heatmap for imaging, raw OCR snippet + extracted interval for lab reports, and document title/source URL for RAG answers.

---

## 11. Detailed Workflow Diagrams

All workflows below represent **proposed pipelines (`[Planned]`)** and will be updated to reflect concrete modules, file paths, and data contracts once implemented.

### A. Overall System Architecture

```mermaid
flowchart TD
    U["User / Clinician / Researcher [External]"]
    FE["Frontend Client - React or Streamlit [Planned]"]
    BE["FastAPI Backend Service [Planned]"]
    R1["X-ray Service Router [Planned]"]
    R2["Lab Report Service Router [Planned]"]
    R3["Medical RAG Service Router [Planned]"]
    M1["Chest X-ray Module [Planned]"]
    M2["Lab Report Module [Planned]"]
    M3["RAG Chatbot Module [Planned]"]
    AGG["Response Aggregator [Planned]"]
    OUT["Unified Results Dashboard [Planned]"]

    U --> FE
    FE --> BE
    BE --> R1
    BE --> R2
    BE --> R3
    R1 --> M1
    R2 --> M2
    R3 --> M3
    M1 --> AGG
    M2 --> AGG
    M3 --> AGG
    AGG --> OUT
    OUT --> FE
```

### B. Chest X-ray Analysis Pipeline

```mermaid
flowchart LR
    IMG["Image Upload (PNG/JPEG/DICOM*) [Planned]"]
    PRE["Preprocessing (OpenCV, Pillow, Resize, Normalize) [Planned]"]
    CNN["DenseNet121 Backbone (Transfer Learning) [Planned]"]
    CLS["Multi-Label Classification (Sigmoid Scores) [Planned]"]
    CAM["Grad-CAM Heatmap Generation [Planned]"]
    RES["Explainable Results (Scores + Overlay) [Planned]"]

    IMG --> PRE
    PRE --> CNN
    CNN --> CLS
    CNN --> CAM
    CLS --> RES
    CAM --> RES
```

> `*` Format support (e.g., PNG/JPEG vs. DICOM) will be confirmed during Module 1 implementation.

### C. Laboratory Report Intelligence Pipeline

```mermaid
flowchart LR
    DOC["PDF / Scanned Image Upload [Planned]"]
    OCR["OCR Engine (EasyOCR / PaddleOCR) [Planned]"]
    EXT["Parameter Extraction (Regex / NLP) [Planned]"]
    REF["Reference Range Comparison [Planned]"]
    STR["Structured Results (Values, Units, Flags) [Planned]"]

    DOC --> OCR
    OCR --> EXT
    EXT --> REF
    REF --> STR
```

### D. Bilingual Medical RAG Pipeline

```mermaid
flowchart LR
    Q["User Query (Hindi / English) [Planned]"]
    EMB["Embedding Model (Sentence Transformers / BGE) [Planned]"]
    IDX["FAISS Vector Retrieval (WHO, MedlinePlus, NHS, ICMR) [Planned]"]
    CTX["Context Selection and Filtering [Planned]"]
    LLM["Grounded LLM Response Generation [Planned]"]
    CIT["Citation-Backed Answer [Planned]"]

    Q --> EMB
    EMB --> IDX
    IDX --> CTX
    CTX --> LLM
    Q --> LLM
    LLM --> CIT
```

---

## 12. Technology Stack

The table below explicitly distinguishes technologies currently present in the repository from technologies **proposed / planned** for implementation.

| Category | Technology | Status in Repository | Intended Role |
| --- | --- | --- | --- |
| Documentation | Markdown, Mermaid | **Implemented** | Technical documentation and workflow diagrams (`README.md`) |
| Programming Language | Python | Proposed / Planned | Core ML, OCR, RAG, and backend implementation |
| Deep Learning | PyTorch | Proposed / Planned | Training, fine-tuning, and inference for imaging models |
| CNN Architecture | DenseNet121 | Proposed / Planned | Transfer-learning backbone for chest X-ray classification |
| Explainable AI | Grad-CAM | Proposed / Planned | Class-discriminative heatmap visualization |
| Image Processing | OpenCV, Pillow | Proposed / Planned | Image decoding, resizing, enhancement, and overlay rendering |
| OCR | EasyOCR, PaddleOCR | Proposed / Planned | Text recognition from scanned and PDF lab reports (to be compared) |
| Information Extraction / NLP | Regex, NLP techniques | Proposed / Planned | Parsing parameter names, values, units, and reference intervals |
| Embeddings | Sentence Transformers, BGE | Proposed / Planned | Dense semantic embeddings for Hindi and English text |
| RAG Framework | LangChain / LlamaIndex | Proposed / Planned | Document loading, chunking, and retrieval orchestration (selection TBD) |
| Vector Database | FAISS | Proposed / Planned | Similarity search index over embedded medical knowledge chunks |
| Backend | FastAPI | Proposed / Planned | Modular REST API server exposing inference pipelines |
| Frontend | React / Streamlit | Proposed / Planned | Interactive user interface and results dashboard (selection TBD) |
| Data Processing | NumPy, Pandas | Proposed / Planned | Tabular preprocessing, array operations, and experiment logging |
| Evaluation | Scikit-learn | Proposed / Planned | Classification metrics (Accuracy, Precision, Recall, F1, ROC-AUC) |
| Version Control | Git and GitHub | **Implemented** | Source control initialized and connected to the GitHub repository |
| Compute / Training | Google Colab / GPU Cloud | Proposed / Planned | GPU-accelerated model training and experimentation |

---

## 13. Repository Directory Structure

### Actual Current Structure

```text
Medisense/
├── backend/
│   ├── app/
│   │   ├── api/v1/              # health, system, xray, laboratory, chatbot routers
│   │   ├── core/                # config, structured logging, exceptions
│   │   ├── middleware/          # request ID, security headers & safe access logging
│   │   ├── schemas/             # Pydantic v2 request/response envelopes
│   │   ├── services/            # Dependency-injected module services & container
│   │   ├── utils/               # Magic-byte, MIME, size validation & temp cleanup
│   │   └── main.py              # FastAPI app factory
│   └── tests/                   # 35 pytest unit & API integration tests
├── frontend/                    # React 18 + Vite + TypeScript + Tailwind CSS app
│   └── src/
│       ├── components/common/   # Reusable clinical UI primitives
│       ├── context/             # SystemStatusContext & SessionActivityContext
│       ├── layouts/             # Responsive sidebar & mobile drawer layout
│       ├── pages/               # 8 pages wired to live backend endpoints
│       ├── services/            # Typed Axios API clients
│       ├── types/               # Shared TypeScript API interfaces
│       ├── utils/               # Formatting & export helpers
│       └── tests/               # Vitest + React Testing Library tests
├── modules/
│   ├── xray/                    # preprocessing, models, explainability, inference, training, evaluation
│   ├── lab_reports/             # ingestion, ocr, extraction, validation, evaluation
│   └── rag_chatbot/             # ingestion, chunking, embeddings, retrieval, prompts, generation, evaluation
├── knowledge_base/              # sources.json registry + git-ignored documents/ & index/
├── data/                        # Git-ignored local dataset root + README
├── models/                      # Git-ignored model checkpoint root + README
├── scripts/                     # train_xray.py & build_rag_index.py CLIs
├── docker/                      # Dockerfile.backend, Dockerfile.frontend, nginx.conf
├── docs/                        # ARCHITECTURE.md, API.md, MODULES.md, DEPLOYMENT.md, DEVELOPMENT_PROGRESS.md
├── .env.example
├── .gitignore
├── docker-compose.yml
├── pyproject.toml               # Ruff & pytest configuration
├── requirements.txt             # Core API, parsing & test dependencies
├── requirements-ml.txt          # Optional heavy PyTorch, OCR, SBERT & FAISS deps
└── README.md
```

---

## 14. Installation and Setup Instructions

### 1. Clone and Create Python Virtual Environment

```bash
git clone https://github.com/Anubhavspeaks01/MediSense-AI-A-Multimodal-AI-Based-Clinical-Decision-Support-System.git
cd MediSense-AI-A-Multimodal-AI-Based-Clinical-Decision-Support-System

python3.13 -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows (PowerShell/CMD)

pip install -r requirements.txt
# Optional for trained weights, image OCR, multilingual embeddings & FAISS:
# pip install -r requirements-ml.txt
```

### 2. Install Frontend Dependencies

```bash
cd frontend
npm install
cd ..
```

### 3. Configure Environment

```bash
cp .env.example .env
```

---

## 15. Environment Configuration

No `.env` or `.env.example` file currently exists in the repository.

**Security rules:**
- Never commit API keys, model tokens, cloud credentials, or `.env` files to GitHub.
- Commit only a sanitized `.env.example` template with empty placeholder values.

Illustrative placeholder template (`Planned — Not Yet Used by Any Code`):

```env
# Application
APP_ENV=development
LOG_LEVEL=INFO

# Model / Vector Index Paths (placeholders)
XRAY_MODEL_CHECKPOINT_PATH=
FAISS_INDEX_PATH=
EMBEDDING_MODEL_NAME=

# LLM Provider Configuration (if using an external or hosted LLM API)
LLM_PROVIDER=
LLM_MODEL_NAME=
LLM_API_KEY=

# Optional Privacy / Ephemeral Upload Controls
MAX_UPLOAD_SIZE_MB=
```

---

## 16. Running the Application

### Backend API (FastAPI)

```bash
source .venv/bin/activate
uvicorn backend.app.main:app --reload --port 8000
```

Swagger UI: `http://localhost:8000/docs`

### Frontend Dashboard (Vite + React)

```bash
cd frontend
npm run dev
```

Application URL: `http://localhost:5173` (proxies `/api/*` to `http://localhost:8000`).

### Docker Compose

```bash
docker compose up --build
```

See [docs/DEPLOYMENT.md](./docs/DEPLOYMENT.md) for container configuration and optional ML dependency installation.

---

## 17. API Documentation

**Currently Implemented Endpoints:** `5` (all under `/api/v1`)

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/v1/health` | Service liveness check |
| `GET` | `/api/v1/system/status` | Module readiness, installed dependencies, missing prerequisites & upload limits |
| `POST` | `/api/v1/xray/analyze` | Validate/preprocess PNG or JPEG radiograph; run DenseNet121 + Grad-CAM when configured |
| `POST` | `/api/v1/laboratory/analyze` | Extract structured parameters from digital PDF (PyMuPDF) or scanned PDF/image (OCR) |
| `POST` | `/api/v1/chatbot/query` | Submit English or Hindi medical query for grounded RAG retrieval and citation-backed response |

Full details and error envelope format: [docs/API.md](./docs/API.md).

---

## 18. Dataset Sources and Preparation

> **Dataset Status:** No datasets are currently downloaded, stored, preprocessed, or referenced in code within this repository. No experimental dataset sizes are claimed here.

Candidate publicly available research datasets under consideration for evaluation (subject to license compliance, institutional approval, and data access terms):

| Module | Candidate Source | Status | Key Preparation & Governance Notes |
| --- | --- | --- | --- |
| Module 1: Chest X-ray | **NIH ChestX-ray14** (Wang et al., 2017) | Candidate / Planned | Weakly supervised labels mined from radiology reports; requires patient-level train/val/test split to prevent leakage and careful acknowledgement of label noise. |
| Module 1: Chest X-ray | **CheXpert** (Irvin et al., 2019) | Candidate / Planned | Requires registration/data-use agreement; includes uncertainty labels requiring explicit handling strategy (e.g., ignore, zeros, ones, or multi-class). |
| Module 2: Lab Reports | Publicly licensed OCR benchmarks / synthetic or properly de-identified lab report templates | Candidate / Planned | Avoid using identifiable patient reports. Any real-world sample collection requires formal ethics review, explicit consent, and rigorous de-identification. |
| Module 3: RAG Chatbot | Curated medical reference documents (see Section 19) | Candidate / Planned | Track source URL, retrieval date, language (`en` / `hi`), licensing terms, and document version hash for reproducibility. |

**Planned data hygiene practices:**
- Patient-level splitting (zero patient overlap across train/validation/test sets).
- Do not commit raw medical images or patient reports to Git.
- Record dataset version, preprocessing parameters, class distribution, and random seeds in a reproducible data manifest.

---

## 19. Medical Knowledge Base

> **Knowledge Base Status:** No documents have been ingested, chunked, or indexed yet.

The proposed bilingual medical knowledge base intends to draw from established, authoritative public health and clinical education organizations:

| Source Organization | Target Coverage | Language Considerations | Ingestion Status |
| --- | --- | --- | --- |
| **World Health Organization (WHO)** | Global disease factsheets, prevention guidance, public health advisories | English (and Hindi publications where available) | Planned |
| **MedlinePlus** | Patient-friendly summaries of conditions, lab tests, and symptoms | English (translation/alignment strategy TBD if needed) | Planned |
| **NHS (National Health Service)** | Structured condition overviews, diagnostic test explanations, when-to-seek-care guidance | English (license/attribution verification required) | Planned |
| **Indian Council of Medical Research (ICMR)** | India-relevant clinical guidelines and public health publications | English / Hindi where officially published | Planned |

**Planned curation controls:**
- Verify redistribution, caching, and citation terms for each source before ingestion.
- Preserve chunk-level metadata: `source_org`, `document_title`, `url`, `language`, `publication_or_access_date`, and `section_heading`.
- Never treat an LLM-translated passage as equivalent to an official translated guideline without flagging it as machine-translated or verifying terminology with bilingual review.

---

## 20. Model Training Instructions

> **Training Status:** Model training scripts and notebooks are **not yet implemented**.

When Module 1 training code is added (targeting Google Colab / GPU Cloud), this section will be updated with exact commands and hyperparameters covering:

1. Environment setup and verified PyTorch / CUDA versions.
2. Dataset download and patient-level train/validation/test split generation.
3. DenseNet121 transfer-learning configuration (frozen vs. unfrozen stages, loss function such as `BCEWithLogitsLoss`, class imbalance weighting, optimizer, learning-rate schedule, batch size, epochs, early stopping).
4. Data augmentation strategy (ensuring clinically valid transforms, e.g., avoiding inappropriate flips where orientation matters).
5. Random seed fixing and deterministic logging.
6. Checkpoint saving, best-model selection criterion, and experiment tracking.

---

## 21. Evaluation Metrics and Methodology

The following methodology defines **how** each module is planned to be evaluated once implemented.

### Module 1: Chest X-ray Analysis (`Planned Methodology`)

- **Metrics:** Per-label and macro/micro-averaged **ROC-AUC**, **Precision**, **Recall**, **F1-score**, and **Accuracy** (reporting threshold selection explicitly, noting that raw accuracy can be misleading under severe class imbalance).
- **Explainability Review:** Qualitative inspection of **Grad-CAM** overlays on representative true positives, false positives, and false negatives to check for shortcut learning (e.g., medical devices, borders, text markers).
- **Robustness & Splits:** Patient-disjoint evaluation splits; optional external-dataset generalization test if two datasets are prepared.

### Module 2: Laboratory Report Intelligence (`Planned Methodology`)

- **OCR Metrics:**
  - **Character Error Rate (CER):** edit distance normalized by total reference characters.
  - **Word Error Rate (WER):** word-level edit distance normalized by total reference words.
- **Extraction Metrics:** Field-level **Extraction Accuracy** (exact/normalized match) across:
  - Test/parameter name
  - Numeric or qualitative value
  - Measurement unit
  - Printed reference interval
  - Out-of-range status classification (Low / Normal / High / Indeterminate)
- **Comparative Study:** Planned comparison between **EasyOCR** and **PaddleOCR** on clean PDFs vs. noisy/skewed scans.

### Module 3: Bilingual Medical RAG Chatbot (`Planned Methodology`)

- **Retrieval Relevance:** Human-annotated or benchmark-derived relevance metrics (e.g., Precision@k, Recall@k, MRR) measuring whether top-k FAISS chunks contain supporting evidence.
- **Faithfulness / Groundedness:** Extent to which generated claims are directly supported by retrieved context (adapted from automated frameworks such as RAGAS, cross-checked with manual review).
- **Citation Accuracy:** Fraction of factual claims linked to citations that genuinely support the stated claim.
- **Language Stratification:** Report **English** and **Hindi** evaluation results separately to expose cross-lingual retrieval or generation gaps.

---

## 22. Experimental Results

No experiments have been executed yet. All metrics below are marked honestly as **Evaluation pending**.

### Module 1: Chest X-ray Analysis (DenseNet121 + Grad-CAM)

| Dataset Split | Accuracy | Precision | Recall | F1-Score | ROC-AUC (Macro) | Grad-CAM Review |
| --- | --- | --- | --- | --- | --- | --- |
| Validation | Evaluation pending | Evaluation pending | Evaluation pending | Evaluation pending | Evaluation pending | Evaluation pending |
| Test | Evaluation pending | Evaluation pending | Evaluation pending | Evaluation pending | Evaluation pending | Evaluation pending |

### Module 2: Laboratory Report Intelligence (OCR + Extraction)

| OCR Engine | Document Condition | CER | WER | Parameter Extraction Accuracy | Out-of-Range Flag Accuracy |
| --- | --- | --- | --- | --- | --- |
| EasyOCR | Clean PDF / Scanned | Evaluation pending | Evaluation pending | Evaluation pending | Evaluation pending |
| PaddleOCR | Clean PDF / Scanned | Evaluation pending | Evaluation pending | Evaluation pending | Evaluation pending |

### Module 3: Bilingual Medical RAG Chatbot

| Query Language | Embedding Model | Retrieval Relevance | Faithfulness | Citation Accuracy |
| --- | --- | --- | --- | --- |
| English | Sentence Transformers / BGE (TBD) | Evaluation pending | Evaluation pending | Evaluation pending |
| Hindi | Sentence Transformers / BGE (TBD) | Evaluation pending | Evaluation pending | Evaluation pending |

---

## 23. Screenshots and Demo

> **Status:** No screenshots, UI mockups, Grad-CAM outputs, or demo recordings are currently available.

Once prototypes are built and verified, assets will be placed in `docs/assets/` and embedded here:

- `[Placeholder]` Unified Dashboard Interface (`docs/assets/dashboard.png`)
- `[Placeholder]` Chest X-ray Prediction + Grad-CAM Heatmap (`docs/assets/xray-gradcam.png`)
- `[Placeholder]` Lab Report Structured Extraction & Out-of-Range Highlighting (`docs/assets/lab-report-ui.png`)
- `[Placeholder]` Bilingual (Hindi / English) RAG Chatbot with Citations (`docs/assets/rag-chatbot-ui.png`)
- `[Placeholder]` End-to-End Demo Video / GIF Link

---

## 24. Research Background and Related Work

MediSense AI builds upon established foundations across medical computer vision, document OCR, and retrieval-augmented NLP:

1. **Automated Chest Radiography:** Large-scale datasets such as **ChestX-ray8 / ChestX-ray14** (Wang et al., 2017) and **CheXpert** (Irvin et al., 2019) catalyzed deep learning research for thoracic pathology detection. **CheXNet** (Rajpurkar et al., 2017) demonstrated the effectiveness of **DenseNet121** (Huang et al., 2017) for chest radiograph classification. However, performance remains sensitive to weak label noise, dataset shift, and spurious correlations.
2. **Explainable Medical Imaging:** **Grad-CAM** (Selvaraju et al., 2017) provides gradient-based visual attributions without modifying CNN architectures. While widely used for qualitative debugging and human-AI collaboration, heatmaps alone do not guarantee clinical validity or calibrated localization.
3. **Document OCR & Clinical Extraction:** Lightweight neural OCR toolkits such as **PP-OCR / PaddleOCR** (Du et al., 2020) and EasyOCR enable text extraction from scanned documents. Clinical laboratory reports remain challenging due to dense tabular layouts, inconsistent abbreviations, decimal/unit OCR errors, and varied reference interval notations.
4. **Retrieval-Augmented Generation & Multilingual Embeddings:** **RAG** (Lewis et al., 2020) mitigates parametric hallucination by grounding generation in non-parametric vector retrieval powered by dense embeddings such as **Sentence-BERT** (Reimers & Gurevych, 2019), **BGE / C-Pack** (Xiao et al., 2023), and multilingual **BGE M3-Embedding** (Chen et al., 2024), indexed efficiently with **FAISS** (Johnson et al., 2017). Automated evaluation frameworks such as **RAGAS** (Es et al., 2023) provide structured proxies for retrieval relevance and faithfulness.

### Research Gap & Caution Against Overclaiming

While each individual component is well-established, integrating multimodal evidence alongside Hindi–English citation-backed retrieval raises practical systems and evaluation challenges—especially around error propagation from OCR into RAG, cross-lingual retrieval fidelity, and safe abstention. **MediSense AI does not claim established research novelty prior to completing implementation, comparative baselines, and reproducible experiments.**

---

## 25. Privacy and Ethical Considerations

- **Data Minimization & De-identification:** Never commit or upload personally identifiable information (PII) or protected health information (PHI). Remove patient names, IDs, dates of birth, hospital numbers, and contact details before processing or testing.
- **Consent & Governance:** Any future use of real-world clinical reports or radiographs beyond licensed public benchmarks must follow institutional ethics approval and obtain informed consent.
- **Regulatory Awareness (India):** The project is designed with awareness of India's **Digital Personal Data Protection (DPDP) Act, 2023**, particularly principles of purpose limitation, explicit consent, security safeguards, and minimal retention of digital personal data.
- **Algorithmic Bias & Generalization:** Public chest X-ray datasets reflect specific hospital populations and acquisition devices; models trained on them may not generalize equally across age, sex, ethnicity, or Indian clinical equipment.
- **Language Equity:** Medical advice generated in Hindi should be evaluated for terminology accuracy, clarity, and safety rather than assuming English performance transfers automatically.
- **Human-in-the-Loop:** Outputs are intended to assist human understanding and academic review—never autonomous clinical action.

---

## 26. Medical Safety Disclaimer

> [!CAUTION]
> **MediSense AI is an academic B.Tech final-year capstone research prototype developed strictly for educational and research purposes.**
>
> - It is **NOT** a certified, approved, or cleared medical device under CDSCO, FDA, CE, or any other regulatory authority.
> - It must **NOT** be used for clinical diagnosis, prognosis, triage, treatment selection, or emergency decision-making.
> - Model predictions, Grad-CAM heatmaps, OCR extractions, reference-range flags, and RAG chatbot responses may be incomplete, inaccurate, or misleading.
> - Always consult a qualified, licensed healthcare professional regarding any medical condition, imaging study, or laboratory report.

---

## 27. Future Development Roadmap

| Phase | Milestone | Key Deliverables | Status |
| --- | --- | --- | --- |
| **Phase 0** | Foundation & Governance | Initialize Git repo, add `.gitignore` and `LICENSE`, finalize `README.md`, confirm dataset access & team task split | In Progress (README created) |
| **Phase 1** | Data Curation & Baselines | Prepare patient-disjoint X-ray splits, assemble de-identified/synthetic lab report test set, ingest initial English/Hindi guideline corpus | Planned |
| **Phase 2** | Core Module Prototypes | Implement DenseNet121 + Grad-CAM baseline, benchmark EasyOCR vs. PaddleOCR + extractor, build FAISS + RAG prototype | Planned |
| **Phase 3** | Integration & UI | Build FastAPI backend with validated schemas, develop React or Streamlit unified dashboard, add safe abstention and disclaimers | Planned |
| **Phase 4** | Quantitative Evaluation | Complete all Module 1–3 benchmarks, error analysis, Hindi vs. English ablation, latency profiling, populate Section 22 | Planned |
| **Phase 5** | Paper, Demo & Defense | Capture verified screenshots/demos, write final capstone thesis / draft research paper, finalize reproducibility documentation | Planned |

---

## 28. Team Members and Contributions

**Academic Program:** B.Tech — Computer Science & Engineering (Artificial Intelligence & Machine Learning), Academic Year 2026–27
**Institution:** KIET Group of Institutions, Ghaziabad, Uttar Pradesh, India

| Team Member | Role / Primary Focus | Verified Repository Contributions |
| --- | --- | --- |
| **Anubhav Singh** | TBD (to be assigned in Phase 0) | Pending implementation |
| **Ashok Gangwar** | TBD (to be assigned in Phase 0) | Pending implementation |
| **Amit Kumar Verma** | TBD (to be assigned in Phase 0) | Pending implementation |

> Contributions will be updated with concrete module ownership and commit/PR references once development begins.

---

## 29. Faculty Supervisor

**Dr. Akansha Chaudhary**
Faculty Supervisor — Department of Computer Science & Engineering (Artificial Intelligence & Machine Learning)
KIET Group of Institutions, Ghaziabad, Uttar Pradesh, India

---

## 30. How to Contribute

Contributions from project team members (and collaborators, once public) should follow these engineering standards:

1. **Branching:** Create descriptive feature branches from `main` (e.g., `feat/xray-densenet-baseline`, `feat/lab-ocr-benchmark`, `docs/api-spec`).
2. **Data & Secret Hygiene:** Never commit raw datasets, model checkpoints, `.env` files, API keys, or identifiable patient documents.
3. **Reproducibility:** Record configuration values, dataset versions, random seeds, and exact commands alongside any experimental result.
4. **Honest Reporting:** Do not update result tables or status badges without reproducible scripts/logs attached to the pull request.
5. **Documentation & Tests:** Update `README.md` (status table, commands, API docs, results) and add automated unit tests alongside each module PR.
6. **Pull Requests:** Summarize changes clearly, link related issues, and request review from at least one teammate before merging.

---

## 31. References and Research Papers

1. Huang, G., Liu, Z., van der Maaten, L., & Weinberger, K. Q. (2017). *Densely Connected Convolutional Networks*. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR). [arXiv:1608.06993](https://arxiv.org/abs/1608.06993)
2. Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., & Batra, D. (2017). *Grad-CAM: Visual Explanations from Deep Networks via Gradient-based Localization*. Proceedings of the IEEE International Conference on Computer Vision (ICCV), pp. 618–626. [arXiv:1610.02391](https://arxiv.org/abs/1610.02391)
3. Wang, X., Peng, Y., Lu, L., Lu, Z., Bagheri, M., & Summers, R. M. (2017). *ChestX-ray8: Hospital-scale Chest X-ray Database and Benchmarks on Weakly-Supervised Classification and Localization of Common Thorax Diseases*. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR). [arXiv:1705.02315](https://arxiv.org/abs/1705.02315)
4. Rajpurkar, P., Irvin, J., Zhu, K., Yang, B., Mehta, H., Duan, T., Ding, D., Bagul, A., Langlotz, C., Shpanskaya, K., Lungren, M. P., & Ng, A. Y. (2017). *CheXNet: Radiologist-Level Pneumonia Detection on Chest X-Rays with Deep Learning*. [arXiv:1711.05225](https://arxiv.org/abs/1711.05225)
5. Irvin, J., Rajpurkar, P., Ko, M., Yu, Y., Ciurea-Ilcus, S., Chute, C., Marklund, H., Haghgoo, B., Ball, R., Shpanskaya, K., Seekins, J., Mong, D. A., Halabi, S. S., Sandberg, J. K., Jones, R., Larson, D. B., Langlotz, C. P., Patel, B. N., Lungren, M. P., & Ng, A. Y. (2019). *CheXpert: A Large Chest Radiograph Dataset with Uncertainty Labels and Expert Comparison*. [arXiv:1901.07031](https://arxiv.org/abs/1901.07031)
6. Du, Y., Li, C., Guo, R., Yin, X., Liu, W., Zhou, J., Bai, Y., Yu, Z., Yang, Y., Dang, Q., & Wang, H. (2020). *PP-OCR: A Practical Ultra Lightweight OCR System*. [arXiv:2009.09941](https://arxiv.org/abs/2009.09941)
7. Johnson, J., Douze, M., & Jégou, H. (2017). *Billion-scale similarity search with GPUs*. [arXiv:1702.08734](https://arxiv.org/abs/1702.08734)
8. Reimers, N., & Gurevych, I. (2019). *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks*. [arXiv:1908.10084](https://arxiv.org/abs/1908.10084)
9. Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. Advances in Neural Information Processing Systems (NeurIPS), 33. [arXiv:2005.11401](https://arxiv.org/abs/2005.11401)
10. Xiao, S., Liu, Z., Zhang, P., & Muennighoff, N. (2023). *C-Pack: Packed Resources For General Chinese Embeddings*. [arXiv:2309.07597](https://arxiv.org/abs/2309.07597)
11. Chen, J., Xiao, S., Zhang, P., Luo, K., Lian, D., & Liu, Z. (2024). *BGE M3-Embedding: Multi-Linguality, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation*. [arXiv:2402.03216](https://arxiv.org/abs/2402.03216)
12. Es, S., James, J., Espinosa-Anke, L., & Schockaert, S. (2023). *Ragas: Automated Evaluation of Retrieval Augmented Generation*. [arXiv:2309.15217](https://arxiv.org/abs/2309.15217)
13. Ministry of Electronics and Information Technology (MeitY), Government of India. *The Digital Personal Data Protection Act, 2023*. [Official MeitY Portal](https://www.meity.gov.in/)

---

## 32. License

**No `LICENSE` file currently exists in this repository.**

Until an explicit license is chosen and committed by the project authors and approved under KIET Group of Institutions capstone policies, default copyright restrictions apply—meaning no permission is granted for redistribution or reuse beyond what is permitted by applicable law.

> Note for maintainers: Before publishing publicly, select an appropriate open-source license (e.g., `MIT` or `Apache-2.0`) if compatible with institutional policy, and ensure full compliance with the licenses of any third-party datasets, pretrained model weights, and knowledge-base sources.
