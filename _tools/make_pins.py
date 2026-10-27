"""Pinterest pins for the free templates -> 1000×1500 JPG (2:3).

    pip install pillow && python3 _tools/make_pins.py [out_dir]

Pass out_dir (e.g. the Design/Pinterest folder of the app project); default: _tools/pins-out/ (git-ignored).
Two layouts per template: "a" = both PDF pages under a big title, "b" = one page + what's inside.
Pin titles, descriptions and links live in Obsidian (Client Book → 04 Website → Pinterest Pins).
"""
import html, pathlib, subprocess, sys, tempfile
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_tools" / "pins-out"
BUILD = ROOT / "_tools" / ".pins-build"  # inside the repo so WebKit may read the images

PINS = [
    dict(slug="appointment-book", title="Printable Appointment Book", sub="Undated · daily + weekly pages",
         pages=["appointment-book-daily", "appointment-book-weekly"], tone=("#eef2ff", "#d9e1fd"),
         inside=["8 am – 8 pm in 30-min slots", "Client, service, phone, price", "Daily totals", "Weekly overview", "Letter & A4"]),
    dict(slug="client-record-card", title="Client Record Card Template", sub="For hair, nails, lashes & beauty",
         pages=["record-card", "visit-log"], tone=("#f3efff", "#e2d9fd"),
         inside=["Contact details & birthday", "Allergies & patch test", "Preferences & notes", "Visit log", "Letter & A4"]),
    dict(slug="nail-consultation-form", title="Nail Consultation Form", sub="For nail techs",
         pages=["nail-consultation", "nail-treatment-record"], tone=("#fff1ea", "#fddccc"),
         inside=["Health check", "Gel & acrylic reactions", "Shape, length & finish", "Consent & signature", "Treatment record"]),
    dict(slug="massage-intake-form", title="Massage Client Intake Form", sub="For massage therapists",
         pages=["massage-intake", "massage-session-notes"], tone=("#ebf7f0", "#d2eedd"),
         inside=["Health history", "Goals & pressure", "Focus areas", "Consent & signature", "SOAP session notes"]),
    dict(slug="facial-consultation-form", title="Facial Consultation Form", sub="For estheticians",
         pages=["facial-consultation", "facial-treatment-record"], tone=("#fdf3ea", "#f9e2cf"),
         inside=["Skin & health check", "Skincare routine", "Skin type & concerns", "Consent & signature", "Treatment record"]),
]

CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", sans-serif; -webkit-font-smoothing: antialiased; color: #141414; }
#f { width: 500px; height: 750px; position: relative; overflow: hidden; padding: 40px 34px 0; }
.badge { display: inline-block; background: #141414; color: #fff; font-size: 13px; font-weight: 800; letter-spacing: .12em; padding: 9px 14px; border-radius: 999px; }
h1 { font-size: 46px; line-height: 1.02; font-weight: 800; letter-spacing: -0.035em; margin-top: 18px; }
.sub { font-size: 20px; color: #4d5059; margin-top: 12px; letter-spacing: -0.01em; }
.page { position: absolute; width: 300px; border-radius: 6px; box-shadow: 0 24px 40px -18px rgba(20,20,40,.45), 0 0 0 1px rgba(20,20,40,.06); background: #fff; }
.foot { position: absolute; left: 0; right: 0; bottom: 0; height: 64px; background: #141414; color: #fff; display: flex; align-items: center; justify-content: space-between; padding: 0 26px; font-size: 18px; font-weight: 700; }
.foot img { width: 32px; height: 32px; border-radius: 8px; vertical-align: middle; margin-right: 10px; }
.foot span { color: #ffd27a; }
ul { list-style: none; position: absolute; right: 28px; top: 282px; width: 190px; display: grid; gap: 16px; }
li { font-size: 18px; font-weight: 600; line-height: 1.25; display: grid; grid-template-columns: 26px 1fr; letter-spacing: -0.01em; }
li::before { content: "✓"; color: #4a6fea; font-weight: 800; }
"""


def img(name):
    return f"../../assets/img/templates/{name}.jpg"


def layout_a(p):
    a, b = p["pages"]
    return f"""
<span class="badge">FREE PRINTABLE PDF</span>
<h1>{html.escape(p['title'])}</h1>
<p class="sub">{html.escape(p['sub'])}</p>
<img class="page" src="{img(b)}" style="left:178px; top:280px; width:320px; transform: rotate(6deg)">
<img class="page" src="{img(a)}" style="left:22px; top:266px; width:330px; transform: rotate(-4deg)">
<div class="foot"><div><img src="../../assets/icon.jpg">myclientbook.app</div><span>Free download →</span></div>"""


def layout_b(p):
    items = "".join(f"<li>{html.escape(i)}</li>" for i in p["inside"])
    return f"""
<span class="badge">FREE · NO SIGN-UP</span>
<h1>{html.escape(p['title'])}</h1>
<p class="sub">{html.escape(p['sub'])}</p>
<img class="page" src="{img(p['pages'][0])}" style="left:-24px; top:262px; width:300px; transform: rotate(-3deg)">
<ul>{items}</ul>
<div class="foot"><div><img src="../../assets/icon.jpg">myclientbook.app</div><span>Printable PDF →</span></div>"""


def main():
    BUILD.mkdir(exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp())
    renderer = tmp / "render_figure"
    subprocess.run(["xcrun", "swiftc", "-O", "-o", str(renderer), str(ROOT / "_tools" / "render_figure.swift")], check=True)
    for p in PINS:
        for v, body in (("a", layout_a(p)), ("b", layout_b(p))):
            bg = f"linear-gradient(170deg, {p['tone'][0]} 0%, {p['tone'][1]} 100%)"
            src = BUILD / f"{p['slug']}-{v}.html"
            src.write_text(f'<meta charset="utf-8"><style>{CSS}</style><div id="f" style="background:{bg}">{body}</div>')
            png = tmp / f"{src.stem}.png"
            subprocess.run([str(renderer), str(src), str(png), str(ROOT)], check=True)
            im = Image.open(png).convert("RGB").resize((1000, 1500), Image.LANCZOS)
            out = OUT / f"pin-{p['slug']}-{v}.jpg"
            im.save(out, quality=88, optimize=True, progressive=True)
            print(out.name)


if __name__ == "__main__":
    main()
