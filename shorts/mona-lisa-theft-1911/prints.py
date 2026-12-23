# Tones the raw engine renders like old silver prints: warm greys, soft highlights, grain, a little fading at the edges.
import numpy as np
from PIL import Image, ImageFilter
def tone(src, dst, size, paper=(0.95, 0.89, 0.77), ink=(0.16, 0.105, 0.06), seed=1):
    im = Image.open(src).convert('RGB').resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.7)); a = np.asarray(im, np.float32) / 255
    L = a @ np.array([0.35, 0.5, 0.15], np.float32); lo, hi = np.percentile(L, [1, 98.5]); L = np.clip((L - lo) / (hi - lo), 0, 1); L = L * L * (3 - 2 * L) * 0.45 + L * 0.55
    H, W = L.shape; r = np.random.default_rng(seed); g = np.asarray(Image.fromarray((r.normal(0, 1, (H, W)) * 40 + 128).clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255 - 0.5; L = np.clip(L + g * 0.16, 0, 1)
    y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; v = np.clip((np.maximum(abs(x), abs(y)) - 0.8) / 0.2, 0, 1) ** 2; L = L + (0.75 - L) * 0.28 * v
    out = np.array(ink) * (1 - L[..., None]) + np.array(paper) * L[..., None]; Image.fromarray((np.clip(out, 0, 1) * 255).astype('uint8')).save(dst, quality=92)
for i in (0, 1): tone(f'mug{i}_raw.png', f'mug{i}.jpg', (732, 1000), seed=i + 2)
tone('album_raw.png', 'album.jpg', (1080, 1080), seed=9)
