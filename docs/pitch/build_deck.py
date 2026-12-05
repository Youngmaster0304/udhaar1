from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
SHOTS = Path(__file__).resolve().parent / "shots"
OUT = Path(__file__).resolve().parent / "Udhaar-Pitch-Deck.pptx"

CREAM = RGBColor(0xF7, 0xEE, 0xDC)
CREAM_2 = RGBColor(0xEF, 0xE3, 0xCA)
MINT = RGBColor(0xDD, 0xEF, 0xE6)
MINT_2 = RGBColor(0xEC, 0xF5, 0xF0)
GREEN = RGBColor(0x0E, 0x5B, 0x43)
GREEN_DARK = RGBColor(0x09, 0x3E, 0x2E)
INK = RGBColor(0x17, 0x35, 0x2E)
MUTED = RGBColor(0x4B, 0x6B, 0x60)
SAFFRON = RGBColor(0xF2, 0xA3, 0x3A)
CLAY = RGBColor(0xC4, 0x5B, 0x3A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xD8, 0xC7, 0xA6)

HEAD = "Arial Black"
BODY = "Arial"
TOTAL = 10
SW, SH = 13.333, 7.5


def rgb(hex_value: str) -> RGBColor:
    value = hex_value.lstrip("#")
    return RGBColor(int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def no_shadow(shape) -> None:
    shape.shadow.inherit = False


def rect(slide, x, y, w, h, fill, radius=0.12, line=None, line_w=1.0):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.adjustments[0] = radius
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_w)
    no_shadow(shape)
    return shape


def ellipse(slide, x, y, w, h, fill, line=None, line_w=1.0):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_w)
    no_shadow(shape)
    return shape


def text(
    slide,
    value,
    x,
    y,
    w,
    h,
    *,
    size=16,
    color=INK,
    font=BODY,
    bold=False,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    line_spacing=1.0,
    space_after=0,
    italic=False,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    p.space_after = Pt(space_after)
    run = p.add_run()
    run.text = value
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return box


def lines(
    slide,
    items,
    x,
    y,
    w,
    h,
    *,
    size=14,
    color=MUTED,
    bullet_color=GREEN,
    gap=6,
    bullet="•",
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = 1.05
        r1 = p.add_run()
        r1.text = f"{bullet}  "
        r1.font.name = BODY
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.color.rgb = bullet_color
        r2 = p.add_run()
        r2.text = item
        r2.font.name = BODY
        r2.font.size = Pt(size)
        r2.font.color.rgb = color
    return box


def logo(slide, x, y, size=0.44, wordmark=True, word_color=GREEN):
    rect(slide, x, y, size, size, GREEN, radius=0.22)
    rect(slide, x + size * 0.22, y + size * 0.17, size * 0.42, size * 0.50, CREAM, radius=0.08)
    for offset, width in ((0.28, 0.28), (0.36, 0.28), (0.44, 0.20)):
        rect(
            slide,
            x + size * 0.28,
            y + size * offset,
            size * width,
            max(0.018, size * 0.035),
            GREEN,
            radius=0.5,
        )
    ellipse(
        slide,
        x + size * 0.54,
        y + size * 0.57,
        size * 0.34,
        size * 0.34,
        SAFFRON,
    )
    text(
        slide,
        "₹",
        x + size * 0.56,
        y + size * 0.54,
        size * 0.30,
        size * 0.36,
        size=int(size * 22),
        color=GREEN_DARK,
        font=HEAD,
        bold=True,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    if wordmark:
        text(
            slide,
            "UDHAAR",
            x + size + 0.15,
            y + size * 0.14,
            size * 3.4,
            size * 0.76,
            size=int(size * 24),
            color=word_color,
            font=HEAD,
            bold=True,
            valign=MSO_ANCHOR.MIDDLE,
        )


def chrome(slide, section, number):
    rect(slide, 0.72, 0.53, 0.24, 0.045, SAFFRON, radius=0.5)
    text(
        slide,
        section.upper(),
        1.06,
        0.43,
        8.0,
        0.25,
        size=9,
        color=MUTED,
        font=BODY,
        bold=True,
    )
    text(
        slide,
        f"{number:02d} / {TOTAL:02d}",
        11.55,
        0.43,
        1.05,
        0.25,
        size=9,
        color=MUTED,
        font=BODY,
        bold=True,
        align=PP_ALIGN.RIGHT,
    )
    text(
        slide,
        "Udhaar  ·  Voice-first credit ledger",
        0.72,
        7.16,
        8.0,
        0.18,
        size=8,
        color=rgb("#8AA095"),
    )


def headline(slide, value, y=0.82, size=40, w=11.6):
    text(slide, value, 0.72, y, w, 1.15, size=size, color=INK, font=HEAD, bold=True, line_spacing=0.95)


def add_notes(slide, value):
    slide.notes_slide.notes_text_frame.text = value


def add_phone(slide, image_path, x, y, w, h, accent=GREEN):
    rect(slide, x - 0.10, y + 0.10, w + 0.20, h + 0.20, accent, radius=0.16)
    pic = slide.shapes.add_picture(str(image_path), Inches(x), Inches(y), Inches(w), Inches(h))
    pic.line.color.rgb = CREAM
    pic.line.width = Pt(3)
    return pic


def stat(slide, x, y, w, label, value, color=GREEN, size=38):
    text(slide, label.upper(), x, y, w, 0.22, size=8, color=MUTED, bold=True)
    text(slide, value, x, y + 0.24, w, 0.62, size=size, color=color, font=HEAD, bold=True)


def build() -> None:
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    blank = prs.slide_layouts[6]

    # 1. Title
    s = prs.slides.add_slide(blank)
    bg = s.background.fill
    bg.solid()
    bg.fore_color.rgb = CREAM
    ellipse(s, 8.46, 0.24, 4.7, 4.7, MINT)
    ellipse(s, 9.02, 4.30, 3.9, 3.1, CREAM_2)
    text(s, "₹", 8.0, 0.2, 4.0, 4.0, size=250, color=rgb("#E9DCC1"), font=HEAD, bold=True)
    logo(s, 0.78, 0.58, 0.48)
    text(
        s,
        "VOICE-FIRST CREDIT LEDGER  ·  INDIA",
        0.78,
        1.36,
        7.0,
        0.3,
        size=10,
        color=CLAY,
        bold=True,
    )
    text(s, "Udhaar", 0.72, 1.66, 8.0, 1.45, size=84, color=GREEN, font=HEAD, bold=True)
    text(
        s,
        "Speak the udhaar.\nConfirm. Get paid.",
        0.78,
        3.18,
        7.4,
        1.55,
        size=34,
        color=INK,
        font=HEAD,
        bold=True,
        line_spacing=0.98,
    )
    text(
        s,
        "A voice-first credit ledger for Indian shopkeepers — built for the phone in their pocket, not a dashboard they have to learn.",
        0.80,
        4.88,
        7.1,
        0.95,
        size=15,
        color=MUTED,
        line_spacing=1.12,
    )
    rect(s, 0.80, 5.98, 3.08, 0.46, GREEN, radius=0.5)
    text(
        s,
        "LIVE DEMO  ·  udhaar-abhinav-jha.fly.dev",
        0.99,
        6.055,
        2.80,
        0.25,
        size=9,
        color=CREAM,
        bold=True,
        valign=MSO_ANCHOR.MIDDLE,
    )
    text(s, "Udhaar v1.0  ·  2026", 0.80, 6.72, 3.0, 0.3, size=10, color=rgb("#7B9388"))
    add_phone(s, SHOTS / "home.png", 9.55, 0.72, 2.82, 5.88)
    add_notes(
        s,
        "Open with the behavior, not the technology: a shopkeeper writes udhaar in a notebook because it is fast, familiar, and trust-based. The notebook records the sale but cannot collect the money. Udhaar keeps the habit and adds the follow-up.",
    )

    # 2. Problem
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = CREAM
    chrome(s, "Problem", 2)
    headline(s, "The notebook remembers.\nIt cannot collect.", y=0.72, size=40)
    text(
        s,
        "Small shops run on trust. The follow-up is manual, awkward, and the first thing to drop on a busy day.",
        0.74,
        1.92,
        10.2,
        0.55,
        size=15,
        color=MUTED,
        line_spacing=1.1,
    )
    cards = [
        ("01", "Write it down", "A name, an amount, a date. Fast — but the page does not update a balance or send a reminder."),
        ("02", "Try to remember", "The shopkeeper carries hundreds of small balances in their head. Memory is not a collections system."),
        ("03", "Chase politely", "A ₹50 udhaar is not worth an awkward call. So it waits. Some of it never comes back."),
    ]
    for i, (num, title, body) in enumerate(cards):
        x = 0.72 + i * 4.02
        rect(s, x, 2.66, 3.80, 2.20, WHITE, radius=0.10, line=rgb("#E6D9BE"), line_w=1)
        text(s, num, x + 0.24, 2.84, 0.66, 0.42, size=22, color=SAFFRON, font=HEAD, bold=True)
        text(s, title, x + 0.24, 3.34, 3.25, 0.42, size=17, color=GREEN, font=HEAD, bold=True)
        text(s, body, x + 0.24, 3.83, 3.24, 0.85, size=11.5, color=MUTED, line_spacing=1.12)
    rect(s, 0.72, 5.18, 11.86, 1.36, GREEN, radius=0.08)
    text(
        s,
        "“A small udhaar is not worth an awkward call. So the shopkeeper waits — and the money waits with it.”",
        1.03,
        5.44,
        8.95,
        0.70,
        size=19,
        color=CREAM,
        font=HEAD,
        bold=True,
        line_spacing=1.0,
    )
    text(
        s,
        "THE BEHAVIOR",
        10.30,
        5.55,
        1.85,
        0.22,
        size=8,
        color=SAFFRON,
        bold=True,
        align=PP_ALIGN.RIGHT,
    )
    add_notes(
        s,
        "The problem is not that shops do not track credit. They do. The problem is the gap between recording and collecting. The notebook has no memory for follow-up and no polite way to ask. That gap is where small balances die.",
    )

    # 3. Why now
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = CREAM
    chrome(s, "Why now", 3)
    headline(s, "The interface finally\nmatches the habit.", y=0.72, size=40)
    text(
        s,
        "The old apps digitized the notebook — but still asked the shopkeeper to type. Three shifts make a different interface possible.",
        0.74,
        1.98,
        11.2,
        0.55,
        size=14.5,
        color=MUTED,
    )
    items = [
        ("01", "Voice is normal", "Indic speech recognition now handles natural, code-mixed shop talk: “Sharma ji ko 450 udhaar.”", MINT),
        ("02", "WhatsApp is the channel", "Customers already live there. A consent-aware reminder does not need a new app on either side.", CREAM_2),
        ("03", "The phone is the computer", "A PWA works on the Android device the shopkeeper already owns. No install, no training day.", MINT_2),
    ]
    for i, (num, title, body, fill) in enumerate(items):
        x = 0.72 + i * 4.02
        rect(s, x, 2.74, 3.80, 3.00, fill, radius=0.10)
        ellipse(s, x + 0.24, 2.96, 0.44, 0.44, GREEN)
        text(s, num, x + 0.24, 3.05, 0.44, 0.22, size=8, color=CREAM, bold=True, align=PP_ALIGN.CENTER)
        text(s, title, x + 0.24, 3.58, 3.20, 0.48, size=18, color=GREEN, font=HEAD, bold=True)
        text(s, body, x + 0.24, 4.18, 3.22, 1.18, size=12, color=MUTED, line_spacing=1.12)
    text(
        s,
        "The bet: meet the shopkeeper in voice, follow up in WhatsApp, and keep the ledger invisible.",
        0.75,
        6.18,
        11.0,
        0.42,
        size=18,
        color=CLAY,
        font=HEAD,
        bold=True,
    )
    add_notes(
        s,
        "This is not a bet on a new behavior. It is a bet that the interface can finally catch up to the behavior. Voice removes typing. WhatsApp removes the need for a second app. The PWA removes installation friction.",
    )

    # 4. Solution
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = CREAM
    chrome(s, "Solution", 4)
    headline(s, "Speak. Confirm. Done.", y=0.72, size=46)
    text(
        s,
        "One natural sentence becomes a trusted ledger entry. If Udhaar is not sure, it asks — it never guesses and saves.",
        0.74,
        1.66,
        7.8,
        0.58,
        size=14.5,
        color=MUTED,
        line_spacing=1.1,
    )
    steps = [
        ("1", "Bolo", "“Sharma ji ko 450 udhaar.” Hindi, English, or mixed. One tap starts, one pause ends."),
        ("2", "Confirm", "“Sharma · ₹450 · udhaar.” One tap saves. Low confidence becomes a clarifying question."),
        ("3", "Done", "Balance updates. Today's summary is ready. A wrong entry can be undone in one tap."),
    ]
    for i, (num, title, body) in enumerate(steps):
        y = 2.58 + i * 1.28
        ellipse(s, 0.80, y, 0.50, 0.50, GREEN)
        text(s, num, 0.80, y + 0.11, 0.50, 0.26, size=11, color=CREAM, font=HEAD, bold=True, align=PP_ALIGN.CENTER)
        if i < 2:
            rect(s, 1.035, y + 0.52, 0.025, 0.76, rgb("#C9D9CF"), radius=0.5)
        text(s, title, 1.52, y - 0.02, 2.2, 0.42, size=21, color=GREEN, font=HEAD, bold=True)
        text(s, body, 1.52, y + 0.42, 6.55, 0.70, size=12, color=MUTED, line_spacing=1.10)
    rect(s, 0.80, 6.18, 7.1, 0.66, MINT, radius=0.10)
    text(
        s,
        "No silent saves. Consent-aware reminders. Undo is part of the product, not a support ticket.",
        1.02,
        6.38,
        6.6,
        0.26,
        size=10.5,
        color=GREEN,
        bold=True,
    )
    add_phone(s, SHOTS / "home.png", 9.50, 0.72, 2.88, 6.00)
    add_notes(
        s,
        "The demo is deliberately boring in the best way: speak, confirm, done. The interesting part is what the system refuses to do — guess, save ambiguous entries, or send a reminder without consent. That restraint is the trust layer.",
    )

    # 5. Product
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = CREAM
    chrome(s, "Product", 5)
    text(s, "One ledger, three moments.", 0.72, 0.70, 9.0, 0.68, size=42, color=INK, font=HEAD, bold=True)
    text(
        s,
        "Bolo to capture. Khata to see who owes. Yaad to follow up without a phone call.",
        0.75,
        1.36,
        11.0,
        0.35,
        size=13.5,
        color=MUTED,
    )
    shots = [
        ("home.png", "BOLO", "Speak the entry.", "One tap. Natural Hindi or English."),
        ("log.png", "KHATA", "See the balance.", "Every customer, every entry, every undo."),
        ("yaad.png", "YAAD", "Send the nudge.", "Consent-aware, once a month."),
    ]
    for i, (filename, label, title, body) in enumerate(shots):
        x = 1.35 + i * 4.05
        rect(s, x - 0.08, 1.62, 2.62, 4.92, MINT_2, radius=0.14)
        pic = s.shapes.add_picture(str(SHOTS / filename), Inches(x + 0.08), Inches(1.68), Inches(2.30), Inches(4.78))
        pic.line.color.rgb = WHITE
        pic.line.width = Pt(2)
        text(s, label, x, 6.56, 2.46, 0.20, size=8, color=SAFFRON, bold=True)
        text(s, title, x, 6.74, 2.46, 0.28, size=13, color=GREEN, font=HEAD, bold=True)
    add_notes(
        s,
        "This is the whole product on three screens. Bolo is the capture surface. Khata is the trust surface. Yaad is the monetizable surface. The user does not have to learn a new system; they move through the same three moments they already have.",
    )

    # 6. Market
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = CREAM
    chrome(s, "Market", 6)
    headline(s, "Start with shops that\nalready extend credit.", y=0.72, size=38)
    text(
        s,
        "A bottom-up entry point: one neighborhood, one phone, one trusted ledger.",
        0.74,
        1.92,
        7.8,
        0.36,
        size=13,
        color=MUTED,
    )
    funnel = [
        ("12M+", "kirana and small retail outlets in India", "Industry estimate", GREEN),
        ("1%", "= 120,000 shops in the initial wedge", "Illustrative penetration", CLAY),
        ("₹99/mo", "= ₹14.3 Cr ARR at 1% penetration", "120k × ₹99 × 12", SAFFRON),
    ]
    for i, (value, label, note, color) in enumerate(funnel):
        y = 2.55 + i * 1.20
        rect(s, 0.72, y, 5.85, 0.98, WHITE, radius=0.08, line=rgb("#E6D9BE"), line_w=1)
        text(s, value, 0.95, y + 0.18, 1.75, 0.50, size=27, color=color, font=HEAD, bold=True)
        text(s, label, 2.75, y + 0.20, 3.45, 0.28, size=10.5, color=INK, bold=True)
        text(s, note, 2.75, y + 0.52, 3.45, 0.22, size=8.5, color=MUTED)
        if i < 2:
            rect(s, 3.56, y + 0.98, 0.02, 0.22, rgb("#C9D9CF"), radius=0.5)
    rect(s, 7.00, 2.35, 5.58, 4.12, GREEN, radius=0.10)
    text(s, "BEACHHEAD", 7.30, 2.65, 4.8, 0.24, size=9, color=SAFFRON, bold=True)
    text(s, "The high-frequency, high-trust shop", 7.30, 2.98, 4.75, 0.78, size=22, color=CREAM, font=HEAD, bold=True)
    lines(
        s,
        [
            "Kirana, chai, dairy, tailor, chemist",
            "50–500 regular credit customers",
            "₹50–₹5,000 informal balances",
            "One Android phone and WhatsApp",
        ],
        7.30,
        3.94,
        4.80,
        1.95,
        size=12,
        color=CREAM,
        bullet_color=SAFFRON,
        gap=8,
    )
    text(
        s,
        "Even 0.1% penetration = 12,000 shops = ₹1.4 Cr ARR.",
        7.30,
        5.92,
        4.80,
        0.30,
        size=10,
        color=rgb("#B7D8C8"),
        bold=True,
    )
    text(
        s,
        "Illustrative math, not a forecast. 12M+ is an industry estimate; excludes churn and free users.",
        0.74,
        6.62,
        11.5,
        0.30,
        size=8,
        color=rgb("#7B9388"),
    )
    add_notes(
        s,
        "We are not claiming a market number as traction. The point is that the wedge is large enough to build a business and narrow enough to win. Start with shops that already carry a credit book and already use WhatsApp.",
    )

    # 7. Business model
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = CREAM
    chrome(s, "Business model", 7)
    headline(s, "Free ledger.\nPaid follow-up.", y=0.72, size=40)
    text(
        s,
        "The ledger earns trust. The reminder saves time and recovers money. That is the paid job.",
        0.74,
        1.95,
        9.8,
        0.38,
        size=13.5,
        color=MUTED,
    )
    rect(s, 0.72, 2.58, 5.85, 3.10, WHITE, radius=0.10, line=rgb("#E6D9BE"), line_w=1)
    text(s, "FREE", 0.98, 2.83, 1.2, 0.24, size=9, color=MUTED, bold=True)
    text(s, "The ledger", 0.98, 3.14, 3.2, 0.48, size=24, color=GREEN, font=HEAD, bold=True)
    lines(
        s,
        [
            "Voice entry in Hindi and English",
            "Customer balances and today's summary",
            "Undo and data export",
            "Manual WhatsApp reminder draft",
        ],
        0.98,
        3.85,
        5.10,
        1.55,
        size=11.5,
        gap=8,
    )
    text(s, "₹0", 0.98, 5.28, 1.2, 0.30, size=14, color=MUTED, bold=True)
    rect(s, 6.73, 2.58, 5.85, 3.10, GREEN, radius=0.10)
    text(s, "PRO  ·  ₹99 / MONTH  ·  ₹999 / YEAR", 7.02, 2.83, 4.95, 0.24, size=9, color=SAFFRON, bold=True)
    text(s, "The follow-up", 7.02, 3.14, 3.8, 0.48, size=24, color=CREAM, font=HEAD, bold=True)
    lines(
        s,
        [
            "Automatic monthly WhatsApp reminders",
            "Consent and deduplication built in",
            "Multi-device backup",
            "Monthly collection report",
        ],
        7.02,
        3.85,
        5.05,
        1.55,
        size=11.5,
        color=CREAM,
        bullet_color=SAFFRON,
        gap=8,
    )
    text(s, "₹1,188 ARR per paying shop", 7.02, 5.29, 4.5, 0.26, size=11, color=rgb("#B7D8C8"), bold=True)
    text(s, "UNIT ECONOMICS  ·  DESIGN TARGETS, NOT RESULTS", 0.74, 6.02, 6.4, 0.22, size=8, color=MUTED, bold=True)
    metrics = [
        ("₹1,188", "ARR / shop"),
        ("< ₹300", "CAC target"),
        ("< 4 mo", "payback"),
        ("₹1.19 Cr", "ARR at 10k shops"),
    ]
    for i, (value, label) in enumerate(metrics):
        x = 0.74 + i * 3.02
        text(s, value, x, 6.28, 2.75, 0.34, size=19, color=GREEN, font=HEAD, bold=True)
        text(s, label, x, 6.66, 2.75, 0.20, size=8, color=MUTED)
    add_notes(
        s,
        "The free ledger is the wedge. The paid product is the follow-up: automatic reminders, backup, and reporting. The numbers are design targets, not observed results. We will replace them with pilot data.",
    )

    # 8. Competition
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = CREAM
    chrome(s, "Competition", 8)
    headline(s, "They digitized the ledger.\nWe automate the follow-up.", y=0.72, size=36)
    rows = [
        ("Entry", "Handwritten", "Typed", "Typed", "Voice"),
        ("Reminder", "None", "Manual or in-app", "Manual", "Automatic monthly"),
        ("Language", "Any", "Hindi UI", "Any", "Hindi + English voice"),
        ("Setup", "Zero", "Install app", "Zero", "Browser, no install"),
    ]
    table_shape = s.shapes.add_table(5, 5, Inches(0.72), Inches(2.18), Inches(11.86), Inches(2.92))
    table = table_shape.table
    widths = [1.55, 2.25, 2.58, 2.20, 3.28]
    for i, width in enumerate(widths):
        table.columns[i].width = Inches(width)
    headers = ["Capability", "Notebook", "Ledger apps", "WhatsApp", "Udhaar"]
    for c, header in enumerate(headers):
        cell = table.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = GREEN
        cell.margin_left = Inches(0.12)
        cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.07)
        cell.margin_bottom = Inches(0.05)
        p = cell.text_frame.paragraphs[0]
        p.text = header
        p.font.name = BODY
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = CREAM
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    for r, row in enumerate(rows, start=1):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r % 2 else MINT_2
            cell.margin_left = Inches(0.12)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.06)
            cell.margin_bottom = Inches(0.05)
            p = cell.text_frame.paragraphs[0]
            p.text = value
            p.font.name = BODY
            p.font.size = Pt(10)
            p.font.color.rgb = GREEN if (c == 4) else INK
            p.font.bold = (c == 0 or c == 4)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cards = [
        ("Voice-native", "No keyboard. No training. Works with the way shopkeepers already speak."),
        ("Consent-aware", "One message per customer per month. Opt-in is part of the ledger."),
        ("No behavior change", "The shopkeeper keeps the habit; Udhaar adds the memory and the nudge."),
    ]
    for i, (title, body) in enumerate(cards):
        x = 0.72 + i * 4.02
        rect(s, x, 5.42, 3.80, 1.30, WHITE, radius=0.10, line=rgb("#E6D9BE"), line_w=1)
        text(s, title, x + 0.20, 5.60, 3.38, 0.28, size=12, color=GREEN, font=HEAD, bold=True)
        text(s, body, x + 0.20, 5.95, 3.40, 0.62, size=9.5, color=MUTED, line_spacing=1.05)
    add_notes(
        s,
        "The competitive frame is not feature parity. It is interface fit. Notebooks are fast but dumb. Ledger apps are smart but typing-heavy. WhatsApp is flexible but manual. Udhaar combines the speed of voice with the reach of WhatsApp and the memory of a ledger.",
    )

    # 9. Go-to-market
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = CREAM
    chrome(s, "Go-to-market", 9)
    headline(s, "Win one street.\nThen the mandi.", y=0.72, size=42)
    text(
        s,
        "A dense, referral-driven entry: ten shops in one neighborhood, then the wholesalers who already serve them.",
        0.74,
        1.92,
        11.4,
        0.38,
        size=13.5,
        color=MUTED,
    )
    steps = [
        ("01", "10 pilot shops", "One street. One owner network. Hands-on onboarding and weekly check-ins."),
        ("02", "Referral loop", "Each shop invites the next. The unit of growth is a trusted introduction, not an ad."),
        ("03", "Wholesaler wedge", "Distributors already visit daily. Give them a reason to bring Udhaar to their retailers."),
        ("04", "WhatsApp onboarding", "The product lives in the channel the shop already uses. No app-store funnel."),
    ]
    for i, (num, title, body) in enumerate(steps):
        x = 0.72 + i * 3.02
        rect(s, x, 2.70, 2.78, 2.38, MINT_2 if i % 2 == 0 else WHITE, radius=0.10, line=rgb("#E6D9BE"), line_w=1)
        text(s, num, x + 0.20, 2.86, 0.52, 0.28, size=16, color=SAFFRON, font=HEAD, bold=True)
        text(s, title, x + 0.20, 3.25, 2.35, 0.52, size=15, color=GREEN, font=HEAD, bold=True)
        text(s, body, x + 0.20, 3.88, 2.38, 1.02, size=9.5, color=MUTED, line_spacing=1.05)
    rect(s, 0.72, 5.42, 6.35, 1.28, GREEN, radius=0.08)
    text(s, "NORTH STAR", 0.98, 5.62, 2.4, 0.22, size=8, color=SAFFRON, bold=True)
    text(
        s,
        "Rupees collected per shop per month.",
        0.98,
        5.84,
        5.80,
        0.58,
        size=18,
        color=CREAM,
        font=HEAD,
        bold=True,
        line_spacing=0.95,
    )
    text(
        s,
        "Not installs. Not entries. Money recovered.",
        0.98,
        6.44,
        5.6,
        0.20,
        size=8.5,
        color=rgb("#B7D8C8"),
    )
    rect(s, 7.30, 5.42, 5.28, 1.28, WHITE, radius=0.08, line=rgb("#E6D9BE"), line_w=1)
    text(s, "PILOT SCORECARD", 7.54, 5.62, 3.6, 0.22, size=8, color=MUTED, bold=True)
    text(
        s,
        "Week-2 retention  ·  reminder send rate",
        7.54,
        5.93,
        4.70,
        0.22,
        size=10,
        color=GREEN,
        bold=True,
    )
    text(
        s,
        "Voice success rate  ·  ₹ collected",
        7.54,
        6.19,
        4.70,
        0.22,
        size=10,
        color=GREEN,
        bold=True,
    )
    add_notes(
        s,
        "The first 90 days are deliberately unscalable. Ten shops, one street, weekly conversations. The only question that matters is whether the shopkeeper still uses it in week two and whether the reminder recovers money. If it does, distribution goes through referrals and wholesalers.",
    )

    # 10. Roadmap and ask
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = CREAM
    chrome(s, "Roadmap & ask", 10)
    headline(s, "Live today.\nTen shops next.", y=0.72, size=42)
    text(s, "BUILT AND DEPLOYED", 0.74, 2.18, 3.6, 0.24, size=8.5, color=MUTED, bold=True)
    built = [
        "Live PWA on Fly.io",
        "Hindi/English voice parsing",
        "Ledger, balances, summary, undo",
        "Consent-aware WhatsApp reminders",
        "Sarvam TTS + 86 backend tests",
    ]
    lines(s, built, 0.74, 2.52, 3.55, 2.20, size=10.5, gap=6, bullet="✓", bullet_color=GREEN)
    text(s, "NEXT 90 DAYS", 4.66, 2.18, 3.6, 0.24, size=8.5, color=MUTED, bold=True)
    next_items = [
        "10 pilot shops in one neighborhood",
        "Meta template + real delivery",
        "Login, backup, and data controls",
        "Retention and collection baseline",
        "One wholesaler partnership",
    ]
    lines(s, next_items, 4.66, 2.52, 3.55, 2.20, size=10.5, gap=6, bullet="→", bullet_color=CLAY)
    rect(s, 8.58, 2.02, 4.02, 3.28, GREEN, radius=0.10)
    text(s, "THE ASK", 8.88, 2.30, 3.3, 0.24, size=9, color=SAFFRON, bold=True)
    text(s, "Help us get\nto ten shops.", 8.88, 2.62, 3.25, 0.92, size=24, color=CREAM, font=HEAD, bold=True, line_spacing=0.96)
    lines(
        s,
        [
            "10 pilot shop introductions",
            "2 distributor conversations",
            "A pre-seed conversation",
        ],
        8.88,
        3.92,
        3.35,
        1.05,
        size=10.5,
        color=CREAM,
        bullet_color=SAFFRON,
        gap=5,
    )
    text(
        s,
        "Use of funds: two quarters of product and pilot support.",
        8.88,
        5.02,
        3.35,
        0.24,
        size=8.5,
        color=rgb("#B7D8C8"),
    )
    rect(s, 0.74, 5.62, 11.86, 1.08, MINT, radius=0.08)
    text(
        s,
        "Speak. Confirm. Get paid.",
        1.02,
        5.86,
        7.0,
        0.52,
        size=28,
        color=GREEN,
        font=HEAD,
        bold=True,
    )
    text(
        s,
        "udhaar-abhinav-jha.fly.dev",
        1.02,
        6.36,
        4.2,
        0.22,
        size=10,
        color=MUTED,
        bold=True,
    )
    text(
        s,
        "github.com/Youngmaster0304/Udhaar",
        8.20,
        6.36,
        4.10,
        0.22,
        size=8.5,
        color=MUTED,
        align=PP_ALIGN.RIGHT,
    )
    add_notes(
        s,
        "We are not claiming traction. We are claiming a live product, a clear wedge, and a measurable next step. The ask is concrete: ten pilot shops, two distributor introductions, and a pre-seed conversation to fund two quarters of product and pilot support.",
    )

    prs.core_properties.title = "Udhaar — Voice-first credit ledger for Indian shopkeepers"
    prs.core_properties.author = "Abhinav Jha"
    prs.core_properties.subject = "10-slide pitch deck"
    prs.core_properties.comments = "Live demo: https://udhaar-abhinav-jha.fly.dev"

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
