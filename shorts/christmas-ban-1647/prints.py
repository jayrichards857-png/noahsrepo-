# Cuts the raw render of Old Father Christmas into a woodcut-style print: black outlines, hatching by tone, uneven ink on paper.
import numpy as np
from PIL import Image, ImageFilter
im = Image.open('print_x_raw.png').convert('RGB'); W, H = im.size; L = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255
lo, hi = np.percentile(L, [2, 96]); L = np.clip((L - lo) / (hi - lo), 0, 1); r = np.random.default_rng(1652)
y, x = np.mgrid[0:H, 0:W].astype(np.float32); w = np.asarray(Image.fromarray((r.random((H // 24 + 1, W // 24 + 1)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC), np.float32) / 255 - 0.5
def lines(a, p, wob): u = (x * np.cos(a) + y * np.sin(a) + wob * w) / p; return np.abs((u % 1) - 0.5) * 2
ink = np.zeros((H, W)); ink = np.maximum(ink, (lines(1.25, 11, 14) > 0.36 + 1.1 * L) * 1.0); ink = np.maximum(ink, ((lines(-0.6, 12, 14) > 0.62 + 1.4 * L)) * 1.0); ink = np.maximum(ink, (L < 0.10) * (lines(1.25, 11, 14) > 0.12))
c = np.asarray(im.filter(ImageFilter.GaussianBlur(1.4)), np.float32) / 255; e = np.zeros((H, W))
for k in range(3): gx = np.abs(np.roll(c[..., k], 2, 1) - np.roll(c[..., k], -2, 1)); gy = np.abs(np.roll(c[..., k], 2, 0) - np.roll(c[..., k], -2, 0)); e = np.maximum(e, np.hypot(gx, gy))
E = np.asarray(Image.fromarray(((e > 0.13) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1)), np.float32) / 255; ink = np.maximum(ink, E > 0.45)
ink = np.asarray(Image.fromarray((ink * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.3)), np.float32) / 255; g = r.normal(0, 1, (H, W)); g = np.asarray(Image.fromarray((g * 40 + 128).clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255 - 0.5; ink = np.clip((ink + g * 0.9 - 0.42) * 5, 0, 1) * 0.92
p = np.array([0.925, 0.86, 0.70]); k = np.array([0.13, 0.085, 0.05]); out = p * (1 - ink[..., None]) + k * ink[..., None]; Image.fromarray((np.clip(out, 0, 1) * 255).astype('uint8')).resize((836, 800), Image.LANCZOS).save('print_x.jpg', quality=92)
