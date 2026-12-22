# Turns the two raw renders of the explosions into sepia, grainy, archive-style prints (they are illustrations, not photographs).
import numpy as np
from PIL import Image, ImageFilter
for k in 'hn':
    im = Image.open(f'print_{k}_raw.jpg').convert('L').filter(ImageFilter.GaussianBlur(1.1)); a = np.asarray(im, np.float32) / 255
    lo, hi = np.percentile(a, [1, 99]); a = np.clip((a - lo) / (hi - lo), 0, 1) ** 1.05; r = np.random.default_rng(1945)
    g = r.normal(0, 1, a.shape); g = np.asarray(Image.fromarray(((g * 20) + 128).clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.9)), np.float32) / 255 - 0.5; a = np.clip(a * 0.86 + 0.07 + g * 0.22, 0, 1)
    h, w = a.shape; y, x = np.mgrid[0:h, 0:w]; v = 1 - 0.45 * np.clip(np.hypot((x / w - 0.5) * 1.5, (y / h - 0.5) * 1.5) - 0.35, 0, 1); a *= v
    for _ in range(26): xx = int(r.integers(0, w)); y0 = int(r.integers(0, h - 80)); a[y0:y0 + int(r.integers(8, 80)), xx:xx + 1] += 0.14
    a = np.clip(a, 0, 1); c = np.stack([a * 0.97 + 0.03, a * 0.90 + 0.03, a * 0.76 + 0.03], -1); Image.fromarray((np.clip(c, 0, 1) * 255).astype('uint8')).save(f'print_{k}.jpg', quality=90)
