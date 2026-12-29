"""Thin service wrapper orchestrating Module 2 (Laboratory Report Intelligence)."""

from __future__ import annotations

from modules.lab_reports.extraction.parser import parse_lab_report_text
from modules.lab_reports.ingestion.document_loader import DocumentLoadError, load_lab_document
from modules.lab_reports.ocr.factory import available_ocr_engines, select_ocr_engine
from modules.lab_reports.validation.validator import validate_extracted_parameters

from backend.app.core.config import Settings
from backend.app.core.exceptions import FileValidationError
from backend.app.schemas.common import MEDICAL_DISCLAIMER
from backend.app.schemas.laboratory import (
    LabAnalysisResponse,
    LabParameterResult,
    LabSummaryCounts,
)
from backend.app.schemas.system import ModuleStatus


class LaboratoryService:
    """Stateless laboratory report processing pipeline."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def get_status(self) -> ModuleStatus:
        caps = available_ocr_engines(self._settings.lab_ocr_language_list)
        has_image_ocr = caps["paddleocr"] or caps["easyocr"]
        missing: list[str] = []
        if not has_image_ocr:
            missing.append(
                "Neither PaddleOCR nor EasyOCR is installed; digital PDFs still work via PyMuPDF, "
                "but scanned PDFs and JPG/PNG reports require `pip install -r requirements-ml.txt`."
            )

        status = "ready" if has_image_ocr else "partial"
        summary = (
            "Digital PDF text extraction and image OCR engine available."
            if has_image_ocr
            else (
                "Digital PDF extraction and parameter parser ready; "
                "image OCR engines not installed."
            )
        )
        return ModuleStatus(
            name="Laboratory Report Intelligence",
            status=status,  # type: ignore[arg-type]
            summary=summary,
            capabilities=caps | {"parameter_extraction_and_range_check": True},
            missing_requirements=missing,
        )

    def analyze_document(
        self,
        raw_bytes: bytes,
        detected_kind: str,
        *,
        ocr_engine_override: str | None = None,
    ) -> LabAnalysisResponse:
        engine_pref = (ocr_engine_override or self._settings.lab_ocr_engine).lower().strip()
        languages = self._settings.lab_ocr_language_list

        try:
            # Avoid rasterizing PDF pages unless we may actually need OCR.
            ocr_engine = select_ocr_engine(engine_pref, languages=languages)
            doc = load_lab_document(
                raw_bytes,
                detected_kind,
                max_pages=self._settings.max_pdf_pages,
                render_pdf_pages=(ocr_engine is not None),
            )
        except DocumentLoadError as exc:
            raise FileValidationError(str(exc)) from exc

        extracted_text = doc.embedded_text
        extraction_method = "pymupdf_embedded_text"
        line_confidences: dict[str, float] | None = None
        warnings: list[str] = []

        # Run OCR for images or scanned PDFs with little/no embedded text.
        if detected_kind in {"png", "jpeg"} or len(extracted_text.strip()) < 20:
            if ocr_engine is None:
                return LabAnalysisResponse(
                    status="ocr_not_configured",
                    message=(
                        "Document validated successfully, but no image OCR engine "
                        f"('{engine_pref}') is installed to read scanned images or image-based "
                        "PDFs. "
                        "Digital text-based PDFs are supported immediately via PyMuPDF."
                    ),
                    document_format=doc.document_format,
                    page_count=doc.page_count,
                    extraction_method="none",
                    ocr_engine_requested=engine_pref,
                    ocr_text="",
                    parameters=[],
                    summary=LabSummaryCounts(total=0, low=0, normal=0, high=0, indeterminate=0),
                    setup_instructions=[
                        "1. Install OCR dependencies: pip install -r requirements-ml.txt",
                        "2. Optionally set LAB_OCR_ENGINE=paddleocr or easyocr in .env",
                        "3. Or upload a digital (text-selectable) PDF laboratory report.",
                    ],
                    disclaimer=MEDICAL_DISCLAIMER,
                )

            ocr_result = ocr_engine.extract_text(doc.page_images)
            extracted_text = ocr_result.full_text
            extraction_method = ocr_result.engine_name
            line_confidences = {
                line.text: line.confidence
                for line in ocr_result.lines
                if line.confidence is not None
            }

        if not extracted_text.strip():
            return LabAnalysisResponse(
                status="no_text_extracted",
                message="No readable text could be extracted from the uploaded document.",
                document_format=doc.document_format,
                page_count=doc.page_count,
                extraction_method=extraction_method,
                ocr_engine_requested=engine_pref,
                ocr_text="",
                parameters=[],
                summary=LabSummaryCounts(total=0, low=0, normal=0, high=0, indeterminate=0),
                warnings=["Ensure the scan is legible, upright, and sufficiently high resolution."],
                disclaimer=MEDICAL_DISCLAIMER,
            )

        raw_rows = parse_lab_report_text(extracted_text, line_confidences=line_confidences)
        validated_rows, val_warnings = validate_extracted_parameters(raw_rows)
        warnings.extend(val_warnings)

        summary = LabSummaryCounts(
            total=len(validated_rows),
            low=sum(1 for row in validated_rows if row.status == "low"),
            normal=sum(1 for row in validated_rows if row.status == "normal"),
            high=sum(1 for row in validated_rows if row.status == "high"),
            indeterminate=sum(1 for row in validated_rows if row.status == "indeterminate"),
        )

        return LabAnalysisResponse(
            status="completed",
            message=(
                f"Extracted {summary.total} structured laboratory parameter(s) using "
                f"{extraction_method}. Verify every reading against the original report."
            ),
            document_format=doc.document_format,
            page_count=doc.page_count,
            extraction_method=extraction_method,
            ocr_engine_requested=engine_pref,
            ocr_text=extracted_text,
            parameters=[
                LabParameterResult(
                    test_name=row.test_name,
                    measured_value=row.measured_value,
                    numeric_value=row.numeric_value,
                    unit=row.unit,
                    reference_range_raw=row.reference_range_raw,
                    reference_low=row.reference_low,
                    reference_high=row.reference_high,
                    status=row.status,
                    status_explanation=row.status_explanation,
                    confidence=row.confidence,
                    raw_line=row.raw_line,
                    warnings=row.warnings,
                )
                for row in validated_rows
            ],
            summary=summary,
            warnings=warnings,
            disclaimer=MEDICAL_DISCLAIMER,
        )
