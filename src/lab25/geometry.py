"""Hình học box & thống kê. Hệ chuẩn duy nhất: [xmin, ymin, xmax, ymax] trong 0–1000."""
from __future__ import annotations

import math

from .constants import ABSTAIN_REASONS, BOX_AREA_MAX, BOX_AREA_MIN, DECISIONS


def iou(box_a, box_b) -> float:
    """IoU của 2 box [xmin, ymin, xmax, ymax] (cùng hệ toạ độ).

    - Trả 0.0 nếu một trong hai box là None / rỗng / suy biến (diện tích 0).
    - Kết quả nằm trong [0, 1].
    """
    boxes = []
    for box in (box_a, box_b):
        if not isinstance(box, (list, tuple)) or len(box) != 4:
            return 0.0
        if any(isinstance(v, bool) or not isinstance(v, (int, float))
               or not math.isfinite(v) for v in box):
            return 0.0
        x1, y1, x2, y2 = box
        if x2 <= x1 or y2 <= y1:
            return 0.0
        boxes.append((x1, y1, x2, y2))
    a, b = boxes
    intersection = max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(
        0.0, min(a[3], b[3]) - max(a[1], b[1]))
    union = ((a[2] - a[0]) * (a[3] - a[1])
             + (b[2] - b[0]) * (b[3] - b[1]) - intersection)
    return max(0.0, min(1.0, intersection / union))


def box_area_ratio(box) -> float:
    """Tỉ lệ diện tích box (0–1000) so với toàn ảnh."""
    x1, y1, x2, y2 = map(float, box)
    return max(0.0, x2 - x1) * max(0.0, y2 - y1) / 1_000_000.0


# -----------------------------------------------------------------------------
# Tác dụng: Kiểm tra một box chuẩn 0–1000 có hợp lệ không (dùng bởi
#   pipeline.enforce_consistency và prediction_errors).
# Đầu vào: box — kỳ vọng list/tuple [xmin, ymin, xmax, ymax] thang 0–1000.
# Đầu ra: list[str] các lỗi tìm thấy; [] nghĩa là box hợp lệ.
#   Sai số phần tử hoặc sai kiểu -> trả ngay 1 lỗi (không kiểm tiếp được).
#   Sai toạ độ / diện tích -> gom mọi lỗi rồi trả một lần.
# -----------------------------------------------------------------------------
def box_errors(box) -> list[str]:
    """Danh sách lỗi của một box chuẩn 0–1000 (rỗng = hợp lệ).

    Quy tắc (theo đề, Bước 5 – quy tắc 2):
      * đúng 4 số (int/float, không phải bool, không NaN)
      * 0 <= xmin < xmax <= 1000 và 0 <= ymin < ymax <= 1000
      * BOX_AREA_MIN < area_ratio < BOX_AREA_MAX
    """
    # Bước 1: phải là list/tuple đúng 4 phần tử.
    if not isinstance(box, (list, tuple)) or len(box) != 4:
        return [f"box must be a list of 4 numbers, got {box!r}"]

    # Bước 2: mỗi phần tử là số thật (bool là con của int nên phải loại riêng), không NaN.
    for v in box:
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
            return [f"box values must be finite numbers, got {box!r}"]

    errors: list[str] = []
    xmin, ymin, xmax, ymax = (float(v) for v in box)

    # Bước 3: thứ tự góc và nằm trong khung 0–1000.
    if not (0 <= xmin < xmax <= 1000):
        errors.append(f"x out of order or range: need 0 <= xmin < xmax <= 1000, got {xmin}, {xmax}")
    if not (0 <= ymin < ymax <= 1000):
        errors.append(f"y out of order or range: need 0 <= ymin < ymax <= 1000, got {ymin}, {ymax}")

    # Bước 4: tỉ lệ diện tích so với cả ảnh nằm trong (BOX_AREA_MIN, BOX_AREA_MAX).
    area = box_area_ratio(box)
    if not (BOX_AREA_MIN < area < BOX_AREA_MAX):
        errors.append(f"area ratio {area:.4f} not in ({BOX_AREA_MIN}, {BOX_AREA_MAX})")

    return errors


def prediction_errors(pred: dict) -> list[str]:
    """Kiểm tra schema + nhất quán abstain/box của 1 dòng prediction (rỗng = hợp lệ).

    Quy tắc 1: abstain == True  -> decision == "ABSTAIN", abstain_reason ∈ ABSTAIN_REASONS,
                                   box_norm1000 là None hoặc [].
    Quy tắc 2: abstain == False -> decision ∈ {APPROVE, REJECT}, abstain_reason là None,
                                   box_norm1000 hợp lệ theo box_errors().
    Cũng yêu cầu: image_id (str), category (str), latency_ms > 0, model_name (str).
    """
    if not isinstance(pred, dict):
        return ["prediction must be an object"]
    errors = []
    for field in ("image_id", "category", "model_name"):
        if not isinstance(pred.get(field), str):
            errors.append(f"{field} must be a string")
    latency = pred.get("latency_ms")
    if (isinstance(latency, bool) or not isinstance(latency, (int, float))
            or not math.isfinite(latency) or latency <= 0):
        errors.append("latency_ms must be a finite positive number")
    abstain = pred.get("abstain")
    decision = pred.get("decision")
    if type(abstain) is not bool:
        errors.append("abstain must be a boolean")
    elif abstain:
        if decision != "ABSTAIN":
            errors.append("abstaining prediction must have decision ABSTAIN")
        if pred.get("abstain_reason") not in ABSTAIN_REASONS:
            errors.append("abstain_reason is not valid")
        if "box_norm1000" not in pred or pred["box_norm1000"] not in (None, []):
            errors.append("abstaining prediction must have a null or empty box")
    else:
        if decision not in DECISIONS[:2]:
            errors.append("non-abstaining decision must be APPROVE or REJECT")
        if "abstain_reason" not in pred or pred["abstain_reason"] is not None:
            errors.append("non-abstaining prediction must have a null abstain_reason")
        errors.extend(box_errors(pred.get("box_norm1000")))
    return errors


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson score cho tỉ lệ k/n. n == 0 -> (0.0, 1.0)."""
    if (type(k) is not int or type(n) is not int or not 0 <= k <= n):
        raise ValueError("Wilson counts must be integers satisfying 0 <= k <= n")
    if isinstance(z, bool) or not isinstance(z, (int, float)) or not math.isfinite(z) or z <= 0:
        raise ValueError("z must be finite and positive")
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    z2 = z * z
    denominator = 1 + z2 / n
    center = (p + z2 / (2 * n)) / denominator
    margin = z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / denominator
    return (max(0.0, center - margin), min(1.0, center + margin))
