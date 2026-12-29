import { apiClient } from './api';
import type { XrayAnalysisResponse } from '../types/api';

export async function analyzeXrayImage(file: File): Promise<XrayAnalysisResponse> {
  const formData = new FormData();
  formData.append('file', file);
  const { data } = await apiClient.post<XrayAnalysisResponse>('/api/v1/xray/analyze', formData);
  return data;
}
