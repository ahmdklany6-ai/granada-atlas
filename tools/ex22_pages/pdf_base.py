"""The owner's own base map as the ground of the west-corner drawings (owner, 2 Dec 2026: "make the maps on this map" — the A1 sheet
"Granada, 1:25,000", 00_granada_base_metro_A1_1-25000.pdf, one 300 ppi raster of 9,933 × 7,016 px; the PDF is the owner's and is NOT
committed: pass its path in BASE_PDF).
Registration (found by matching the OSM streets of data/ex22/frame_NW.json against the sheet, normalised cross-correlation, best
score 0.66 at exactly 1:25,000): the image pixel (2751, 4796) is EPSG:25830 (440950, 4110900); 300 ppi at 1:25,000 is 0.4724 px a
metre, north up. A drawing places the sheet under itself with one affine warp (three control points), so both 2D plans and the
axonometric ground (a parallel projection keeps the ground plane affine) take it.
Not part of the site or of the tests."""
import os, subprocess, tempfile
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

PPM = 300 / 25.4 / 25.0
X0, Y0, PX0, PY0 = 440950.0, 4110900.0, 2751.0, 4796.0


def world_to_sheet(x, y): return (PX0 + (x - X0) * PPM, PY0 + (Y0 - y) * PPM)


_IMG = None
def sheet():
    """the sheet's raster (extracted once from BASE_PDF into BASE_CACHE or a temp folder)"""
    global _IMG
    if _IMG is not None: return _IMG
    pdf = os.environ.get('BASE_PDF'); cache = os.environ.get('BASE_CACHE') or tempfile.gettempdir()
    jpg = os.path.join(cache, 'base_sheet-000.jpg')
    if not os.path.exists(jpg): subprocess.run(['pdfimages', '-j', '-f', '1', '-l', '1', pdf, os.path.join(cache, 'base_sheet')], check=True)
    import cv2
    _IMG = cv2.GaussianBlur(np.array(Image.open(jpg).convert('RGB')), (0, 0), 0.75)   # soften the raster's stair-steps before it is enlarged
    return _IMG


def enabled(): return bool(os.environ.get('BASE_PDF'))


def warp(size, to_canvas, lighten=0.0, pts=((441000, 4110000), (442000, 4110000), (441000, 4111000))):
    """the sheet warped onto a canvas of `size` (w, h); to_canvas(x, y) -> canvas pixel of a ground point. lighten 0–1 fades it to white"""
    import cv2
    src = np.float32([world_to_sheet(*p) for p in pts]); dst = np.float32([to_canvas(*p) for p in pts])
    M = cv2.getAffineTransform(src, dst)
    out = cv2.warpAffine(sheet(), M, size, flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
    if lighten: out = (out.astype(np.float32) * (1 - lighten) + 255 * lighten).astype(np.uint8)
    return Image.fromarray(out)
