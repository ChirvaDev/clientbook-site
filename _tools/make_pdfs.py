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
    for slug in DOCS:
        make(slug, letter, "letter")
        make(slug, A4, "a4")
