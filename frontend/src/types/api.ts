export type ModuleAvailability = 'ready' | 'partial' | 'not_configured';

export interface ErrorDetail {
  code: string;
  message: string;
  details: Record<string, unknown>;
}

export interface ErrorResponse {
  error: ErrorDetail;
  request_id?: string | null;
  timestamp: string;
}

export interface HealthResponse {
  status: string;
  app_name: string;
  version: string;
  environment: string;
  timestamp: string;
}

export interface ModuleStatus {
  name: string;
  status: ModuleAvailability;
  summary: string;
  capabilities: Record<string, boolean>;
  missing_requirements: string[];
}

export interface UploadLimits {
  max_upload_size_mb: number;
  max_image_dimension: number;
  min_image_dimension: number;
  max_pdf_pages: number;
}

export interface SystemStatusResponse {
  app_name: string;
  version: string;
  environment: string;
  python_version: string;
  upload_limits: UploadLimits;
  privacy_mode: string;
  modules: {
    xray: ModuleStatus;
    laboratory: ModuleStatus;
    chatbot: ModuleStatus;
  };
  disclaimer: string;
}

export interface ClassPrediction {
  label: string;
  probability: number;
  above_threshold: boolean;
  threshold: number;
}

export interface ImageMetadata {
  format: string;
  width: number;
  height: number;
  color_mode: string;
  resized_to: number;
}

export interface GradCAMArtifact {
  target_label: string;
  method: string;
  overlay_png_base64: string;
  heatmap_png_base64: string;
  note: string;
}

export interface XrayAnalysisResponse {
  status: 'completed' | 'model_not_configured';
  message: string;
  image_metadata: ImageMetadata;
  architecture: string;
  model_configured: boolean;
  predictions: ClassPrediction[];
  gradcam: GradCAMArtifact | null;
  setup_instructions: string[];
  disclaimer: string;
}

export type AbnormalityStatus = 'low' | 'normal' | 'high' | 'indeterminate';

export interface LabParameterResult {
  test_name: string;
  measured_value: string;
  numeric_value: number | null;
  unit: string | null;
  reference_range_raw: string | null;
  reference_low: number | null;
  reference_high: number | null;
  status: AbnormalityStatus;
  status_explanation: string;
  confidence: number | null;
  raw_line: string;
  warnings: string[];
}

export interface LabSummaryCounts {
  total: number;
  low: number;
  normal: number;
  high: number;
  indeterminate: number;
}

export interface LabAnalysisResponse {
  status: 'completed' | 'ocr_not_configured' | 'no_text_extracted';
  message: string;
  document_format: string;
  page_count: number;
  extraction_method: string;
  ocr_engine_requested: string;
  ocr_text: string;
  parameters: LabParameterResult[];
  summary: LabSummaryCounts;
  warnings: string[];
  setup_instructions: string[];
  disclaimer: string;
}

export type LanguageCode = 'auto' | 'en' | 'hi';

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface SourceCitation {
  citation_id: number;
  source_org: string;
  document_title: string;
  url: string | null;
  language: string;
  section: string | null;
  similarity_score: number;
  excerpt: string;
}

export interface ChatbotQueryRequest {
  query: string;
  language: LanguageCode;
  top_k?: number;
  conversation_history: ChatMessage[];
}

export interface ChatbotQueryResponse {
  status: 'answered' | 'abstained' | 'not_configured' | 'retrieval_only';
  answer: string;
  detected_language: 'en' | 'hi';
  grounded: boolean;
  abstained: boolean;
  abstention_reason: string | null;
  llm_provider_used: string | null;
  citations: SourceCitation[];
  setup_instructions: string[];
  warnings: string[];
  disclaimer: string;
}
