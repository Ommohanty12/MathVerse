export interface BoundingBox {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface DigitPrediction {
  index: number;
  digit: number;
  confidence: number;
  top_alternatives?: Array<{ digit: number; confidence: number }>;
  bbox: BoundingBox;
  crop_preview_base64?: string | null;
}

export interface RecognitionResponse {
  status: "success" | "error";
  recognized_number: string | null;
  numeric_value: number | null;
  digits: DigitPrediction[];
  average_confidence: number;
  message: string;
  segmentation_warning?: string | null;
}

export interface PlaceValueEntry {
  position_from_right: number;
  digit: number;
  place_name: string;
  place_multiplier: number;
  place_value: number;
  face_value: number;
}

export interface MathAnalysisResponse {
  number: number;
  digit_count: number;
  digits: number[];
  is_even: boolean;
  parity: "Even" | "Odd";
  digit_sum: number;
  expanded_form: string;
  word_form: string;
  place_values: PlaceValueEntry[];
  square: number;
  cube: number | null;
  is_prime: boolean;
  prime_factors: number[];
  divisibility: Record<string, boolean>;
}

export interface TutorMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  operation_detected?: string | null;
  verified_calculation?: {
    expression?: string;
    result?: string | number;
    details?: Record<string, unknown>;
  } | null;
  timestamp: string;
}

export interface TutorChatRequest {
  recognized_number: number;
  message: string;
  history: Array<{ role: "user" | "assistant"; content: string }>;
}

export interface TutorChatResponse {
  reply: string;
  recognized_number: number;
  operation_detected: string | null;
  verified_calculation: {
    expression?: string;
    result?: string | number;
    details?: Record<string, unknown>;
  } | null;
  model_used: string;
  used_fallback: boolean;
}

export interface HealthResponse {
  status: string;
  model_loaded: boolean;
  gemini_configured: boolean;
  model_accuracy?: number | null;
}
