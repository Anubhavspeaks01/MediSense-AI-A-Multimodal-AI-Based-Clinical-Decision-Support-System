import { apiClient } from './api';
import type { ChatbotQueryRequest, ChatbotQueryResponse } from '../types/api';

export async function queryMedicalChatbot(
  payload: ChatbotQueryRequest,
): Promise<ChatbotQueryResponse> {
  const { data } = await apiClient.post<ChatbotQueryResponse>('/api/v1/chatbot/query', payload);
  return data;
}
