# MediSense AI — Module Guide

## Module 1: Chest X-ray Analysis (`modules/xray/`)

- **Input validation & preprocessing:** PNG/JPEG only, EXIF orientation normalization, dimension bounds (`64–4096 px`), RGB conversion, bilinear resize, ImageNet normalization. Optional CLAHE if OpenCV is installed.
- **Expected checkpoint format (`models/<name>.pt`):** Saved via `modules.xray.models.densenet.save_checkpoint` containing:
  - `state_dict` — DenseNet121 weights matching `num_classes`
  - `class_names` — list of label strings
  - `thresholds` — optional per-class decision thresholds (defaults to `0.5`)
- **Training CLI:**
  ```bash
  python scripts/train_xray.py --csv data/xray/Data_Entry_2017.csv --images-dir data/xray/images --epochs 15
  ```
- **Caveat:** Grad-CAM heatmaps are coarse spatial attributions for interpretability only—not clinical localization proof.

## Module 2: Laboratory Report Intelligence (`modules/lab_reports/`)

- **Digital PDFs:** Extracted immediately using PyMuPDF (`fitz`).
- **Scanned PDFs & JPG/PNG images:** Require PaddleOCR (primary) or EasyOCR (benchmark) from `requirements-ml.txt`.
- **Extraction invariants:** Preserves original units and printed reference intervals verbatim; never substitutes hardcoded universal reference ranges; flags `low`, `normal`, `high`, or `indeterminate`.
- **Evaluation helpers:** `character_error_rate`, `word_error_rate`, `field_extraction_accuracy`.

## Module 3: Bilingual Medical RAG Chatbot (`modules/rag_chatbot/`)

- **Language detection:** Uses Devanagari Unicode ratio to distinguish Hindi (`hi`) from English (`en`).
- **Knowledge ingestion:** Place licensed WHO, MedlinePlus, NHS, or ICMR `.md`/`.txt`/`.json` files under `knowledge_base/documents/` with frontmatter metadata (`source_org`, `title`, `url`, `language`, `section`), then run:
  ```bash
  python scripts/build_rag_index.py --model BAAI/bge-m3
  ```
- **Grounding & safety:** Strips hallucinated bracket citations (`[N]`) outside retrieved passage IDs, explicitly abstains when top similarity falls below `RAG_MIN_SIMILARITY_SCORE`, and separates system/user prompts in `prompts/medical_qa.py`.
- **Supported LLM providers:** `none` (retrieval-only), `openai_compatible`, `gemini`, `ollama`.
