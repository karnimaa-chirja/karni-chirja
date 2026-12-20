"""Gemini/ChatGPT की तस्वीर साइट में जोड़ें: कोने का ✦ निशान साफ़, 1920×1080, हल्की JPG।
Usage: python3 tools/add_img.py <src> <stem>   (stem जैसे devi/aavad)"""
import sys, cv2, numpy as np
from pathlib import Path
src, stem = sys.argv[1], sys.argv[2]
im = cv2.imread(src, cv2.IMREAD_COLOR)
h, w = im.shape[:2]
cx, cy, rx, ry = 0.959 * w, 0.926 * h, 0.0205 * w, 0.0365 * h  # Gemini का ✦ (नीचे-दाएँ)
pts = np.array([[cx, cy - ry], [cx + rx, cy], [cx, cy + ry], [cx - rx, cy]], np.int32)
m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [pts], 255); m = cv2.dilate(m, np.ones((5, 5), np.uint8), 2)
im = cv2.inpaint(im, m, 15, cv2.INPAINT_TELEA)
tw, th = (1920, 1080) if w / h > 1.2 else (1200, 1600)
s = max(tw / w, th / h); im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
y0, x0 = (im.shape[0] - th) // 2, (im.shape[1] - tw) // 2; im = im[y0:y0 + th, x0:x0 + tw]
out = Path(__file__).resolve().parent.parent / "assets/img" / (stem + ".jpg"); out.parent.mkdir(parents=True, exist_ok=True)
cv2.imwrite(str(out), im, [cv2.IMWRITE_JPEG_QUALITY, 86, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
cv2.imwrite(f"/home/claude/out/chk-{stem.replace('/', '-')}.jpg", cv2.resize(im, (480, 270)) if tw > th else cv2.resize(im, (300, 400)))
print("ok", out, im.shape)
