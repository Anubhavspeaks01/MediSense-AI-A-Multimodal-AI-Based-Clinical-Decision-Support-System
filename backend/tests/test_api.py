"""Integration tests for FastAPI routes, file validation, and error envelopes."""

from __future__ import annotations

import io

import fitz
import numpy as np
import pytest
from backend.app.core.config import Settings
from backend.app.main import create_app
from fastapi.testclient import TestClient
from PIL import Image


@pytest.fixture()
def client() -> TestClient:
    settings = Settings(
        app_env="test",
        xray_model_checkpoint_path="",
        lab_ocr_engine="pymupdf_only",
        rag_faiss_index_dir="tmp/nonexistent_test_rag_index",
        llm_provider="none",
        max_upload_size_mb=1,
    )
    app = create_app(settings)
    with TestClient(app) as test_client:
        yield test_client


def _make_png(width: int = 128, height: int = 128) -> bytes:
    arr = np.full((height, width), 128, dtype=np.uint8)
    buf = io.BytesIO()
    Image.fromarray(arr, mode="L").save(buf, format="PNG")
    return buf.getvalue()


def _make_pdf(lines: list[str]) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    y = 72
    for line in lines:
        page.insert_text((50, y), line, fontsize=11)
        y += 20
    data = doc.tobytes()
    doc.close()
    return data


def test_health_and_security_headers(client: TestClient) -> None:
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
    assert "x-request-id" in resp.headers
    assert resp.headers["x-content-type-options"] == "nosniff"
    assert resp.headers["x-frame-options"] == "DENY"


def test_system_status_reports_honest_availability(client: TestClient) -> None:
    resp = client.get("/api/v1/system/status")
    assert resp.status_code == 200
    body = resp.json()
    assert set(body["modules"].keys()) == {"xray", "laboratory", "chatbot"}
    assert body["modules"]["xray"]["status"] == "not_configured"
    assert body["modules"]["chatbot"]["status"] == "not_configured"
    assert "disclaimer" in body


def test_xray_valid_png_returns_model_not_configured(client: TestClient) -> None:
    resp = client.post(
        "/api/v1/xray/analyze",
        files={"file": ("sample.png", _make_png(), "image/png")},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "model_not_configured"
    assert body["model_configured"] is False
    assert body["predictions"] == []
    assert body["image_metadata"]["format"] == "PNG"


def test_xray_rejects_bad_extension_and_magic_bytes(client: TestClient) -> None:
    bad_ext = client.post(
        "/api/v1/xray/analyze",
        files={"file": ("report.pdf", _make_pdf(["test"]), "application/pdf")},
    )
    assert bad_ext.status_code == 415
    assert bad_ext.json()["error"]["code"] == "unsupported_media_type"

    spoofed = client.post(
        "/api/v1/xray/analyze",
        files={"file": ("fake.png", b"not-a-real-png", "image/png")},
    )
    assert spoofed.status_code == 415


def test_xray_rejects_oversized_file(client: TestClient) -> None:
    huge = b"\x89PNG\r\n\x1a\n" + (b"\x00" * (1024 * 1024 + 100))
    resp = client.post(
        "/api/v1/xray/analyze",
        files={"file": ("big.png", huge, "image/png")},
    )
    assert resp.status_code == 413
    assert resp.json()["error"]["code"] == "file_too_large"


def test_laboratory_digital_pdf_extracts_parameters(client: TestClient) -> None:
    pdf_bytes = _make_pdf(
        [
            "Hemoglobin   12.5 g/dL   13.0 - 17.0",
            "Fasting Glucose   95.0 mg/dL   70 - 100",
            "Cholesterol   230 mg/dL   < 200",
        ]
    )
    resp = client.post(
        "/api/v1/laboratory/analyze",
        files={"file": ("lab_report.pdf", pdf_bytes, "application/pdf")},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "completed"
    assert body["extraction_method"] == "pymupdf_embedded_text"
    assert body["summary"]["total"] == 3
    assert body["summary"]["low"] == 1
    assert body["summary"]["normal"] == 1
    assert body["summary"]["high"] == 1


def test_laboratory_image_without_ocr_returns_honest_state(client: TestClient) -> None:
    resp = client.post(
        "/api/v1/laboratory/analyze",
        files={"file": ("scan.png", _make_png(), "image/png")},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ocr_not_configured"
    assert body["parameters"] == []


def test_chatbot_not_configured_english_and_hindi(client: TestClient) -> None:
    en = client.post(
        "/api/v1/chatbot/query",
        json={"query": "What is hemoglobin?", "language": "auto"},
    )
    assert en.status_code == 200
    assert en.json()["status"] == "not_configured"
    assert en.json()["detected_language"] == "en"
    assert en.json()["abstained"] is True

    hi = client.post(
        "/api/v1/chatbot/query",
        json={"query": "हीमोग्लोबिन क्या होता है?", "language": "auto"},
    )
    assert hi.status_code == 200
    assert hi.json()["detected_language"] == "hi"
    assert hi.json()["status"] == "not_configured"


def test_chatbot_validation_error_uses_consistent_envelope(client: TestClient) -> None:
    resp = client.post("/api/v1/chatbot/query", json={"query": "a"})
    assert resp.status_code == 422
    assert resp.json()["error"]["code"] == "validation_error"
    assert "request_id" in resp.json()
