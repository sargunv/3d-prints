set -e
.venv/bin/python work/book.py
pdftoppm -scale-to 780 -png Folio/Folio-5.pdf tmp/pdfs/check
.venv/bin/python - <<'PY'
from PIL import Image
im=Image.new('RGB',(4*342,2*445),(222,223,221))
for i in range(7):
 p=Image.open(f'tmp/pdfs/check-{i+1}.png');p.thumbnail((338,441));im.paste(p,(i%4*342,i//4*445))
im.save('work/proof.png')
PY
