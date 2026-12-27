import type {
  HealthResponse,
  MathAnalysisResponse,
  RecognitionResponse,
  TutorChatRequest,
  TutorChatResponse,
} from "./types";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") ||
  "http://localhost:8000";

async function handleJsonResponse<T>(response: Response): Promise<T> {
  const text = await response.text();
  let data: unknown = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = null;
  }

  if (!response.ok) {
    const detail =
      data && typeof data === "object" && "detail" in data
        ? String((data as { detail: unknown }).detail)
        : data && typeof data === "object" && "message" in data
          ? String((data as { message: unknown }).message)
          : `Request failed with status ${response.status}`;
    throw new Error(detail);
  }

  return data as T;
}

export async function checkHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE_URL}/health`, {
    cache: "no-store",
  });
  return handleJsonResponse<HealthResponse>(response);
}

export async function recognizeUploadedImage(
  file: File
): Promise<RecognitionResponse> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE_URL}/api/recognize`, {
    method: "POST",
    body: formData,
  });
  return handleJsonResponse<RecognitionResponse>(response);
}

export async function recognizeCanvasImage(
  imageDataUrl: string
): Promise<RecognitionResponse> {
  const response = await fetch(`${API_BASE_URL}/api/recognize/canvas`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ image_data: imageDataUrl }),
  });
  return handleJsonResponse<RecognitionResponse>(response);
}

export async function analyzeNumber(
  numberValue: number
): Promise<MathAnalysisResponse> {
  const response = await fetch(`${API_BASE_URL}/api/math/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ number: numberValue }),
  });
  return handleJsonResponse<MathAnalysisResponse>(response);
}

export async function sendTutorMessage(
  payload: TutorChatRequest
): Promise<TutorChatResponse> {
  const response = await fetch(`${API_BASE_URL}/api/tutor/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handleJsonResponse<TutorChatResponse>(response);
}
