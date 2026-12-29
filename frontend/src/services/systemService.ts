import { apiClient } from './api';
import type { HealthResponse, SystemStatusResponse } from '../types/api';

export async function fetchHealth(): Promise<HealthResponse> {
  const { data } = await apiClient.get<HealthResponse>('/api/v1/health');
  return data;
}

export async function fetchSystemStatus(): Promise<SystemStatusResponse> {
  const { data } = await apiClient.get<SystemStatusResponse>('/api/v1/system/status');
  return data;
}
