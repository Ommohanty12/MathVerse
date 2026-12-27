"""Multi-digit image preprocessing, contour segmentation, and 28x28 MNIST normalization."""

import base64
import io
from dataclasses import dataclass
from typing import List, Tuple

import cv2
import numpy as np
from PIL import Image


class SegmentationError(ValueError):
    """Raised when an input image cannot be cleanly segmented into digits."""


@dataclass
class SegmentedDigit:
    index: int
    bbox: Tuple[int, int, int, int]  # x, y, w, h
    normalized_28x28: np.ndarray  # float32 in [0, 1], shape (28, 28)
    preview_base64: str


def decode_base64_image(data_url: str) -> bytes:
    """Decode a base64 image data URL or raw base64 string into raw bytes."""
    if "," in data_url and data_url.strip().startswith("data:"):
        _, encoded = data_url.split(",", 1)
    else:
        encoded = data_url
    try:
        return base64.b64decode(encoded, validate=True)
    except Exception as exc:
        raise SegmentationError("Invalid base64 image payload.") from exc


def load_grayscale_image(image_bytes: bytes) -> np.ndarray:
    """Load raw image bytes into an 8-bit grayscale NumPy array (white background composite)."""
    try:
        pil_img = Image.open(io.BytesIO(image_bytes))
    except Exception as exc:
        raise SegmentationError(
            "Unable to decode uploaded file as an image. Use PNG, JPG, or WEBP."
        ) from exc

    # Composite alpha channel over white background so transparent PNG strokes stay dark
    if pil_img.mode in ("RGBA", "LA") or (
        pil_img.mode == "P" and "transparency" in pil_img.info
    ):
        rgba = pil_img.convert("RGBA")
        white_bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        composited = Image.alpha_composite(white_bg, rgba)
        gray = composited.convert("L")
    else:
        gray = pil_img.convert("L")

    return np.array(gray, dtype=np.uint8)


def _binarize_for_mnist_polarity(gray: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Return (binary_mask, soft_grayscale_fg) where ink > 0 and background = 0."""
    # Resize down very large photos so processing stays fast and consistent
    max_dim = 1200
    h, w = gray.shape
    if max(h, w) > max_dim:
        scale = max_dim / max(h, w)
        gray = cv2.resize(
            gray,
            (max(1, int(w * scale)), max(1, int(h * scale))),
            interpolation=cv2.INTER_AREA,
        )

    if int(gray.max()) - int(gray.min()) < 18:
        raise SegmentationError(
            "No handwritten digits detected. The image appears blank or uniform."
        )

    # Estimate background intensity from image border pixels
    border_pixels = np.concatenate(
        [gray[0, :], gray[-1, :], gray[:, 0], gray[:, -1]]
    )
    bg_level = float(np.median(border_pixels))
    is_dark_background = bg_level < 127.0

    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    thresh_flag = cv2.THRESH_BINARY if is_dark_background else cv2.THRESH_BINARY_INV
    _, binary = cv2.threshold(blurred, 0, 255, thresh_flag + cv2.THRESH_OTSU)

    # Preserve anti-aliased grayscale ink intensities while suppressing background
    if is_dark_background:
        soft = np.clip(gray.astype(np.float32) - bg_level, 0.0, 255.0)
    else:
        soft = np.clip(bg_level - gray.astype(np.float32), 0.0, 255.0)

    max_soft = float(soft.max())
    if max_soft > 0:
        soft = (soft / max_soft) * 255.0
    # Zero out faint background noise while keeping anti-aliased digit edges
    soft[soft < 18.0] = 0.0
    soft_u8 = soft.astype(np.uint8)

    fg_ratio = float(np.count_nonzero(binary)) / float(binary.size)
    if fg_ratio < 0.0003:
        raise SegmentationError(
            "No handwritten digits detected. Please draw thicker strokes or upload a clearer image."
        )
    if fg_ratio > 0.70:
        raise SegmentationError(
            "Image has too much foreground noise or dark background clutter to isolate digits."
        )

    return binary, soft_u8


def _merge_vertically_aligned_boxes(
    boxes: List[Tuple[int, int, int, int]]
) -> List[Tuple[int, int, int, int]]:
    """Merge disconnected fragments belonging to the same digit column (e.g., split '5' top bar)."""
    if len(boxes) <= 1:
        return boxes

    # Sort left to right
    sorted_boxes = sorted(boxes, key=lambda b: b[0])
    merged: List[Tuple[int, int, int, int]] = [sorted_boxes[0]]

    for bx, by, bw, bh in sorted_boxes[1:]:
        px, py, pw, ph = merged[-1]
        x_overlap = max(0, min(px + pw, bx + bw) - max(px, bx))
        min_w = max(1, min(pw, bw))
        if x_overlap / min_w >= 0.35:
            nx1 = min(px, bx)
            ny1 = min(py, by)
            nx2 = max(px + pw, bx + bw)
            ny2 = max(py + ph, by + bh)
            merged[-1] = (nx1, ny1, nx2 - nx1, ny2 - ny1)
        else:
            merged.append((bx, by, bw, bh))

    return merged


def _check_touching_or_overlapping(
    binary: np.ndarray, boxes: List[Tuple[int, int, int, int]]
) -> None:
    """Detect likely merged/touching digits and raise an informative error."""
    for x, y, w, h in boxes:
        aspect_ratio = w / max(1, h)
        if aspect_ratio > 1.42:
            raise SegmentationError(
                f"Detected touching or overlapping digits (width/height ratio {aspect_ratio:.2f}). "
                "Please leave a clear gap between each digit and try again."
            )

        # Secondary check for moderately wide components with two distinct vertical peaks
        if aspect_ratio > 1.18 and w >= 24:
            roi = binary[y : y + h, x : x + w]
            col_sums = np.sum(roi > 0, axis=0).astype(np.float32)
            # Smooth column projection
            col_smooth = np.convolve(col_sums, np.ones(3) / 3.0, mode="same")
            mid_start = w // 4
            mid_end = (3 * w) // 4
            if mid_end > mid_start:
                left_peak = float(np.max(col_smooth[:mid_start]))
                right_peak = float(np.max(col_smooth[mid_end:]))
                mid_valley = float(np.min(col_smooth[mid_start:mid_end]))
                min_peak = min(left_peak, right_peak)
                if min_peak > 4.0 and mid_valley <= 0.15 * min_peak:
                    raise SegmentationError(
                        "Detected digits that appear connected or overlapping. "
                        "Please separate your digits slightly and try again."
                    )


def _normalize_crop_to_mnist_28x28(crop: np.ndarray) -> np.ndarray:
    """Resize a cropped white-on-black digit to 20x20 inside 28x28, centered by center of mass."""
    h, w = crop.shape
    if h == 0 or w == 0:
        return np.zeros((28, 28), dtype=np.float32)

    # Thicken very thin strokes (e.g., narrow uploaded '1' or high-res thin pen)
    max_side = max(h, w)
    if max_side > 60:
        stroke_ratio = float(np.count_nonzero(crop)) / float(max_side * max_side)
        if stroke_ratio < 0.08:
            dilate_k = max(2, max_side // 45)
            kernel = cv2.getStructuringElement(
                cv2.MORPH_ELLIPSE, (dilate_k, dilate_k)
            )
            crop = cv2.dilate(crop, kernel, iterations=1)

    # Fit longest dimension into 20 pixels while preserving aspect ratio
    if h > w:
        new_h = 20
        new_w = max(1, int(round(w * (20.0 / h))))
    else:
        new_w = 20
        new_h = max(1, int(round(h * (20.0 / w))))

    resized = cv2.resize(crop, (new_w, new_h), interpolation=cv2.INTER_AREA)

    # Place centered initially in 28x28
    canvas = np.zeros((28, 28), dtype=np.uint8)
    y_off = (28 - new_h) // 2
    x_off = (28 - new_w) // 2
    canvas[y_off : y_off + new_h, x_off : x_off + new_w] = resized

    # Shift using center of mass (matching MNIST centering standard)
    moments = cv2.moments(canvas)
    if moments["m00"] > 0:
        cx = moments["m10"] / moments["m00"]
        cy = moments["m01"] / moments["m00"]
        shift_x = max(-4.0, min(4.0, 13.5 - cx))
        shift_y = max(-4.0, min(4.0, 13.5 - cy))
        M = np.float32([[1, 0, shift_x], [0, 1, shift_y]])
        canvas = cv2.warpAffine(
            canvas, M, (28, 28), flags=cv2.INTER_LINEAR, borderValue=0
        )

    return canvas.astype(np.float32) / 255.0


def _encode_preview_base64(norm_28x28: np.ndarray) -> str:
    """Encode a normalized 28x28 float array as a PNG data URL for UI inspection."""
    img_u8 = np.clip(norm_28x28 * 255.0, 0, 255).astype(np.uint8)
    pil_img = Image.fromarray(img_u8, mode="L").resize(
        (56, 56), Image.Resampling.NEAREST
    )
    buf = io.BytesIO()
    pil_img.save(buf, format="PNG")
    encoded = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def segment_digits_from_bytes(image_bytes: bytes) -> List[SegmentedDigit]:
    """Full segmentation pipeline: grayscale -> threshold -> contours -> sort -> 28x28 MNIST crops."""
    gray = load_grayscale_image(image_bytes)
    binary, soft_fg = _binarize_for_mnist_polarity(gray)

    contours, _ = cv2.findContours(
        binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    img_h, img_w = binary.shape
    min_area = max(18.0, 0.00025 * img_h * img_w)

    candidate_boxes: List[Tuple[int, int, int, int]] = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        x, y, w, h = cv2.boundingRect(cnt)
        if area < min_area or h < 4 or w < 2:
            continue
        candidate_boxes.append((x, y, w, h))

    if not candidate_boxes:
        raise SegmentationError(
            "No valid digit contours found. Please write larger, clearer digits."
        )

    # Merge vertically aligned fragments (e.g., detached top bar of '5') before height filtering
    merged_boxes = _merge_vertically_aligned_boxes(candidate_boxes)
    max_h = max(b[3] for b in merged_boxes)
    merged_boxes = [b for b in merged_boxes if b[3] >= max(8, int(0.28 * max_h))]
    merged_boxes.sort(key=lambda b: b[0])

    if not merged_boxes:
        raise SegmentationError(
            "No valid digit contours found. Please write larger, clearer digits."
        )

    if len(merged_boxes) > 12:
        raise SegmentationError(
            f"Detected {len(merged_boxes)} separate regions, which exceeds the 12-digit limit or indicates noisy background clutter."
        )

    _check_touching_or_overlapping(binary, merged_boxes)

    segmented: List[SegmentedDigit] = []
    for idx, (x, y, w, h) in enumerate(merged_boxes):
        # Expand crop slightly (1px) within image bounds to retain soft anti-aliased edge
        x0 = max(0, x - 1)
        y0 = max(0, y - 1)
        x1 = min(img_w, x + w + 1)
        y1 = min(img_h, y + h + 1)
        crop = soft_fg[y0:y1, x0:x1]
        if int(crop.max()) < 30:
            crop = binary[y : y + h, x : x + w]
        norm_28 = _normalize_crop_to_mnist_28x28(crop)
        preview = _encode_preview_base64(norm_28)
        segmented.append(
            SegmentedDigit(
                index=idx,
                bbox=(int(x), int(y), int(w), int(h)),
                normalized_28x28=norm_28,
                preview_base64=preview,
            )
        )

    return segmented
