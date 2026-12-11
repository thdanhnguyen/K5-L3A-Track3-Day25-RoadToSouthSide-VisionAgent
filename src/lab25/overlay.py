"""Bước 6 — Visual overlay: Gold box (xanh lá) + Predicted box (đỏ)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GOLD_COLOR = (0, 200, 0)
PRED_COLOR = (230, 0, 0)


# -----------------------------------------------------------------------------
# Tác dụng: Đổi box từ thang toạ độ 0–1000 sang pixel thật của ảnh, chỉ để vẽ
#   overlay (không ảnh hưởng điểm). x nhân chiều rộng, y nhân chiều cao.
# Đầu vào: box — [xmin, ymin, xmax, ymax] thang 0–1000;
#          img_w, img_h — kích thước ảnh tính bằng pixel.
# Đầu ra: list[int] [x1, y1, x2, y2] pixel, đã cắt gọn trong khung
#   [0, img_w] x [0, img_h].
# -----------------------------------------------------------------------------
def norm1000_to_pixels(box, img_w: int, img_h: int) -> list[int]:
    """[xmin, ymin, xmax, ymax] 0–1000 -> pixel của ảnh kích thước (img_w, img_h)."""
    xmin, ymin, xmax, ymax = (float(v) for v in box)
    sizes = (img_w, img_h, img_w, img_h)
    return [min(max(int(round(v / 1000.0 * s)), 0), s)
            for v, s in zip((xmin, ymin, xmax, ymax), sizes)]


# -----------------------------------------------------------------------------
# Tác dụng: Lấy font mặc định của Pillow ở cỡ chữ mong muốn (Pillow cũ không
#   nhận tham số size thì dùng font bitmap mặc định).
# Đầu vào: size — cỡ chữ (pixel).
# Đầu ra: đối tượng font dùng cho ImageDraw.text.
# -----------------------------------------------------------------------------
def _font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


# -----------------------------------------------------------------------------
# Tác dụng: Vẽ một nhãn chữ trên nền màu (dùng cho "GOLD"/"PRED" và caption).
# Đầu vào: draw — ImageDraw; xy — góc trên trái (pixel); text — nội dung;
#          font — font chữ; bg — màu nền; fg — màu chữ (mặc định trắng).
# Đầu ra: không trả về; vẽ trực tiếp lên ảnh của draw.
# -----------------------------------------------------------------------------
def _label(draw, xy, text: str, font, bg, fg=(255, 255, 255)) -> None:
    x, y = xy
    l, t, r, b = draw.textbbox((x, y), text, font=font)
    pad = 3
    draw.rectangle([l - pad, t - pad, r + pad, b + pad], fill=bg)
    draw.text((x, y), text, fill=fg, font=font)


# -----------------------------------------------------------------------------
# Tác dụng: Vẽ gold box (xanh lá) và predicted box (đỏ) lên ảnh gốc kèm nhãn
#   GOLD/PRED và caption, lưu thành PNG cho thư mục submission/overlays/.
# Đầu vào: image_path — ảnh gốc; gold_box / pred_box — box 0–1000 hoặc None
#   (None thì bỏ qua); out_path — nơi lưu PNG; caption — chữ ghi chú (tuỳ chọn).
# Đầu ra: Path tới file PNG đã lưu (ảnh giữ nguyên kích thước gốc).
# -----------------------------------------------------------------------------
def draw_overlay(image_path, gold_box, pred_box, out_path, caption: str = "") -> Path:
    """Vẽ gold (xanh lá) và pred (đỏ) lên ảnh gốc, lưu PNG vào out_path.

    - gold_box / pred_box: box 0–1000 hoặc None (bỏ qua box None).
    - Độ dày nét tỉ lệ với kích thước ảnh (≥ 3 px), có nhãn "GOLD"/"PRED".
    - caption (tuỳ chọn) in ở góc trên trái trên nền đen.
    """
    # Bước 1: mở ảnh, RGB, giữ nguyên kích thước (cùng hệ toạ độ với gold box).
    with Image.open(image_path) as src:
        img = src.convert("RGB")
    w, h = img.size
    draw = ImageDraw.Draw(img)

    # Bước 2: độ dày nét và cỡ chữ tỉ lệ theo cạnh ngắn của ảnh.
    width = max(3, round(min(w, h) / 150))
    font = _font(max(12, round(min(w, h) / 30)))

    # Bước 3: vẽ từng box (gold trước, pred sau để pred nằm trên), bỏ qua None.
    for box, color, name in ((gold_box, GOLD_COLOR, "GOLD"), (pred_box, PRED_COLOR, "PRED")):
        if box is None:
            continue
        x1, y1, x2, y2 = norm1000_to_pixels(box, w, h)
        draw.rectangle([x1, y1, x2, y2], outline=color, width=width)
        text_h = draw.textbbox((0, 0), name, font=font)[3]
        label_y = y1 - text_h - width - 3 if y1 - text_h - width - 3 >= 0 else y1 + width + 3
        _label(draw, (x1 + width, label_y), name, font, bg=color)

    # Bước 4: caption góc trên trái, chữ trắng nền đen.
    if caption:
        _label(draw, (6, 6), caption, font, bg=(0, 0, 0))

    # Bước 5: tạo thư mục cha, lưu PNG, trả đường dẫn.
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, format="PNG")
    return out
