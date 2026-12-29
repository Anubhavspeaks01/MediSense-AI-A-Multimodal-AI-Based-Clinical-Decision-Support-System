import axios, { AxiosError } from 'axios';
import type { ErrorResponse } from '../types/api';

const baseURL = import.meta.env.VITE_API_BASE_URL || '';

export const apiClient = axios.create({
  baseURL,
  timeout: 45000,
  headers: {
    Accept: 'application/json',
  },
});

export function extractApiErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const axiosErr = error as AxiosError<ErrorResponse>;
    const serverMessage = axiosErr.response?.data?.error?.message;
    if (serverMessage) {
      return serverMessage;
    }
    if (axiosErr.code === 'ECONNABORTED') {
      return 'Request timed out. Verify the backend server is responsive.';
    }
    if (!axiosErr.response) {
      return 'Unable to reach the MediSense AI backend API. Confirm it is running on port 8000.';
    }
    return `Request failed with HTTP ${axiosErr.response.status}.`;
  }
  if (error instanceof Error) {
    return error.message;
  }
  return 'An unexpected error occurred.';
}
