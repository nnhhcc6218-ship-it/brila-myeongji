import sys, glob
from PIL import Image
src, out, cols, tw = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
fs = sorted(glob.glob(src + '/*.png'))
ims = []
for f in fs:
    im = Image.open(f).convert('RGB')
    ims.append(im.resize((tw, int(im.height * tw / im.width))))
rowh = max(i.height for i in ims)
rows = (len(ims) + cols - 1) // cols
sh = Image.new('RGB', (cols * (tw + 8), rows * (rowh + 8)), '#333')
for n, im in enumerate(ims):
    sh.paste(im, ((n % cols) * (tw + 8), (n // cols) * (rowh + 8)))
sh.save(out)
print([f.split('/')[-1] for f in fs])
