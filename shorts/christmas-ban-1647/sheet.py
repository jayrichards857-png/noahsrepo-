import sys, glob, os
from PIL import Image, ImageDraw
files = sys.argv[2:]; out = sys.argv[1]
W, H = 360, 640; cols = 4; rows = (len(files) + cols - 1) // cols
S = Image.new('RGB', (W * cols, H * rows), 'black'); d = ImageDraw.Draw(S)
for i, f in enumerate(files):
    im = Image.open(f).resize((W, H)); S.paste(im, ((i % cols) * W, (i // cols) * H))
    d.text(((i % cols) * W + 6, (i // cols) * H + 300), os.path.basename(f), fill='yellow')
S.save(out, quality=88)
