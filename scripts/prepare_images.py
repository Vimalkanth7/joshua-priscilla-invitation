#!/usr/bin/env python3
"""Prepare scene artwork: take 2x-upscaled PNGs, scale to 1620 px wide, sharpen lightly, extend each
picture top/bottom (soft mirrored / colour-wash continuation of its own edges) to a 0.42-aspect canvas
so the full width of every picture shows on any phone, add fine grain, save WebP, and write layout.json
(where the original picture sits inside the canvas, as fractions)."""
import cv2, numpy as np, os, json, sys
SRC = sys.argv[1]            # folder with NAME_x2.png
OUT = sys.argv[2]            # assets folder
W = 1620; TARGET = 0.42; HT = round(W / TARGET)
rng = np.random.default_rng(11)

def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

def make_ext(img, n, side, method, wash=None):
    if n <= 0: return np.zeros((0, img.shape[1], 3), np.float32)
    h = img.shape[0]
    if method == 'replicate':
        strip = img[4:20] if side == 'top' else img[-20:-4]
        row = strip.mean(axis=0, keepdims=True); mean = row.mean(axis=1, keepdims=True)
        if wash is not None: mean = np.array(wash, np.float32).reshape(1, 1, 3)   # BGR colour the edge melts into
        row = cv2.GaussianBlur(row, (0, 0), sigmaX=70, sigmaY=0.1)
        d0 = np.arange(n, dtype=np.float32); d0 = (n - 1 - d0) if side == 'top' else d0
        w2 = smooth(d0 / n)[:, None, None]
        ext = row * (1 - w2) + mean * w2
    else:
        src = img[:min(n, h)][::-1] if side == 'top' else img[-min(n, h):][::-1]
        ext = src
        while ext.shape[0] < n: ext = np.vstack([ext, ext[::-1]]) if side == 'bot' else np.vstack([ext[::-1], ext])
        ext = ext[-n:] if side == 'top' else ext[:n]
    d = np.arange(n, dtype=np.float32); d = (n - 1 - d) if side == 'top' else d
    w = smooth(d / min(420, n))[:, None, None]
    return cv2.GaussianBlur(ext, (0, 0), 5) * (1 - w) + cv2.GaussianBlur(ext, (0, 0), 48) * w

def sharpen(img):
    b = cv2.GaussianBlur(img, (0, 0), 1.1); return np.clip(cv2.addWeighted(img, 1.25, b, -0.25, 0), 0, 255)

def build(name, out, top_share, top_m, bot_m, layout, wash=None):
    src = cv2.imread(os.path.join(SRC, name + '_x2.png')).astype(np.float32)
    h0 = round(src.shape[0] * W / src.shape[1])
    img = sharpen(cv2.resize(src, (W, h0), interpolation=cv2.INTER_LANCZOS4))
    extra = max(0, HT - h0); top = round(extra * top_share); bot = extra - top
    canvas = np.vstack([make_ext(img, top, 'top', top_m), img, make_ext(img, bot, 'bot', bot_m, wash)])
    canvas = canvas + rng.normal(0, 1.1, canvas.shape[:2])[..., None]
    cv2.imwrite(os.path.join(OUT, out), np.clip(canvas, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 86])
    layout[name] = {'top': round(top / canvas.shape[0], 4), 'h': round(h0 / canvas.shape[0], 4), 'canvasAspect': round(W / canvas.shape[0], 4)}
    print(out, canvas.shape, 'top', top, 'bot', bot, os.path.getsize(os.path.join(OUT, out)) // 1024, 'KB')

def cutout(name, out):
    """white-background painting -> transparent WebP, cropped to its own outline (colour-to-alpha)"""
    x = cv2.imread(os.path.join(SRC, name + '_x2.png')).astype(np.float32)
    alpha = np.clip(((255 - x.min(axis=2)) / 255.0 - 0.045) * 1.12, 0, 1)
    a = np.maximum(alpha, 1e-3)[..., None]
    col = np.clip((x - 255 * (1 - a)) / a, 0, 255)
    ys, xs = np.where(alpha > 0.06); m = 24
    y0, y1, x0, x1 = max(ys.min() - m, 0), min(ys.max() + m, alpha.shape[0]), max(xs.min() - m, 0), min(xs.max() + m, alpha.shape[1])
    o = np.dstack([col, (alpha * 255)[..., None]])[y0:y1, x0:x1].astype(np.uint8)
    o = cv2.resize(o, (round(o.shape[1] * 1200 / max(o.shape[:2])), round(o.shape[0] * 1200 / max(o.shape[:2]))), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(OUT, out), o, [cv2.IMWRITE_WEBP_QUALITY, 86]); print(out, o.shape, os.path.getsize(os.path.join(OUT, out)) // 1024, 'KB')

if __name__ == '__main__':
    layout = {}
    build('gate',        'gate.webp',        0.45, 'mirror',    'replicate', layout)
    build('doors',       'doors.webp',       0.40, 'mirror',    'replicate', layout)
    build('altar',       'altar.webp',       0.10, 'replicate', 'replicate', layout, wash=(206, 232, 246))
    build('aisle',       'aisle.webp',       0.45, 'mirror',    'mirror',    layout)
    build('rings',       'rings.webp',       0.60, 'mirror',    'replicate', layout)
    build('procession',  'procession.webp',  0.45, 'mirror',    'mirror',    layout)
    build('floral',      'floral.webp',      0.40, 'replicate', 'replicate', layout)
    build('frame',       'frame.webp',       0.50, 'mirror',    'replicate', layout)
    cutout('watercolor', 'watercolor.webp')
    json.dump(layout, open(os.path.join(OUT, 'layout.json'), 'w'), indent=1)
