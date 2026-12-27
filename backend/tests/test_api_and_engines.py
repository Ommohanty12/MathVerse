"""Automated tests for MathVerse CNN recognition, segmentation, math engine, and FastAPI endpoints."""

import base64
import io
import os
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

_keras_cache = BACKEND_DIR / ".keras_cache"
_keras_cache.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("KERAS_HOME", str(_keras_cache))

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

from app.main import app
from app.math_engine.engine import analyze_number, parse_and_execute_question
from app.vision.segmenter import SegmentationError, segment_digits_from_bytes


def test_math_engine_analyze_67():
    res = analyze_number(67)
    assert res["number"] == 67
    assert res["parity"] == "Odd"
    assert res["is_even"] is False
    assert res["expanded_form"] == "60 + 7"
    assert res["word_form"] == "sixty-seven"
    assert res["is_prime"] is True
    assert res["square"] == 4489
    assert res["place_values"][0]["place_name"] == "Tens"
    assert res["place_values"][0]["place_value"] == 60
    assert res["place_values"][1]["place_name"] == "Ones"
    assert res["place_values"][1]["place_value"] == 7


def test_math_engine_analyze_2048():
    res = analyze_number(2048)
    assert res["is_even"] is True
    assert res["expanded_form"] == "2000 + 40 + 8"
    assert res["word_form"] == "two thousand forty-eight"
    assert res["divisibility"]["2"] is True
    assert res["divisibility"]["4"] is True
    assert res["divisibility"]["8"] is True
    assert res["divisibility"]["3"] is False


def test_math_engine_question_parsing():
    op, calc = parse_and_execute_question(67, "What happens if I add 3?")
    assert op == "addition"
    assert calc["result"] == 70

    op, calc = parse_and_execute_question(67, "What is the place value of 6?")
    assert op == "place_value"
    assert calc["result"] == 60

    op, calc = parse_and_execute_question(67, "What if I multiply it by 2?")
    assert op == "multiplication"
    assert calc["result"] == 134

    op, calc = parse_and_execute_question(67, "Divide by 0")
    assert op == "division"
    assert "Undefined" in str(calc["result"])


def test_segmenter_blank_and_touching_errors():
    blank = Image.new("RGB", (400, 160), (255, 255, 255))
    buf = io.BytesIO()
    blank.save(buf, format="PNG")
    with pytest.raises(SegmentationError):
        segment_digits_from_bytes(buf.getvalue())

    # Touching wide blob (aspect ratio > 1.45)
    wide = Image.new("RGB", (400, 160), (255, 255, 255))
    draw = ImageDraw.Draw(wide)
    draw.rectangle([40, 50, 320, 120], fill=(0, 0, 0))
    buf2 = io.BytesIO()
    wide.save(buf2, format="PNG")
    with pytest.raises(SegmentationError):
        segment_digits_from_bytes(buf2.getvalue())


def _compose_mnist_number_png(digits_to_pick: list[int]) -> bytes:
    """Create a synthetic multi-digit white-background PNG using real MNIST test samples."""
    from tensorflow import keras

    (_, _), (x_test, y_test) = keras.datasets.mnist.load_data()
    tile_w, tile_h = 84, 84
    gap = 28
    margin = 36
    total_w = margin * 2 + len(digits_to_pick) * tile_w + (len(digits_to_pick) - 1) * gap
    total_h = margin * 2 + tile_h
    canvas = Image.new("L", (total_w, total_h), color=255)

    for idx, target in enumerate(digits_to_pick):
        match_idx = int(np.where(y_test == target)[0][1])
        # MNIST is white-on-black; invert to dark-ink-on-white-paper
        digit_arr = 255 - x_test[match_idx]
        digit_img = Image.fromarray(digit_arr, mode="L").resize(
            (tile_w, tile_h), Image.Resampling.BILINEAR
        )
        x_pos = margin + idx * (tile_w + gap)
        canvas.paste(digit_img, (x_pos, margin))

    out = io.BytesIO()
    canvas.save(out, format="PNG")
    return out.getvalue()


def test_api_end_to_end_with_mnist_multi_digit():
    with TestClient(app) as client:
        health = client.get("/health")
        assert health.status_code == 200
        h_json = health.json()
        assert h_json["status"] == "ok"
        assert h_json["model_loaded"] is True

        # Test multi-digit recognition via upload (/api/recognize) for 67 and 2048
        for expected_digits in ([6, 7], [1, 2, 5], [9, 0, 8], [2, 0, 4, 8]):
            png_bytes = _compose_mnist_number_png(expected_digits)
            res = client.post(
                "/api/recognize",
                files={"file": ("digits.png", png_bytes, "image/png")},
            )
            assert res.status_code == 200
            body = res.json()
            assert body["status"] == "success"
            assert body["recognized_number"] == "".join(map(str, expected_digits))

        # Test canvas base64 endpoint (/api/recognize/canvas)
        png_bytes = _compose_mnist_number_png([6, 7])
        b64 = "data:image/png;base64," + base64.b64encode(png_bytes).decode("ascii")
        canvas_res = client.post("/api/recognize/canvas", json={"image_data": b64})
        assert canvas_res.status_code == 200
        assert canvas_res.json()["recognized_number"] == "67"

        # Test math analysis endpoint
        math_res = client.post("/api/math/analyze", json={"number": 67})
        assert math_res.status_code == 200
        assert math_res.json()["expanded_form"] == "60 + 7"

        # Test tutor endpoint (works with live Gemini if configured, or deterministic fallback)
        tutor_res = client.post(
            "/api/tutor/chat",
            json={
                "recognized_number": 67,
                "message": "What happens if I add 3?",
                "history": [],
            },
        )
        assert tutor_res.status_code == 200
        t_json = tutor_res.json()
        assert t_json["recognized_number"] == 67
        assert t_json["verified_calculation"]["result"] == 70
        assert "70" in t_json["reply"]
