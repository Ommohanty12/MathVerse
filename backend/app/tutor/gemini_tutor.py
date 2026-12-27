"""Gemini AI Mathematics Tutor backed by deterministic Python calculations."""

import json
import logging
from typing import Any, Dict, List, Optional

from google import genai
from google.genai import types

from app.config import settings
from app.math_engine.engine import analyze_number, parse_and_execute_question
from app.schemas import ChatTurn

logger = logging.getLogger(__name__)


def _build_fallback_explanation(
    recognized_number: int,
    question: str,
    operation: Optional[str],
    calc: Optional[Dict[str, Any]],
    analysis: Dict[str, Any],
    reason: str,
) -> str:
    """Provide a deterministic step-by-step fallback explanation if Gemini is unavailable."""
    lines: List[str] = []

    if calc and calc.get("expression"):
        lines.append(f"Verified Result: {calc['expression']}")
        if operation == "addition":
            a = calc["details"]["a"]
            b = calc["details"]["b"]
            lines.append(
                f"Step-by-step: Start with {a} and add {b}. Combining the place values gives {calc['result']}."
            )
        elif operation == "subtraction":
            a = calc["details"]["a"]
            b = calc["details"]["b"]
            lines.append(
                f"Step-by-step: Start with {a} and subtract {b}, leaving {calc['result']}."
            )
        elif operation == "multiplication":
            a = calc["details"]["a"]
            b = calc["details"]["b"]
            lines.append(
                f"Step-by-step: Multiply {a} by {b}. Using place values ({analysis['expanded_form']}), the product is {calc['result']}."
            )
        elif operation == "division":
            lines.append(f"Step-by-step: {calc['expression']}.")
        elif operation == "place_value":
            summary = calc.get("details", {}).get("summary")
            if summary:
                lines.append(summary)
        elif operation == "divisibility":
            details = calc.get("details", {})
            if details.get("is_divisible"):
                lines.append(
                    f"Yes, {recognized_number} is divisible by {details['divisor']} because {recognized_number} ÷ {details['divisor']} = {details['quotient']} with remainder 0."
                )
            elif "divisor" in details:
                lines.append(
                    f"No, {recognized_number} is not divisible by {details['divisor']} because dividing leaves a remainder of {details['remainder']}."
                )
    else:
        lines.append(
            f"Number Summary for {recognized_number} ({analysis['word_form']}):"
        )
        lines.append(
            f"- Parity: {analysis['parity']} | Digits: {analysis['digit_count']} | Sum of digits: {analysis['digit_sum']}"
        )
        lines.append(f"- Expanded form: {analysis['expanded_form']}")
        if analysis["prime_factors"]:
            lines.append(
                f"- Prime status: {'Prime' if analysis['is_prime'] else 'Composite (' + ' × '.join(map(str, analysis['prime_factors'])) + ')'}"
            )

    lines.append(f"\n(Note: {reason})")
    return "\n".join(lines)


def generate_tutor_reply(
    recognized_number: int,
    question: str,
    history: List[ChatTurn],
) -> Dict[str, Any]:
    """Run deterministic math first, then invoke Gemini to explain clearly."""
    analysis = analyze_number(recognized_number)
    operation_detected, verified_calc = parse_and_execute_question(
        recognized_number, question
    )

    api_key = settings.gemini_api_key.strip()
    if not api_key or api_key == "your_google_gemini_api_key_here":
        fallback = _build_fallback_explanation(
            recognized_number=recognized_number,
            question=question,
            operation=operation_detected,
            calc=verified_calc,
            analysis=analysis,
            reason="GEMINI_API_KEY is not configured in backend/.env, so a deterministic Python explanation is shown.",
        )
        return {
            "reply": fallback,
            "recognized_number": recognized_number,
            "operation_detected": operation_detected,
            "verified_calculation": verified_calc,
            "model_used": "deterministic-fallback",
            "used_fallback": True,
        }

    system_instruction = (
        "You are MathVerse AI Tutor, a clear, encouraging mathematics teacher. "
        "The user has drawn or uploaded a handwritten number that our CNN recognized. "
        "A deterministic Python mathematical engine has ALREADY computed the exact facts and arithmetic below.\n\n"
        "CRITICAL RULES:\n"
        "1. NEVER contradict or recalculate the verified Python mathematical results. Always treat them as ground truth.\n"
        "2. Explain calculations step by step (for example, breaking down tens and ones, carries, borrowing, or divisibility rules).\n"
        "3. Keep explanations concise, structured, and easy to follow.\n"
        "4. If the user asks for a practice question or similar question, generate a helpful related problem."
    )

    context_block = {
        "active_recognized_number": recognized_number,
        "deterministic_number_analysis": {
            "word_form": analysis["word_form"],
            "parity": analysis["parity"],
            "expanded_form": analysis["expanded_form"],
            "digit_sum": analysis["digit_sum"],
            "place_values": analysis["place_values"],
            "is_prime": analysis["is_prime"],
            "prime_factors": analysis["prime_factors"],
            "divisibility": analysis["divisibility"],
            "square": analysis["square"],
        },
        "detected_operation": operation_detected,
        "verified_calculation_from_python_engine": verified_calc,
    }

    contents: List[types.Content] = []
    for turn in history[-10:]:
        role = "model" if turn.role == "assistant" else "user"
        contents.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=turn.content)],
            )
        )

    augmented_prompt = (
        f"[VERIFIED MATH CONTEXT]\n{json.dumps(context_block, indent=2)}\n\n"
        f"[STUDENT QUESTION]\n{question}"
    )
    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=augmented_prompt)],
        )
    )

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.4,
                max_output_tokens=600,
            ),
        )
        reply_text = (response.text or "").strip()
        if not reply_text:
            raise ValueError("Gemini returned an empty response.")

        return {
            "reply": reply_text,
            "recognized_number": recognized_number,
            "operation_detected": operation_detected,
            "verified_calculation": verified_calc,
            "model_used": settings.gemini_model,
            "used_fallback": False,
        }
    except Exception as exc:
        logger.warning("Gemini API error, using deterministic fallback: %s", exc)
        fallback = _build_fallback_explanation(
            recognized_number=recognized_number,
            question=question,
            operation=operation_detected,
            calc=verified_calc,
            analysis=analysis,
            reason=f"Gemini API call could not complete ({exc}). Showing verified Python math output.",
        )
        return {
            "reply": fallback,
            "recognized_number": recognized_number,
            "operation_detected": operation_detected,
            "verified_calculation": verified_calc,
            "model_used": "deterministic-fallback",
            "used_fallback": True,
        }
