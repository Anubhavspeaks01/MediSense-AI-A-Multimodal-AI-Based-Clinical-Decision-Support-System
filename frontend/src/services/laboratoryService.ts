import { apiClient } from './api';
import type { LabAnalysisResponse } from '../types/api';

export type OcrEngineOption = 'auto' | 'paddleocr' | 'easyocr' | 'pymupdf_only';

export async function analyzeLaboratoryReport(
  file: File,
  ocrEngine: OcrEngineOption = 'auto',
): Promise<LabAnalysisResponse> {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('ocr_engine', ocrEngine);
  const { data } = await apiClient.post<LabAnalysisResponse>(
    '/api/v1/laboratory/analyze',
    formData,
  );
  return data;
}
