# Folio 5 · original prototype

Historical source for the first design with a Plugable hub, wall adapter, separate tray, deck and optional cover. This requires an external power supply. For the laptop-powered Sabrent rack use Folio R2 on the main branch.

The original macOS build uses uv, Bambu Studio, Blender and Poppler. Run from this folder.

```sh
mkdir -p Folio/Images Folio/Print output/pdf tmp/pdfs
uv run --python 3.13 Folio/CAD/folio.py
uv run --python 3.13 Folio/Checks/routes.py
python3 work/presets.py
bash work/slice.sh Gauge Tray Deck Hood
python3 Folio/Checks/plates.py
blender --background --factory-startup --python work/photo.py
blender --background --factory-startup --python work/extras.py
uv venv --python 3.13
uv pip install reportlab pillow
bash work/book.sh
```
