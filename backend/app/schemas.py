from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class BoundingBox(BaseModel):
    x: int
    y: int
    width: int
    height: int


class AlternativePrediction(BaseModel):
    digit: int
    confidence: float


class DigitPrediction(BaseModel):
    index: int
    digit: int
    confidence: float
    top_alternatives: List[AlternativePrediction] = Field(default_factory=list)
    bbox: BoundingBox
    crop_preview_base64: Optional[str] = None


class RecognitionResponse(BaseModel):
    status: Literal["success", "error"]
    recognized_number: Optional[str] = None
    numeric_value: Optional[int] = None
    digits: List[DigitPrediction] = Field(default_factory=list)
    average_confidence: float = 0.0
    message: str
    segmentation_warning: Optional[str] = None


class CanvasRecognizeRequest(BaseModel):
    image_data: str = Field(
        ...,
        min_length=32,
        description="Base64-encoded PNG/JPEG image data URL from HTML canvas.",
    )


class MathAnalyzeRequest(BaseModel):
    number: int = Field(..., ge=0, le=999_999_999)


class PlaceValueEntry(BaseModel):
    position_from_right: int
    digit: int
    place_name: str
    place_multiplier: int
    place_value: int
    face_value: int


class MathAnalysisResponse(BaseModel):
    number: int
    digit_count: int
    digits: List[int]
    is_even: bool
    parity: Literal["Even", "Odd"]
    digit_sum: int
    expanded_form: str
    word_form: str
    place_values: List[PlaceValueEntry]
    square: int
    cube: Optional[int] = None
    is_prime: bool
    prime_factors: List[int]
    divisibility: Dict[str, bool]


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class TutorChatRequest(BaseModel):
    recognized_number: int = Field(..., ge=0, le=999_999_999)
    message: str = Field(..., min_length=1, max_length=1000)
    history: List[ChatTurn] = Field(default_factory=list)


class VerifiedCalculation(BaseModel):
    expression: Optional[str] = None
    result: Optional[Any] = None
    details: Dict[str, Any] = Field(default_factory=dict)


class TutorChatResponse(BaseModel):
    reply: str
    recognized_number: int
    operation_detected: Optional[str] = None
    verified_calculation: Optional[VerifiedCalculation] = None
    model_used: str
    used_fallback: bool = False


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    gemini_configured: bool
    model_accuracy: Optional[float] = None
