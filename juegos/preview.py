"""Vista previa: python3 preview.py archivo.pdf 1,2,5-7 [dpi] -> hoja de contacto en scratchpad."""
import sys, subprocess, glob, os, tempfile
from PIL import Image
pdf, spec = sys.argv[1], sys.argv[2]; dpi = sys.argv[3] if len(sys.argv) > 3 else '40'
pages = []
for part in spec.split(','):
    if '-' in part: a, b = part.split('-'); pages += range(int(a), int(b)+1)
    else: pages.append(int(part))
out = '/tmp/claude-0/-home-user-ModoLibro/b76d6e1e-5398-56bb-8225-8d16d1240ddd/scratchpad/prev.png'
with tempfile.TemporaryDirectory() as d:
    ims = []
    for p in pages:
        subprocess.run(['pdftoppm', '-r', dpi, '-png', '-f', str(p), '-l', str(p), pdf, f'{d}/p{p:04d}'], check=True)
    for f in sorted(glob.glob(d + '/*.png')): ims.append(Image.open(f).convert('RGB'))
    cols = min(len(ims), int(sys.argv[4]) if len(sys.argv) > 4 else 4)
    W = max(i.size[0] for i in ims); H = max(i.size[1] for i in ims); rows = (len(ims)+cols-1)//cols
    s = Image.new('RGB', (W*cols, H*rows), 'white')
    for k, i in enumerate(ims): s.paste(i, ((k % cols)*W, (k//cols)*H))
    s.save(out)
print(out, s.size)
