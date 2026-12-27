"""Deterministic Python Mathematical Engine (zero LLM arithmetic)."""

import math
import re
from typing import Any, Dict, List, Optional, Tuple


PLACE_NAMES = [
    "Ones",
    "Tens",
    "Hundreds",
    "Thousands",
    "Ten Thousands",
    "Hundred Thousands",
    "Millions",
    "Ten Millions",
    "Hundred Millions",
]

ONES_WORDS = [
    "zero",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
    "thirteen",
    "fourteen",
    "fifteen",
    "sixteen",
    "seventeen",
    "eighteen",
    "nineteen",
]

TENS_WORDS = [
    "",
    "",
    "twenty",
    "thirty",
    "forty",
    "fifty",
    "sixty",
    "seventy",
    "eighty",
    "ninety",
]


def number_to_words(n: int) -> str:
    """Convert a non-negative integer (< 1 billion) into English words."""
    if n == 0:
        return "zero"

    def _under_thousand(val: int) -> str:
        parts: List[str] = []
        if val >= 100:
            parts.append(f"{ONES_WORDS[val // 100]} hundred")
            val %= 100
        if val >= 20:
            tens = TENS_WORDS[val // 10]
            rem = val % 10
            parts.append(f"{tens}-{ONES_WORDS[rem]}" if rem else tens)
        elif val > 0:
            parts.append(ONES_WORDS[val])
        return " ".join(parts)

    scales = [(1_000_000, "million"), (1_000, "thousand"), (1, "")]
    chunks: List[str] = []
    remaining = n
    for divisor, label in scales:
        if remaining >= divisor:
            q, remaining = divmod(remaining, divisor)
            chunk = _under_thousand(q)
            chunks.append(f"{chunk} {label}".strip())
    return " ".join(chunks)


def is_prime(n: int) -> bool:
    """Deterministic primality test."""
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    limit = math.isqrt(n)
    i = 5
    while i <= limit:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def prime_factorization(n: int) -> List[int]:
    """Return prime factors of n in ascending order (with multiplicity)."""
    if n < 2:
        return []
    factors: List[int] = []
    rem = n
    while rem % 2 == 0:
        factors.append(2)
        rem //= 2
    d = 3
    while d * d <= rem:
        while rem % d == 0:
            factors.append(d)
            rem //= d
        d += 2
    if rem > 1:
        factors.append(rem)
    return factors


def compute_place_values(n: int) -> List[Dict[str, Any]]:
    """Compute place value and face value for each digit of n from left to right."""
    s = str(n)
    length = len(s)
    entries: List[Dict[str, Any]] = []
    for idx, ch in enumerate(s):
        digit = int(ch)
        pos_from_right = length - 1 - idx
        multiplier = 10**pos_from_right
        place_name = (
            PLACE_NAMES[pos_from_right]
            if pos_from_right < len(PLACE_NAMES)
            else f"10^{pos_from_right}"
        )
        entries.append(
            {
                "position_from_right": pos_from_right,
                "digit": digit,
                "place_name": place_name,
                "place_multiplier": multiplier,
                "face_value": digit,
                "place_value": digit * multiplier,
            }
        )
    return entries


def compute_expanded_form(n: int) -> str:
    """Return standard expanded form string (e.g., '60 + 7', '900 + 8')."""
    if n == 0:
        return "0"
    entries = compute_place_values(n)
    non_zero = [str(e["place_value"]) for e in entries if e["place_value"] != 0]
    return " + ".join(non_zero) if non_zero else "0"


def analyze_number(n: int) -> Dict[str, Any]:
    """Return complete deterministic mathematical analysis for integer n."""
    digits = [int(c) for c in str(n)]
    place_values = compute_place_values(n)
    divisors = [2, 3, 4, 5, 6, 8, 9, 10]
    divisibility = {str(d): (n % d == 0) for d in divisors}

    return {
        "number": n,
        "digit_count": len(digits),
        "digits": digits,
        "is_even": (n % 2 == 0),
        "parity": "Even" if n % 2 == 0 else "Odd",
        "digit_sum": sum(digits),
        "expanded_form": compute_expanded_form(n),
        "word_form": number_to_words(n),
        "place_values": place_values,
        "square": n * n,
        "cube": (n**3) if n <= 200_000 else None,
        "is_prime": is_prime(n),
        "prime_factors": prime_factorization(n),
        "divisibility": divisibility,
    }


def _extract_number_after_pattern(text: str, patterns: List[str]) -> Optional[float]:
    for pat in patterns:
        match = re.search(pat, text, flags=re.IGNORECASE)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                continue
    return None


def _fmt_num(val: float) -> Any:
    if isinstance(val, float) and val.is_integer():
        return int(val)
    return round(val, 6) if isinstance(val, float) else val


def parse_and_execute_question(
    recognized_number: int, question: str
) -> Tuple[Optional[str], Optional[Dict[str, Any]]]:
    """Detect mathematical intent in a user question and compute exact Python results.

    Returns (operation_detected, verified_calculation_dict).
    """
    q = question.strip()
    q_lower = q.lower()

    # 1. Place value / Face value queries
    pv_match = re.search(
        r"(?:place\s*value|face\s*value|position)\s*(?:of\s*)?(?:the\s*digit\s*)?(\d)",
        q_lower,
    )
    if pv_match or "place value" in q_lower or "face value" in q_lower:
        pv_entries = compute_place_values(recognized_number)
        if pv_match:
            target_digit = int(pv_match.group(1))
            matches = [e for e in pv_entries if e["digit"] == target_digit]
            if not matches:
                return (
                    "place_value",
                    {
                        "expression": f"Digit {target_digit} in {recognized_number}",
                        "result": f"Digit {target_digit} does not appear in {recognized_number}",
                        "details": {"place_values": pv_entries},
                    },
                )
            summary = "; ".join(
                f"{m['digit']} is in the {m['place_name']} place (place value = {m['place_value']}, face value = {m['face_value']})"
                for m in matches
            )
            return (
                "place_value",
                {
                    "expression": f"Place value of {target_digit} in {recognized_number} = {', '.join(str(m['place_value']) for m in matches)}",
                    "result": matches[0]["place_value"]
                    if len(matches) == 1
                    else [m["place_value"] for m in matches],
                    "details": {"matches": matches, "summary": summary},
                },
            )
        return (
            "place_value",
            {
                "expression": f"Expanded form of {recognized_number} = {compute_expanded_form(recognized_number)}",
                "result": compute_expanded_form(recognized_number),
                "details": {"place_values": pv_entries},
            },
        )

    # 2. Expanded form
    if "expanded form" in q_lower or "expand" in q_lower:
        expanded = compute_expanded_form(recognized_number)
        return (
            "expanded_form",
            {
                "expression": f"{recognized_number} = {expanded}",
                "result": expanded,
                "details": {"place_values": compute_place_values(recognized_number)},
            },
        )

    # 3. Divisibility check
    div_check = re.search(r"divisible\s+by\s+(-?\d+(?:\.\d+)?)", q_lower)
    if div_check:
        divisor = float(div_check.group(1))
        if divisor == 0:
            return (
                "divisibility",
                {
                    "expression": f"{recognized_number} ÷ 0 = Undefined",
                    "result": "Cannot divide by zero",
                    "details": {"error": "Division by zero is undefined"},
                },
            )
        if divisor.is_integer():
            d_int = int(divisor)
            q_val, rem = divmod(recognized_number, d_int)
            ok = rem == 0
            return (
                "divisibility",
                {
                    "expression": f"{recognized_number} ÷ {d_int} = {q_val} remainder {rem}",
                    "result": ok,
                    "details": {
                        "is_divisible": ok,
                        "divisor": d_int,
                        "quotient": q_val,
                        "remainder": rem,
                    },
                },
            )

    # 4. Addition
    add_val = _extract_number_after_pattern(
        q_lower,
        [
            r"(?:add|plus|\+)\s*(-?\d+(?:\.\d+)?)",
            r"increase(?:\s+it)?\s+by\s*(-?\d+(?:\.\d+)?)",
            r"sum\s+(?:of\s+(?:it|this)\s+and\s+|with\s+)(-?\d+(?:\.\d+)?)",
        ],
    )
    if add_val is not None:
        res = _fmt_num(recognized_number + add_val)
        op_disp = _fmt_num(add_val)
        return (
            "addition",
            {
                "expression": f"{recognized_number} + {op_disp} = {res}",
                "result": res,
                "details": {"a": recognized_number, "b": op_disp, "operator": "+"},
            },
        )

    # 5. Subtraction
    sub_val = _extract_number_after_pattern(
        q_lower,
        [
            r"(?:subtract|minus|take\s+away|-)\s*(-?\d+(?:\.\d+)?)",
            r"decrease(?:\s+it)?\s+by\s*(-?\d+(?:\.\d+)?)",
            r"less\s+(-?\d+(?:\.\d+)?)",
        ],
    )
    if sub_val is not None:
        res = _fmt_num(recognized_number - sub_val)
        op_disp = _fmt_num(sub_val)
        return (
            "subtraction",
            {
                "expression": f"{recognized_number} - {op_disp} = {res}",
                "result": res,
                "details": {"a": recognized_number, "b": op_disp, "operator": "-"},
            },
        )

    # 6. Multiplication
    mul_val = _extract_number_after_pattern(
        q_lower,
        [
            r"(?:multiply(?:\s+it)?\s+by|times|\*|x)\s*(-?\d+(?:\.\d+)?)",
            r"product\s+(?:with|of\s+(?:it|this)\s+and)\s*(-?\d+(?:\.\d+)?)",
        ],
    )
    if mul_val is not None:
        res = _fmt_num(recognized_number * mul_val)
        op_disp = _fmt_num(mul_val)
        return (
            "multiplication",
            {
                "expression": f"{recognized_number} × {op_disp} = {res}",
                "result": res,
                "details": {"a": recognized_number, "b": op_disp, "operator": "*"},
            },
        )
    if "double" in q_lower or "twice" in q_lower:
        res = recognized_number * 2
        return (
            "multiplication",
            {
                "expression": f"{recognized_number} × 2 = {res}",
                "result": res,
                "details": {"a": recognized_number, "b": 2, "operator": "*"},
            },
        )
    if "triple" in q_lower:
        res = recognized_number * 3
        return (
            "multiplication",
            {
                "expression": f"{recognized_number} × 3 = {res}",
                "result": res,
                "details": {"a": recognized_number, "b": 3, "operator": "*"},
            },
        )

    # 7. Division
    div_val = _extract_number_after_pattern(
        q_lower,
        [
            r"(?:divide(?:\s+it)?\s+by|divided\s+by|/|÷)\s*(-?\d+(?:\.\d+)?)",
        ],
    )
    if div_val is not None:
        op_disp = _fmt_num(div_val)
        if div_val == 0:
            return (
                "division",
                {
                    "expression": f"{recognized_number} ÷ 0 = Undefined",
                    "result": "Undefined (division by zero)",
                    "details": {"error": "Division by zero is not allowed"},
                },
            )
        exact = _fmt_num(recognized_number / div_val)
        details: Dict[str, Any] = {
            "a": recognized_number,
            "b": op_disp,
            "exact_quotient": exact,
        }
        if isinstance(op_disp, int):
            q_int, rem = divmod(recognized_number, op_disp)
            details["integer_quotient"] = q_int
            details["remainder"] = rem
        return (
            "division",
            {
                "expression": f"{recognized_number} ÷ {op_disp} = {exact}",
                "result": exact,
                "details": details,
            },
        )
    if "half" in q_lower:
        res = _fmt_num(recognized_number / 2)
        return (
            "division",
            {
                "expression": f"{recognized_number} ÷ 2 = {res}",
                "result": res,
                "details": {"a": recognized_number, "b": 2},
            },
        )

    # 8. Square and Cube
    if "square" in q_lower and "root" not in q_lower:
        sq = recognized_number * recognized_number
        return (
            "square",
            {
                "expression": f"{recognized_number}² = {sq}",
                "result": sq,
                "details": {"base": recognized_number, "exponent": 2},
            },
        )
    if "cube" in q_lower and "root" not in q_lower:
        cb = recognized_number**3
        return (
            "cube",
            {
                "expression": f"{recognized_number}³ = {cb}",
                "result": cb,
                "details": {"base": recognized_number, "exponent": 3},
            },
        )

    # 9. Comparison
    cmp_val = _extract_number_after_pattern(
        q_lower,
        [
            r"(?:compare(?:\s+it)?\s+(?:with|to)|greater\s+than|less\s+than|bigger\s+than|smaller\s+than)\s*(-?\d+(?:\.\d+)?)"
        ],
    )
    if cmp_val is not None:
        other = _fmt_num(cmp_val)
        diff = _fmt_num(abs(recognized_number - cmp_val))
        relation = (
            ">"
            if recognized_number > cmp_val
            else "<" if recognized_number < cmp_val else "="
        )
        return (
            "comparison",
            {
                "expression": f"{recognized_number} {relation} {other} (difference: {diff})",
                "result": relation,
                "details": {
                    "a": recognized_number,
                    "b": other,
                    "relation": relation,
                    "difference": diff,
                },
            },
        )

    # 10. Odd / Even / Prime / Decomposition
    if "odd" in q_lower or "even" in q_lower:
        parity = "Even" if recognized_number % 2 == 0 else "Odd"
        return (
            "parity",
            {
                "expression": f"{recognized_number} is {parity}",
                "result": parity,
                "details": {"is_even": recognized_number % 2 == 0},
            },
        )

    if "prime" in q_lower or "factor" in q_lower:
        prime_flag = is_prime(recognized_number)
        factors = prime_factorization(recognized_number)
        return (
            "prime_factorization",
            {
                "expression": (
                    f"{recognized_number} is Prime"
                    if prime_flag
                    else f"{recognized_number} = {' × '.join(map(str, factors))}"
                    if factors
                    else f"{recognized_number} is neither prime nor composite"
                ),
                "result": prime_flag,
                "details": {"is_prime": prime_flag, "prime_factors": factors},
            },
        )

    return None, None
