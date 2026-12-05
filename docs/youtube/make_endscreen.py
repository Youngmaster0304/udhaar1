from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent / "end-screen.png"

W, H = 1920, 1080
CREAM = "#F7EEDC"
INK = "#17352E"
GREEN = "#0E5B43"
GREEN_DARK = "#093E2E"
MINT = "#DDEFE6"
SAFFRON = "#F2A33A"
CLAY = "#C45B3A"
MUTED = "#4B6B60"

FONT_DIR = Path(r"C:\Windows\Fonts")
F_BLACK = FONT_DIR / "ariblk.ttf"
F_BOLD = FONT_DIR / "arialbd.ttf"
F_REG = FONT_DIR / "arial.ttf"


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size=size)


def centered(draw: ImageDraw.ImageDraw, y: int, text: str, fnt, fill: str) -> None:
    box = draw.textbbox((0, 0), text, font=fnt)
    draw.text(((W - (box[2] - box[0])) / 2, y), text, font=fnt, fill=fill)


def main() -> None:
    canvas = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(canvas)

    draw.ellipse((-260, -300, 520, 480), fill="#EFE3CA")
    draw.ellipse((1500, 720, 2180, 1400), fill=MINT)
    draw.ellipse((1640, -260, 2060, 160), fill="#E9DCC1")

    draw.rounded_rectangle((66, 54, 1854, 1026), radius=32, outline="#D8C7A6", width=3)

    draw.rounded_rectangle((842, 78, 1078, 128), radius=25, fill=GREEN)
    centered(draw, 89, "LIVE PRODUCT DEMO", font(F_BOLD, 20), CREAM)

    logo_font = font(F_BLACK, 44)
    logo_bbox = draw.textbbox((0, 0), "UDHAAR", font=logo_font)
    logo_w = logo_bbox[2] - logo_bbox[0]
    icon_w = 70
    gap = 18
    group_x = (W - (icon_w + gap + logo_w)) // 2

    icon_x, icon_y = group_x, 168
    draw.rounded_rectangle((icon_x, icon_y, icon_x + icon_w, icon_y + icon_w), radius=18, fill=GREEN)
    draw.rounded_rectangle((icon_x + 16, icon_y + 15, icon_x + 54, icon_y + 55), radius=7, fill=CREAM)
    for y, x2 in ((26, 44), (35, 44), (44, 34)):
        draw.rounded_rectangle((icon_x + 23, icon_y + y, icon_x + x2, icon_y + y + 4), radius=2, fill=GREEN)
    draw.ellipse((icon_x + 40, icon_y + 36, icon_x + 67, icon_y + 63), fill=SAFFRON)
    draw.text((icon_x + 48, icon_y + 38), "₹", font=font(F_BLACK, 25), fill=GREEN_DARK)

    draw.text((icon_x + icon_w + gap, 164), "UDHAAR", font=logo_font, fill=GREEN)

    centered(draw, 310, "Thanks for watching.", font(F_BLACK, 104), GREEN)
    centered(draw, 448, "Speak the udhaar.", font(F_BLACK, 62), INK)
    centered(draw, 522, "Get paid.", font(F_BLACK, 62), SAFFRON)

    centered(draw, 646, "TRY THE LIVE DEMO", font(F_BOLD, 22), MUTED)
    centered(draw, 682, "udhaar-abhinav-jha.fly.dev", font(F_BOLD, 42), GREEN)

    centered(draw, 762, "Source code", font(F_BOLD, 20), MUTED)
    centered(draw, 792, "github.com/Youngmaster0304/Udhaar", font(F_REG, 29), INK)

    centered(
        draw,
        906,
        "Hindi + English  ·  Voice-first ledger  ·  WhatsApp reminders  ·  One-tap undo",
        font(F_BOLD, 24),
        MUTED,
    )
    centered(draw, 950, "No typing. No awkward reminder calls.", font(F_REG, 22), "#6B857B")

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((66, 54, 1854, 1026), radius=32, fill=(9, 62, 46, 18))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    canvas.paste(shadow, (0, 0), shadow)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT, format="PNG", optimize=True)
    print(OUT)


if __name__ == "__main__":
    main()
