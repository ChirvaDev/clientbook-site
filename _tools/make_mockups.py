"""iPhone mockups -> assets/mockups/<name>.webp + .png/.jpg for the home page.

    pip install pillow && python3 _tools/make_mockups.py

Put source images into _tools/mockups-src/ (the file name becomes the mockup name):
- with a transparent background (iPhone already drawn) -> .webp + .png, use {% include phone.html framed="<name>" %}
- raw screenshot without a device                      -> .webp + .jpg, use {% include phone.html shot="<name>" %}
"""
import pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_tools" / "mockups-src"
OUT = ROOT / "assets" / "mockups"
WIDTH = 600  # 2x for the largest slot (~300px)

OUT.mkdir(parents=True, exist_ok=True)
for path in sorted(SRC.glob("*")):
    if path.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        continue
    im = Image.open(path)
    framed = im.mode in ("RGBA", "LA") and im.getchannel("A").getextrema()[0] < 255
    im = im.convert("RGBA" if framed else "RGB")
    im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
    im.save(OUT / f"{path.stem}.webp", quality=84, method=6)
    if framed:
        im.save(OUT / f"{path.stem}.png", optimize=True)
    else:
        im.save(OUT / f"{path.stem}.jpg", quality=84, optimize=True, progressive=True)
    print(path.name, "->", "framed" if framed else "shot", im.size)
