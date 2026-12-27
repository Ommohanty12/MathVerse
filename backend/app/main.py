"""FastAPI application entrypoint for MathVerse backend."""

from contextlib import asynccontextmanager
import logging
from typing import List

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.math_engine.engine import analyze_number
from app.ml.predictor import digit_predictor
from app.schemas import (
    AlternativePrediction,
    BoundingBox,
    CanvasRecognizeRequest,
    DigitPrediction,
    HealthResponse,
    MathAnalysisResponse,
    MathAnalyzeRequest,
    RecognitionResponse,
    TutorChatRequest,
    TutorChatResponse,
)
from app.tutor.gemini_tutor import generate_tutor_reply
from app.vision.segmenter import (
    SegmentationError,
    decode_base64_image,
    segment_digits_from_bytes,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        digit_predictor.load()
        logger.info("Loaded MNIST CNN model from %s", digit_predictor.model_path)
    except FileNotFoundError as exc:
        logger.warning("CNN model not yet trained: %s", exc)
    yield


app = FastAPI(
    title="MathVerse API",
    description="Handwritten Multi-Digit CNN Recognition, Deterministic Math Engine & Gemini AI Tutor",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _run_recognition_pipeline(image_bytes: bytes) -> RecognitionResponse:
    if not digit_predictor.is_loaded:
        try:
            digit_predictor.load()
        except FileNotFoundError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    try:
        segmented = segment_digits_from_bytes(image_bytes)
    except SegmentationError as exc:
        return RecognitionResponse(
            status="error",
            recognized_number=None,
            numeric_value=None,
            digits=[],
            average_confidence=0.0,
            message=str(exc),
        )

    crops = [seg.normalized_28x28 for seg in segmented]
    predictions = digit_predictor.predict_batch(crops)

    digit_results: List[DigitPrediction] = []
    digit_chars: List[str] = []
    confidences: List[float] = []

    for seg, (pred_digit, conf, top_alts) in zip(segmented, predictions):
        x, y, w, h = seg.bbox
        digit_chars.append(str(pred_digit))
        confidences.append(conf)
        digit_results.append(
            DigitPrediction(
                index=seg.index,
                digit=pred_digit,
                confidence=conf,
                top_alternatives=[
                    AlternativePrediction(**alt) for alt in top_alts
                ],
                bbox=BoundingBox(x=x, y=y, width=w, height=h),
                crop_preview_base64=seg.preview_base64,
            )
        )

    number_str = "".join(digit_chars)
    avg_conf = round(sum(confidences) / len(confidences), 4) if confidences else 0.0

    warning = None
    if any(c < 0.75 for c in confidences):
        warning = (
            "One or more digits had moderate confidence (<75%). "
            "You can manually correct the recognized number or redraw with clearer strokes."
        )

    return RecognitionResponse(
        status="success",
        recognized_number=number_str,
        numeric_value=int(number_str),
        digits=digit_results,
        average_confidence=avg_conf,
        message=f"Successfully recognized {len(digit_results)} digit(s) as {number_str}.",
        segmentation_warning=warning,
    )


@app.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    gemini_ok = bool(
        settings.gemini_api_key.strip()
        and settings.gemini_api_key.strip() != "your_google_gemini_api_key_here"
    )
    return HealthResponse(
        status="ok",
        model_loaded=digit_predictor.is_loaded,
        gemini_configured=gemini_ok,
        model_accuracy=digit_predictor.test_accuracy,
    )


@app.post("/api/recognize", response_model=RecognitionResponse)
async def recognize_uploaded_image(
    file: UploadFile = File(...),
) -> RecognitionResponse:
    if file.content_type and not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Uploaded file must be an image (PNG, JPG, WEBP, or BMP).",
        )

    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded image file is empty.")
    if len(contents) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=400, detail="Uploaded image exceeds 10 MB size limit."
        )

    return _run_recognition_pipeline(contents)


@app.post("/api/recognize/canvas", response_model=RecognitionResponse)
def recognize_canvas(payload: CanvasRecognizeRequest) -> RecognitionResponse:
    try:
        image_bytes = decode_base64_image(payload.image_data)
    except SegmentationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return _run_recognition_pipeline(image_bytes)


@app.post("/api/math/analyze", response_model=MathAnalysisResponse)
def analyze_math_number(payload: MathAnalyzeRequest) -> MathAnalysisResponse:
    result = analyze_number(payload.number)
    return MathAnalysisResponse(**result)


@app.post("/api/tutor/chat", response_model=TutorChatResponse)
def tutor_chat(payload: TutorChatRequest) -> TutorChatResponse:
    result = generate_tutor_reply(
        recognized_number=payload.recognized_number,
        question=payload.message,
        history=payload.history,
    )
    return TutorChatResponse(**result)
