"""Generate printable client templates -> assets/downloads/*.pdf

    pip install reportlab && python3 _tools/make_pdfs.py

Letter (US/Canada) and A4 (UK/Australia/elsewhere), portrait.
While app_store_id in _config.yml is empty the footer only says "Free template from myclientbook.app".
After release, set app_store_id (and app_store_pt) and run this again: each page gets a small QR code
to the App Store (ct=pdf-<template>).
"""
import pathlib, re
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter, A4
from reportlab.pdfgen import canvas
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "downloads"

INK = HexColor("#141414")
MUTED = HexColor("#6b6e76")
LINE = HexColor("#d8d6d0")
ACCENT = HexColor("#4a6fea")
SOFT = HexColor("#f3f2ee")

config = (ROOT / "_config.yml").read_text()
APP_ID = re.search(r'^app_store_id:\s*"(\d*)"', config, re.M).group(1)
PT = re.search(r'^app_store_pt:\s*"(\d*)"', config, re.M).group(1)


def store_url(ct):
    url = f"https://apps.apple.com/app/apple-store/id{APP_ID}"
    return url + (f"?pt={PT}&ct={ct}&mt=8" if PT else "")


def qr(c, url, x, y, size):
    w = QrCodeWidget(url, barLevel="M")
    x0, y0, x1, y1 = w.getBounds()
    d = Drawing(size, size, transform=[size / (x1 - x0), 0, 0, size / (y1 - y0), 0, 0])
    d.add(w)
    renderPDF.draw(d, c, x, y)


def footer(c, W, M, ct):
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 8)
    c.drawString(M, 22, "Free template from myclientbook.app")
    if APP_ID:
        qs = 34
        qr(c, store_url(ct), W - M - qs, 10, qs)
        c.drawRightString(W - M - qs - 6, 27, "Keep client cards on your phone —")
        c.setFont("Helvetica-Bold", 8)
        c.drawRightString(W - M - qs - 6, 17, "Client Book for iPhone")


def title(c, W, H, M, text, sub):
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(M, H - M - 16, text)
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 9.5)
    c.drawString(M, H - M - 32, sub)


def section(c, M, W, y, text):
    """Section label with a thin accent rule. Returns the y below it."""
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(M, y, text.upper())
    c.setStrokeColor(ACCENT)
    c.setLineWidth(0.8)
    c.line(M + c.stringWidth(text.upper(), "Helvetica-Bold", 9) + 8, y + 3, W - M, y + 3)
    return y - 22


def field(c, x, y, w, label, h=22):
    """Label above a write-in line."""
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 8)
    c.drawString(x, y, label)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.7)
    c.line(x, y - h + 6, x + w, y - h + 6)


def box(c, x, y, w, h, label):
    """Label above an open writing box (y = top)."""
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 8)
    c.drawString(x, y, label)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.7)
    c.roundRect(x, y - h - 4, w, h, 5, stroke=1, fill=0)


def checks(c, x, y, label, options):
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 8)
    c.drawString(x, y, label)
    x += c.stringWidth(label, "Helvetica", 8) + 10
    c.setFillColor(INK)
    c.setFont("Helvetica", 9)
    for o in options:
        c.setStrokeColor(MUTED)
        c.setLineWidth(0.7)
        c.rect(x, y - 1, 8, 8, stroke=1, fill=0)
        c.drawString(x + 12, y, o)
        x += 12 + c.stringWidth(o, "Helvetica", 9) + 16


def card_page(c, size):
    W, H = size
    M = 40
    G = 18  # gap between columns
    title(c, W, H, M, "Client Record Card",
          "Keep one card per client. Update it at every visit and keep it somewhere private.")
    y = H - M - 70
    col = (W - 2 * M - G) / 2

    y = section(c, M, W, y, "Client details")
    field(c, M, y, W - 2 * M, "Full name")
    y -= 34
    field(c, M, y, col, "Phone")
    field(c, M + col + G, y, col, "Email")
    y -= 34
    field(c, M, y, col, "Birthday")
    field(c, M + col + G, y, col, "First visit")
    y -= 34
    field(c, M, y, W - 2 * M, "Address")
    y -= 32
    checks(c, M, y, "Preferred contact", ["Call", "Text", "Email"])
    checks(c, M + col + G, y, "OK to send reminders", ["Yes", "No"])
    y -= 26
    field(c, M, y, W - 2 * M, "How did you hear about us?")
    y -= 44

    y = section(c, M, W, y, "Health & safety")
    field(c, M, y, W - 2 * M, "Allergies or sensitivities (products, latex, fragrance…)")
    y -= 34
    field(c, M, y, W - 2 * M, "Health notes relevant to treatments (skin or scalp conditions, medication, pregnancy…)")
    y -= 34
    field(c, M, y, col * 0.62, "Patch test date")
    field(c, M + col * 0.62 + G, y, col * 0.75, "Product")
    field(c, M + col * 1.37 + 2 * G, y, W - 2 * M - col * 1.37 - 2 * G, "Result")
    y -= 44

    y = section(c, M, W, y, "Preferences")
    field(c, M, y, W - 2 * M, "Usual services")
    y -= 34
    field(c, M, y, W - 2 * M, "Products, colors, shapes or styles they like")
    y -= 34
    field(c, M, y, W - 2 * M, "Things to avoid")
    y -= 40
    box(c, M, y, W - 2 * M, 72, "Notes (personality, family, what you talked about — anything that helps next time)")
    y -= 104

    c.setFillColor(MUTED)
    c.setFont("Helvetica-Oblique", 8.5)
    c.drawString(M, y, "I confirm the information above is correct and I'll let you know if anything changes.")
    y -= 30
    field(c, M, y, col, "Client signature")
    field(c, M + col + G, y, col * 0.55, "Date")
    footer(c, W, M, "pdf-record-card")


def log_table(c, M, W, y, cols, bottom=50, rh=30):
    """Write-in table from y down to the footer: header row + empty rows."""
    tw = W - 2 * M
    rows = int((y - 20 - bottom) // rh)
    c.setFillColor(SOFT)
    c.roundRect(M, y - 18, tw, 22, 4, stroke=0, fill=1)
    x = M
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 8.5)
    for name, frac in cols:
        c.drawString(x + 6, y - 11, name)
        x += tw * frac
    y -= 18
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    top = y
    for r in range(rows + 1):
        c.line(M, y - r * rh, M + tw, y - r * rh)
    x = M
    for name, frac in cols[:-1]:
        x += tw * frac
        c.line(x, top, x, top - rows * rh)


def log_page(c, size):
    W, H = size
    M = 40
    title(c, W, H, M, "Visit Log", "One row per visit: what you did, what you used and what to remember next time.")
    y = H - M - 62
    field(c, M, y, (W - 2 * M) * 0.6, "Client name")
    y -= 38
    log_table(c, M, W, y, [("Date", 0.12), ("Service", 0.22), ("Products / formula", 0.30), ("Price", 0.10), ("Notes for next time", 0.26)])
    footer(c, W, M, "pdf-record-card")


def checkgrid(c, x, y, w, ncols, items, rh=17):
    """Checkboxes laid out in columns. Returns the y below the grid."""
    cw = w / ncols
    c.setFont("Helvetica", 9)
    for i, item in enumerate(items):
        cx = x + (i % ncols) * cw
        cy = y - (i // ncols) * rh
        c.setStrokeColor(MUTED)
        c.setLineWidth(0.7)
        c.rect(cx, cy - 1, 8, 8, stroke=1, fill=0)
        c.setFillColor(INK)
        c.drawString(cx + 12, cy, item)
    return y - ((len(items) + ncols - 1) // ncols) * rh


def nail_consult_page(c, size):
    W, H = size
    M = 40
    G = 18
    title(c, W, H, M, "Nail Client Consultation Form",
          "Fill in before the first appointment. Tell your nail tech if anything changes.")
    y = H - M - 70
    col = (W - 2 * M - G) / 2

    y = section(c, M, W, y, "Client details")
    field(c, M, y, W - 2 * M, "Full name")
    y -= 34
    field(c, M, y, col, "Phone")
    field(c, M + col + G, y, col, "Email")
    y -= 34
    field(c, M, y, col, "Birthday")
    field(c, M + col + G, y, col, "First visit")
    y -= 32
    checks(c, M, y, "Preferred contact", ["Call", "Text", "Email"])
    checks(c, M + col + G, y, "OK to send reminders", ["Yes", "No"])
    y -= 36

    y = section(c, M, W, y, "Health check")
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 8)
    c.drawString(M, y, "Do you have, or have you recently had, any of these? Tick all that apply.")
    y -= 18
    y = checkgrid(c, M, y, W - 2 * M, 2, [
        "Nail or skin infection (fungal, bacterial)",
        "Cuts, swelling or broken skin near the nails",
        "Eczema, psoriasis or dermatitis on hands/feet",
        "Very thin, weak, bitten or lifting nails",
        "Diabetes",
        "Poor circulation",
        "Recent nail injury or surgery",
        "Pregnancy",
    ])
    y -= 10
    field(c, M, y, W - 2 * M, "Allergies or sensitivities (acrylates / HEMA, latex, adhesives, fragrance, other)")
    y -= 34
    field(c, M, y, W - 2 * M, "Medication or other health notes your nail tech should know")
    y -= 32
    checks(c, M, y, "Ever had itching, redness or swelling after gel or acrylic?", ["Yes", "No"])
    y -= 26
    field(c, M, y, W - 2 * M, "If yes, what happened and which product")
    y -= 44

    y = section(c, M, W, y, "Nail history & lifestyle")
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 8)
    c.drawString(M, y, "What's on your nails now?")
    y -= 18
    y = checkgrid(c, M, y, W - 2 * M, 4, ["Natural", "Regular polish", "Gel polish", "Builder gel / BIAB",
                                          "Acrylic", "Dip powder", "Press-ons", "Other"])
    y -= 10
    field(c, M, y, col, "Last nail service (when)")
    field(c, M + col + G, y, col, "Removed by a pro?  Yes / No")
    y -= 32
    checks(c, M, y, "Hands often in water, cleaning products or chemicals?", ["Yes", "No"])
    y -= 26
    field(c, M, y, W - 2 * M, "Work, hobbies or sports that are hard on your nails")
    footer(c, W, M, "pdf-nail-form")


def nail_prefs_page(c, size):
    W, H = size
    M = 40
    G = 18
    title(c, W, H, M, "Nail Preferences & Treatment Record",
          "What the client likes, their consent, and a log of every appointment.")
    y = H - M - 62
    col = (W - 2 * M - G) / 2
    field(c, M, y, (W - 2 * M) * 0.6, "Client name")
    y -= 40

    y = section(c, M, W, y, "Preferences")
    checks(c, M, y, "Shape", ["Square", "Squoval", "Round", "Oval", "Almond", "Coffin", "Stiletto"])
    y -= 22
    checks(c, M, y, "Length", ["Natural", "Short", "Medium", "Long", "Extra long"])
    y -= 22
    checks(c, M, y, "Finish", ["Glossy", "Matte", "Chrome", "Glitter", "Nail art"])
    y -= 26
    field(c, M, y, W - 2 * M, "Colors and designs they love")
    y -= 34
    field(c, M, y, W - 2 * M, "Things to avoid (shapes, colors, cuticle work, filing…)")
    y -= 44

    y = section(c, M, W, y, "Client consent")
    c.setFillColor(MUTED)
    c.setFont("Helvetica-Oblique", 8.5)
    c.drawString(M, y, "My answers are correct to the best of my knowledge. I'll tell my nail tech about any changes to my health")
    c.drawString(M, y - 12, "or any reaction after a treatment, and I understand that following aftercare advice helps my nails last.")
    y -= 40
    field(c, M, y, col, "Client signature")
    field(c, M + col + G, y, col * 0.55, "Date")
    y -= 44

    y = section(c, M, W, y, "Treatment record")
    log_table(c, M, W, y + 6, [("Date", 0.12), ("Service", 0.21), ("Products / colors", 0.29), ("Price", 0.10), ("Notes for next time", 0.28)])
    footer(c, W, M, "pdf-nail-form")


def contact_block(c, M, W, y, col, G, extra):
    """Client details shared by the consultation forms. extra = label of the 2nd field in the 3rd row."""
    y = section(c, M, W, y, "Client details")
    field(c, M, y, W - 2 * M, "Full name")
    y -= 34
    field(c, M, y, col, "Phone")
    field(c, M + col + G, y, col, "Email")
    y -= 34
    field(c, M, y, col, "Birthday")
    field(c, M + col + G, y, col, extra)
    y -= 32
    checks(c, M, y, "Preferred contact", ["Call", "Text", "Email"])
    checks(c, M + col + G, y, "OK to send reminders", ["Yes", "No"])
    return y - 36


def note(c, M, y, text):
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 8)
    c.drawString(M, y, text)
    return y - 18


def consent(c, M, W, y, col, G, lines):
    y = section(c, M, W, y, "Client consent")
    c.setFillColor(MUTED)
    c.setFont("Helvetica-Oblique", 8.5)
    for i, line in enumerate(lines):
        c.drawString(M, y - 12 * i, line)
    y -= 12 * len(lines) + 28
    field(c, M, y, col, "Client signature")
    field(c, M + col + G, y, col * 0.55, "Date")
    return y - 44


def massage_intake_page(c, size):
    W, H = size
    M = 40
    G = 18
    title(c, W, H, M, "Massage Client Intake Form",
          "Please fill in before your first session. Your answers help your therapist keep the massage safe.")
    y = H - M - 70
    col = (W - 2 * M - G) / 2
    y = contact_block(c, M, W, y, col, G, "Emergency contact (name & phone)")

    y = section(c, M, W, y, "Health history")
    y = note(c, M, y, "Do you have, or have you had, any of these? Tick all that apply.")
    y = checkgrid(c, M, y, W - 2 * M, 3, [
        "High or low blood pressure", "Heart condition", "Blood clots / DVT",
        "Varicose veins", "Diabetes", "Epilepsy",
        "Osteoporosis", "Arthritis", "Cancer (current or past)",
        "Headaches or migraines", "Numbness or tingling", "Skin condition or rash",
        "Recent injury", "Recent surgery", "Pregnancy",
    ])
    y -= 10
    field(c, M, y, W - 2 * M, "Details of anything ticked above (when, where, how it affects you)")
    y -= 34
    field(c, M, y, W - 2 * M, "Medication (including blood thinners and pain relief)")
    y -= 34
    field(c, M, y, W - 2 * M, "Allergies or sensitivities (oils, nut oils, lotions, fragrance, latex, other)")
    y -= 32
    checks(c, M, y, "Currently under a doctor's or physio's care?", ["Yes", "No"])
    y -= 26
    field(c, M, y, W - 2 * M, "If yes, what for")
    footer(c, W, M, "pdf-massage-form")


def massage_session_page(c, size):
    W, H = size
    M = 40
    G = 18
    title(c, W, H, M, "Massage Preferences & Session Notes",
          "Goals, pressure and focus areas, signed consent, and SOAP notes for every session.")
    y = H - M - 62
    col = (W - 2 * M - G) / 2
    field(c, M, y, (W - 2 * M) * 0.6, "Client name")
    y -= 40

    y = section(c, M, W, y, "Goals & preferences")
    checks(c, M, y, "Goals", ["Relaxation", "Pain relief", "Stress", "Sports recovery", "Mobility"])
    y -= 22
    checks(c, M, y, "Pressure", ["Light", "Medium", "Firm", "Deep"])
    checks(c, M + col + G, y, "Massage before?", ["Yes", "No"])
    y -= 26
    y = note(c, M, y, "Areas to focus on:")
    y = checkgrid(c, M, y, W - 2 * M, 5, ["Head / face", "Neck", "Shoulders", "Upper back", "Lower back",
                                          "Arms / hands", "Hips / glutes", "Legs", "Feet", "Full body"])
    y -= 10
    field(c, M, y, W - 2 * M, "Areas to avoid, and anything else your therapist should know")
    y -= 44

    y = consent(c, M, W, y, col, G, [
        "My answers are correct to the best of my knowledge, and I'll tell my therapist about any changes to my health.",
        "I understand massage is not a substitute for medical care, and I can ask to change the pressure or stop at any time.",
    ])

    y = section(c, M, W, y, "Session notes (SOAP)")
    log_table(c, M, W, y + 6, [("Date", 0.11), ("S · client reports", 0.23), ("O · what you found", 0.23),
                                ("A · treatment & response", 0.23), ("P · next time", 0.20)])
    footer(c, W, M, "pdf-massage-form")


def facial_consult_page(c, size):
    W, H = size
    M = 40
    G = 18
    title(c, W, H, M, "Facial Consultation Form",
          "Please fill in before your first treatment and tell your esthetician if anything changes.")
    y = H - M - 70
    col = (W - 2 * M - G) / 2
    y = contact_block(c, M, W, y, col, G, "First visit")

    y = section(c, M, W, y, "Skin & health check")
    y = note(c, M, y, "Do any of these apply to you now or recently? Tick all that apply.")
    y = checkgrid(c, M, y, W - 2 * M, 2, [
        "Isotretinoin (Accutane) in the last 12 months",
        "Retinol, tretinoin or other retinoids",
        "Peel, laser or microneedling in the last 4 weeks",
        "Botox or fillers in the last 2 weeks",
        "Sunburn or recent tanning",
        "Cold sores (herpes simplex)",
        "Eczema, psoriasis or rosacea",
        "Active breakouts or skin infection",
        "Pregnant or breastfeeding",
        "Diabetes or autoimmune condition",
    ])
    y -= 10
    field(c, M, y, W - 2 * M, "Allergies or sensitivities (skincare ingredients, fragrance, nuts, aspirin / salicylates, latex)")
    y -= 34
    field(c, M, y, W - 2 * M, "Medication and other health notes your esthetician should know")
    y -= 44

    y = section(c, M, W, y, "Your skincare routine")
    field(c, M, y, col, "Cleanser")
    field(c, M + col + G, y, col, "Moisturizer")
    y -= 34
    field(c, M, y, W - 2 * M, "Actives and treatments you use (vitamin C, AHA / BHA, retinol, prescription creams…)")
    y -= 32
    checks(c, M, y, "Sunscreen every day?", ["Yes", "Sometimes", "No"])
    footer(c, W, M, "pdf-facial-form")


def facial_record_page(c, size):
    W, H = size
    M = 40
    G = 18
    title(c, W, H, M, "Skin Analysis & Treatment Record",
          "Skin type, concerns and goals, signed consent, and a log of every treatment.")
    y = H - M - 62
    col = (W - 2 * M - G) / 2
    field(c, M, y, (W - 2 * M) * 0.6, "Client name")
    y -= 40

    y = section(c, M, W, y, "Skin type & concerns")
    checks(c, M, y, "Skin type", ["Normal", "Dry", "Oily", "Combination", "Sensitive"])
    y -= 24
    y = note(c, M, y, "Main concerns:")
    y = checkgrid(c, M, y, W - 2 * M, 4, ["Acne", "Pigmentation", "Fine lines", "Redness",
                                          "Dehydration", "Enlarged pores", "Dullness", "Scarring"])
    y -= 10
    field(c, M, y, W - 2 * M, "Goals for your skin")
    y -= 44

    y = consent(c, M, W, y, col, G, [
        "My answers are correct to the best of my knowledge. I'll tell my esthetician about any changes to my health,",
        "medication or skincare, and about any reaction after a treatment. I understand results vary from person to person.",
    ])

    y = section(c, M, W, y, "Treatment record")
    log_table(c, M, W, y + 6, [("Date", 0.11), ("Treatment", 0.21), ("Products / peel strength", 0.27),
                                ("Skin reaction", 0.17), ("Notes for next time", 0.24)])
    footer(c, W, M, "pdf-facial-form")


HOURS = range(8, 20)  # 8 am – 8 pm


def hour_label(h):
    return f"{(h - 1) % 12 + 1} {'am' if h < 12 else 'pm'}"


def time_grid(c, M, W, y, bottom, cols, label_w):
    """Appointment grid: header row, then 30-min rows from 8 am to 8 pm with a dashed :15/:45 guide.
    cols = [(name, fraction of the width after the time column)]."""
    tw = W - 2 * M
    rows = len(HOURS) * 2
    c.setFillColor(SOFT)
    c.roundRect(M, y - 18, tw, 22, 4, stroke=0, fill=1)
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(M + 6, y - 11, "Time")
    x = M + label_w
    for name, frac in cols:
        c.drawString(x + 6, y - 11, name)
        x += (tw - label_w) * frac
    y -= 18
    rh = (y - bottom) / rows
    for r in range(rows):
        top = y - r * rh
        h = HOURS[0] + r // 2
        c.setFillColor(INK if r % 2 == 0 else MUTED)
        c.setFont("Helvetica-Bold" if r % 2 == 0 else "Helvetica", 8 if r % 2 == 0 else 7)
        c.drawString(M + 6, top - 10, hour_label(h) if r % 2 == 0 else ":30")
        c.setStrokeColor(LINE)
        c.setLineWidth(0.9 if r % 2 == 0 else 0.5)
        c.line(M, top, M + tw, top)
        c.setDash(1, 2)
        c.setLineWidth(0.4)
        c.line(M + label_w, top - rh / 2, M + tw, top - rh / 2)
        c.setDash()
    c.setLineWidth(0.9)
    c.line(M, y - rows * rh, M + tw, y - rows * rh)
    c.setLineWidth(0.6)
    x = M + label_w
    c.line(x, y, x, y - rows * rh)
    for name, frac in cols[:-1]:
        x += (tw - label_w) * frac
        c.line(x, y, x, y - rows * rh)
    return y - rows * rh


def daily_page(c, size):
    W, H = size
    M = 40
    title(c, W, H, M, "Daily Appointment Page", "One page per day. Block out long services, tick off clients as they pay.")
    y = H - M - 62
    field(c, M, y, 150, "Date")
    checks(c, M + 168, y - 14, "", ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    y -= 34
    bottom = time_grid(c, M, W, y, 92, [("Client", 0.28), ("Service", 0.30), ("Phone", 0.22), ("Price", 0.11), ("Paid", 0.09)], 40)
    y = bottom - 26
    col = (W - 2 * M - 18) / 3
    field(c, M, y, col, "Clients today")
    field(c, M + col + 9, y, col, "Total taken")
    field(c, M + 2 * (col + 9), y, col, "Rebook / notes")
    footer(c, W, M, "pdf-appointment-book")


def weekly_page(c, size):
    W, H = size
    M = 40
    title(c, W, H, M, "Weekly Appointment Page", "See the whole week at a glance. Write the client and service in each slot.")
    y = H - M - 62
    field(c, M, y, 220, "Week of")
    y -= 34
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    bottom = time_grid(c, M, W, y, 70, [(d, 1 / 7) for d in days], 36)
    footer(c, W, M, "pdf-appointment-book")


def level_boxes(c, x, y, label):
    """Label + boxes 1–10 to circle the natural level."""
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 8)
    c.drawString(x, y, label)
    x += c.stringWidth(label, "Helvetica", 8) + 10
    c.setFont("Helvetica", 8.5)
    for n in range(1, 11):
        c.setStrokeColor(LINE)
        c.setLineWidth(0.7)
        c.roundRect(x, y - 4, 17, 14, 3, stroke=1, fill=0)
        c.setFillColor(INK)
        c.drawCentredString(x + 8.5, y, str(n))
        x += 21


def color_consult_page(c, size):
    W, H = size
    M = 40
    G = 18
    col = (W - 2 * M - G) / 2
    title(c, W, H, M, "Hair Color Consultation",
          "Fill in at the first color appointment. Update it whenever the hair or health history changes.")
    y = H - M - 70

    y = section(c, M, W, y, "Client details")
    field(c, M, y, col, "Full name")
    field(c, M + col + G, y, col, "Phone")
    y -= 34
    field(c, M, y, col, "Email")
    field(c, M + col + G, y, col * 0.48, "Birthday")
    field(c, M + col * 1.48 + 2 * G, y, col * 0.52 - G, "First visit")
    y -= 38

    y = section(c, M, W, y, "Hair profile")
    level_boxes(c, M, y, "Natural level")
    field(c, M + col + G + 40, y + 2, col - 40, "Grey / white %")
    y -= 30
    checks(c, M, y, "Texture", ["Fine", "Medium", "Coarse"])
    checks(c, M + col + G, y, "Density", ["Low", "Medium", "High"])
    y -= 24
    checks(c, M, y, "Porosity", ["Low", "Normal", "High"])
    checks(c, M + col + G, y, "Condition", ["Healthy", "Dry", "Damaged"])
    y -= 24
    checks(c, M, y, "Undertone they love", ["Warm", "Neutral", "Cool"])
    y -= 38

    y = section(c, M, W, y, "Color & chemical history")
    checks(c, M, y, "In the last 2 years:", ["Box dye", "Henna", "Bleach", "Keratin", "Relaxer", "Perm"])
    y -= 26
    field(c, M, y, W - 2 * M, "Details (what, when, where on the hair)")
    y -= 34
    field(c, M, y, W - 2 * M, "Allergies, sensitive scalp, medication or health notes that matter for color")
    y -= 34
    field(c, M, y, col * 0.62, "Patch test date")
    field(c, M + col * 0.62 + G, y, col * 0.75, "Product")
    field(c, M + col * 1.37 + 2 * G, y, W - 2 * M - col * 1.37 - 2 * G, "Result")
    y -= 38

    y = section(c, M, W, y, "Color goal")
    field(c, M, y, col, "Target level & tone")
    checks(c, M + col + G, y - 14, "Maintenance", ["Low", "Medium", "High"])
    y -= 34
    field(c, M, y, W - 2 * M, "What they want (photos shown, words they used)")
    y -= 34
    field(c, M, y, W - 2 * M, "What they don't want")
    y -= 40
    box(c, M, y, W - 2 * M, 44, "Notes")
    y -= 76

    c.setFillColor(MUTED)
    c.setFont("Helvetica-Oblique", 8.5)
    c.drawString(M, y, "My answers are correct. I understand results depend on my hair's history and condition, and I'll mention any reaction.")
    y -= 30
    field(c, M, y, col, "Client signature")
    field(c, M + col + G, y, col * 0.55, "Date")
    footer(c, W, M, "pdf-color-form")


def color_formula_page(c, size):
    W, H = size
    M = 40
    title(c, W, H, M, "Color Formula Record",
          "One row per area per visit. Write brand, shades, amounts, developer and time so you can repeat it exactly.")
    y = H - M - 62
    col = (W - 2 * M - 18) / 2
    field(c, M, y, col, "Client name")
    field(c, M + col + 18, y, col, "Natural level / grey %")
    y -= 38
    log_table(c, M, W, y, [("Date", 0.10), ("Area", 0.12), ("Brand & shades + amounts", 0.30),
                           ("Developer", 0.11), ("Time", 0.08), ("Result / next time", 0.29)], rh=34)
    footer(c, W, M, "pdf-color-form")


def consent_with_photo(c, M, W, y, col, G, lines):
    """Consent lines + photo permission + signature. Returns y below."""
    y = section(c, M, W, y, "Client consent")
    c.setFillColor(MUTED)
    c.setFont("Helvetica-Oblique", 8.5)
    for i, line in enumerate(lines):
        c.drawString(M, y - 12 * i, line)
    y -= 12 * len(lines) + 16
    checks(c, M, y, "OK to take before & after photos for my record", ["Yes", "No"])
    checks(c, M + col + G + 40, y, "OK to share them online", ["Yes", "No"])
    y -= 34
    field(c, M, y, col, "Client signature")
    field(c, M + col + G, y, col * 0.55, "Date")
    return y - 44


# ---------- Lash extensions ----------

def lash_consult_page(c, size):
    W, H = size
    M = 40
    G = 18
    col = (W - 2 * M - G) / 2
    title(c, W, H, M, "Lash Extension Consultation & Consent",
          "Please fill in before your first lash appointment and tell your lash artist if anything changes.")
    y = H - M - 70
    y = contact_block(c, M, W, y, col, G, "First visit")

    y = section(c, M, W, y, "Eye & health check")
    y = note(c, M, y, "Do any of these apply to you now or recently? Tick all that apply.")
    y = checkgrid(c, M, y, W - 2 * M, 2, [
        "Eye infection, stye or conjunctivitis",
        "Eye surgery (e.g. LASIK, cataract) recently",
        "Very dry, watery or sensitive eyes",
        "Contact lenses (please remove them)",
        "Allergy to lash glue, cyanoacrylate or latex",
        "Allergy or reaction to tape or eye pads",
        "Eczema, psoriasis or dermatitis near the eyes",
        "Chemotherapy, alopecia or lash loss",
        "Thyroid condition or hormone changes",
        "Pregnant or breastfeeding",
        "Hard to lie still with eyes closed for 2 hours",
        "Lash serum, lash lift or tint in the last 6 weeks",
    ])
    y -= 10
    field(c, M, y, W - 2 * M, "Allergies, medication and anything else your lash artist should know")
    y -= 34
    checks(c, M, y, "Had extensions before?", ["Yes", "No"])
    field(c, M + col + G, y + 2, col, "Any reaction or problem last time?")
    y -= 30
    field(c, M, y, col * 0.62, "Patch test date")
    field(c, M + col * 0.62 + G, y, col * 0.75, "Adhesive tested")
    field(c, M + col * 1.37 + 2 * G, y, W - 2 * M - col * 1.37 - 2 * G, "Result")
    y -= 40

    y = consent_with_photo(c, M, W, y, col, G, [
        "My answers are correct. I understand extensions can cause irritation, redness or an allergic reaction, and that my",
        "natural lashes shed every day. I've been given aftercare advice and will contact my lash artist if anything feels wrong.",
    ])
    footer(c, W, M, "pdf-lash-form")


def lash_map(c, x, y, w, h):
    """Simple eye-shaped lash map with inner / mid / outer zones. (x, y) = bottom-left."""
    c.setStrokeColor(LINE)
    c.setLineWidth(0.9)
    p = c.beginPath()
    p.moveTo(x, y + h * 0.15)
    p.curveTo(x + w * 0.25, y + h * 1.05, x + w * 0.75, y + h * 1.05, x + w, y + h * 0.35)
    c.drawPath(p, stroke=1, fill=0)
    p = c.beginPath()
    p.moveTo(x, y + h * 0.15)
    p.curveTo(x + w * 0.3, y - h * 0.15, x + w * 0.7, y - h * 0.1, x + w, y + h * 0.35)
    c.drawPath(p, stroke=1, fill=0)
    c.setFont("Helvetica", 7.5)
    c.setFillColor(MUTED)
    for i in range(1, 5):
        xx = x + w * i / 5
        c.setDash(1, 2)
        c.line(xx, y + h * 0.2, xx, y + h * 1.25)
        c.setDash()
    for i, lab in enumerate(["Inner", "", "Mid", "", "Outer"]):
        if lab:
            c.drawCentredString(x + w * (i + 0.5) / 5, y + h * 1.32, lab)
    for i in range(5):
        c.setStrokeColor(LINE)
        c.line(x + w * i / 5 + 6, y - h * 0.32, x + w * (i + 1) / 5 - 6, y - h * 0.32)
    c.drawString(x, y - h * 0.32 - 11, "Write the length (mm) for each zone under it")


def lash_record_page(c, size):
    W, H = size
    M = 40
    G = 18
    col = (W - 2 * M - G) / 2
    title(c, W, H, M, "Lash Map & Appointment Record",
          "Your set at a glance, and a log of every full set and fill.")
    y = H - M - 62
    field(c, M, y, col, "Client name")
    field(c, M + col + G, y, col, "Usual fill interval")
    y -= 44

    y = section(c, M, W, y, "Lash map")
    lash_map(c, M + 6, y - 70, col - 12, 52)
    x2 = M + col + G
    checks(c, x2, y - 6, "Style", ["Classic", "Hybrid", "Volume"])
    field(c, x2, y - 30, col * 0.48, "Curl")
    field(c, x2 + col * 0.52, y - 30, col * 0.48, "Thickness")
    field(c, x2, y - 64, col * 0.48, "Adhesive")
    field(c, x2 + col * 0.52, y - 64, col * 0.48, "Eye pads / tape")
    y -= 118

    y = section(c, M, W, y, "Appointment record")
    log_table(c, M, W, y + 6, [("Date", 0.10), ("Full set / fill", 0.13), ("Curl · thickness · lengths", 0.27),
                                ("Adhesive", 0.12), ("Retention", 0.10), ("Notes for next time", 0.28)], rh=32)
    footer(c, W, M, "pdf-lash-form")


# ---------- Waxing ----------

def wax_consult_page(c, size):
    W, H = size
    M = 40
    G = 18
    col = (W - 2 * M - G) / 2
    title(c, W, H, M, "Waxing Consultation & Consent",
          "Please fill in before your first wax and update it if your medication or skin care changes.")
    y = H - M - 70
    y = contact_block(c, M, W, y, col, G, "First visit")

    y = section(c, M, W, y, "Skin & health check")
    y = note(c, M, y, "Do any of these apply to you now or recently? Tick all that apply.")
    y = checkgrid(c, M, y, W - 2 * M, 2, [
        "Isotretinoin (Accutane) in the last 12 months",
        "Retinol, tretinoin or other retinoids",
        "AHA / BHA peels or exfoliating acids",
        "Antibiotics or steroid medication",
        "Blood thinners",
        "Diabetes or poor circulation",
        "Varicose veins",
        "Eczema, psoriasis or very sensitive skin",
        "Sunburn or tanning in the last 48 hours",
        "Laser, peel or microdermabrasion recently",
        "Pregnant",
        "Reaction to wax before",
    ])
    y -= 10
    field(c, M, y, W - 2 * M, "Allergies (e.g. pine resin / rosin, latex, fragrance), medication and other health notes")
    y -= 40

    y = section(c, M, W, y, "Areas to wax")
    y = checkgrid(c, M, y, W - 2 * M, 4, [
        "Brows", "Lip", "Chin", "Face",
        "Underarms", "Arms", "Half leg", "Full leg",
        "Bikini", "Brazilian", "Back", "Chest",
    ])
    y -= 30

    y = consent_with_photo(c, M, W, y, col, G, [
        "My answers are correct. I understand waxing can cause redness, bumps, ingrown hairs or, rarely, skin lifting or bruising,",
        "and I'll tell my therapist about any new medication or skin treatment. I've been given aftercare advice.",
    ])
    footer(c, W, M, "pdf-wax-form")


def wax_record_page(c, size):
    W, H = size
    M = 40
    G = 18
    col = (W - 2 * M - G) / 2
    title(c, W, H, M, "Waxing Treatment Record",
          "One row per visit: what you waxed, with what, and how the skin reacted.")
    y = H - M - 62
    field(c, M, y, col, "Client name")
    checks(c, M + col + G, y - 14, "Skin type", ["Normal", "Dry", "Oily", "Sensitive"])
    y -= 44
    y = section(c, M, W, y, "Aftercare given (first 24–48 hours)")
    y = checkgrid(c, M, y, W - 2 * M, 2, [
        "No hot baths, sauna, steam or gym",
        "No sun, tanning or self-tan",
        "No perfumed products or deodorant on the area",
        "Loose clothing, no touching or scratching",
        "Gentle exfoliation from day 3 to prevent ingrowns",
        "Book again in about 4–6 weeks",
    ])
    y -= 22
    y = section(c, M, W, y, "Treatment record")
    log_table(c, M, W, y + 6, [("Date", 0.10), ("Areas", 0.20), ("Wax (hard / soft)", 0.16),
                                ("Skin reaction", 0.20), ("Notes for next time", 0.24), ("Next due", 0.10)], rh=32)
    footer(c, W, M, "pdf-wax-form")


# ---------- Lash lift & brow lamination ----------

def lift_consult_page(c, size):
    W, H = size
    M = 40
    G = 18
    col = (W - 2 * M - G) / 2
    title(c, W, H, M, "Lash Lift & Brow Lamination Consent",
          "Please fill in before your treatment. A patch test may be needed first.")
    y = H - M - 70
    y = contact_block(c, M, W, y, col, G, "First visit")

    y = section(c, M, W, y, "Today's treatment")
    y = checkgrid(c, M, y, W - 2 * M, 5, ["Lash lift", "Lash tint", "Brow lamination", "Brow tint", "Brow wax / shape"])
    y -= 22

    y = section(c, M, W, y, "Eye, skin & health check")
    y = note(c, M, y, "Do any of these apply to you now or recently? Tick all that apply.")
    y = checkgrid(c, M, y, W - 2 * M, 2, [
        "Eye infection, stye or conjunctivitis",
        "Eye surgery recently",
        "Contact lenses (please remove them)",
        "Allergy to hair dye, tint or PPD",
        "Reaction to a lash lift or perm before",
        "Retinoids or acids used near the brows",
        "Isotretinoin (Accutane) in the last 12 months",
        "Microblading or brow tattoo recently",
        "Eczema, psoriasis or broken skin on the area",
        "Chemotherapy or hair loss",
        "Pregnant or breastfeeding",
        "Lash extensions on now",
    ])
    y -= 10
    field(c, M, y, W - 2 * M, "Allergies, medication and anything else your artist should know")
    y -= 34
    field(c, M, y, col * 0.62, "Patch test date")
    field(c, M + col * 0.62 + G, y, col * 0.75, "Products tested")
    field(c, M + col * 1.37 + 2 * G, y, W - 2 * M - col * 1.37 - 2 * G, "Result")
    y -= 40

    y = consent_with_photo(c, M, W, y, col, G, [
        "My answers are correct. I understand the lifting solution and tint can cause irritation, redness or an allergic reaction,",
        "and results depend on my natural lashes and brows. I'll keep the area dry for 24 hours and follow the aftercare advice.",
    ])
    footer(c, W, M, "pdf-lift-form")


def lift_record_page(c, size):
    W, H = size
    M = 40
    G = 18
    col = (W - 2 * M - G) / 2
    title(c, W, H, M, "Lift & Lamination Treatment Record",
          "Write the products and exact timings, so the next treatment is just as good.")
    y = H - M - 62
    field(c, M, y, col, "Client name")
    checks(c, M + col + G, y - 14, "Natural hair", ["Fine", "Medium", "Coarse"])
    y -= 44
    y = section(c, M, W, y, "Aftercare given")
    y = checkgrid(c, M, y, W - 2 * M, 2, [
        "Keep dry for 24 hours: no water, steam or sweat",
        "No makeup, mascara or oils on the area for 24 hours",
        "Don't rub, sleep face-down or curl the lashes",
        "Brush brows into shape each morning",
        "Nourishing serum or oil after 24 hours",
        "Results usually last 6–8 weeks",
    ])
    y -= 22
    y = section(c, M, W, y, "Treatment record")
    log_table(c, M, W, y + 6, [("Date", 0.10), ("Treatment", 0.14), ("Rod size", 0.11),
                                ("Lift / set, min", 0.15), ("Tint shade & time", 0.17), ("Result / next time", 0.33)], rh=32)
    footer(c, W, M, "pdf-lift-form")


DOCS = {
    "client-record-card": dict(
        title="Client Record Card — free printable template",
        subject="Client record card and visit log for hair, nail, lash, beauty and wellness pros",
        pages=[card_page, log_page]),
    "nail-consultation-form": dict(
        title="Nail Client Consultation Form — free printable template",
        subject="Nail tech client consultation form: health check, nail history, preferences, consent and treatment record",
        pages=[nail_consult_page, nail_prefs_page]),
    "massage-intake-form": dict(
        title="Massage Client Intake Form — free printable template",
        subject="Massage therapy client intake form: health history, goals, pressure, focus areas, consent and SOAP session notes",
        pages=[massage_intake_page, massage_session_page]),
    "facial-consultation-form": dict(
        title="Facial Consultation Form — free printable template",
        subject="Esthetician facial consultation form: skin and health check, skincare routine, skin analysis, consent and treatment record",
        pages=[facial_consult_page, facial_record_page]),
    "appointment-book": dict(
        title="Printable Appointment Book — free undated template",
        subject="Printable appointment book for salons and solo pros: daily page with 30-minute slots and a weekly page",
        pages=[daily_page, weekly_page]),
    "hair-color-consultation-form": dict(
        title="Hair Color Consultation Form & Formula Record — free printable template",
        subject="Hair color client card: hair profile, color history, patch test, goal, consent and a formula record for every visit",
        pages=[color_consult_page, color_formula_page]),
    "lash-extension-consultation-form": dict(
        title="Lash Extension Consultation & Consent Form — free printable template",
        subject="Eyelash extension consultation and consent form with health check, patch test, lash map and appointment record",
        pages=[lash_consult_page, lash_record_page]),
    "waxing-consent-form": dict(
        title="Waxing Consultation & Consent Form — free printable template",
        subject="Waxing consultation and consent form with skin and medication check, areas, aftercare and treatment record",
        pages=[wax_consult_page, wax_record_page]),
    "lash-lift-brow-lamination-consent-form": dict(
        title="Lash Lift & Brow Lamination Consent Form — free printable template",
        subject="Lash lift and brow lamination consultation and consent form with health check, patch test, aftercare and treatment record",
        pages=[lift_consult_page, lift_record_page]),
}


def make(slug, size, paper):
    doc = DOCS[slug]
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{slug}-{paper}.pdf"
    c = canvas.Canvas(str(path), pagesize=size)
    c.setTitle(doc["title"])
    c.setAuthor("Client Book · myclientbook.app")
    c.setSubject(doc["subject"])
    for page in doc["pages"]:
        page(c, size)
        c.showPage()
    c.save()
    print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    import sys
    for slug in (sys.argv[1:] or DOCS):
        make(slug, letter, "letter")
        make(slug, A4, "a4")
