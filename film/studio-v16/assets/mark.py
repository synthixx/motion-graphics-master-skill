"""mark.py <logo on black.png>: the SX mark with a clean edge, from the owner's own 500 px picture. Nothing is drawn: the edge is taken at 6x, and colours at the edge come from just inside it."""
import sys
from pathlib import Path
import cv2, numpy as np
src = cv2.imread(sys.argv[1]).astype(np.float32); K = 6; big = cv2.resize(src, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC).clip(0, 255)
solid = (cv2.GaussianBlur(big.max(2), (0, 0), 4) > 8).astype(np.uint8); n, lab, stat, _ = cv2.connectedComponentsWithStats(solid); solid = np.isin(lab, [i for i in range(1, n) if stat[i, 4] > 4000]).astype(np.uint8)
n, lab, stat, _ = cv2.connectedComponentsWithStats(1 - solid); solid[np.isin(lab, [i for i in range(1, n) if stat[i, 4] < 6000])] = 1                                   # specks and pinholes
solid = cv2.erode(solid, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))                 # the dark ring a black ground leaves around it
soft = cv2.GaussianBlur(solid.astype(np.float32), (0, 0), 18); alpha = ((soft - .46) * 16 + .5).clip(0, 1)
inside = cv2.erode(solid, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))).astype(np.float32); c, w = big * inside[..., None], inside.copy(); out = c.copy(); have = inside > 0
for s in (6, 12, 24, 48):
    a, b = cv2.GaussianBlur(c, (0, 0), s), cv2.GaussianBlur(w, (0, 0), s); new = ~have & (b > 1e-3); out[new] = (a / np.maximum(b, 1e-6)[..., None])[new]; have |= new
smooth = cv2.bilateralFilter(out.astype(np.float32), 0, 18, 7); y, x = np.where(alpha > 0); y0, y1, x0, x1 = y.min() - 24, y.max() + 24, x.min() - 24, x.max() + 24
png = np.dstack([smooth, alpha * 255])[y0:y1, x0:x1].clip(0, 255).astype(np.uint8); cv2.imwrite(str(Path(__file__).parent / "synthixx-sx.png"), png); print(png.shape)
