from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SHOT = ROOT / "docs" / "pitch" / "shots" / "home.png"
OUT = Path(__file__).resolve().parent / "thumbnail.png"

W, H = 1280, 720
CREAM = "#F7EEDC"
INK = "#17352E"
GREEN = "#0E5B43"
GREEN_DARK = "#093E2E"
MINT = "#DDEFE6"
SAFFRON = "#F2A33A"
CLAY = "#C45B3A"

FONT_DIR = Path(r"C:\Windows\Fonts")
F_BLACK = FONT_DIR / "ariblk.ttf"
F_BOLD = FONT_DIR / "arialbd.ttf"
F_REG = FONT_DIR / "arial.ttf"


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size=size)


def rounded_phone(source: Image.Image, size: tuple[int, int]) -> Image.Image:
    width, height = size
    phone = ImageOps_fit(source, size)
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, width, height), radius=40, fill=255)
    rounded = Image.new("RGBA", size, (0, 0, 0, 0))
    rounded.paste(phone, (0, 0), mask)
    return rounded


def ImageOps_fit(source: Image.Image, size: tuple[int, int]) -> Image.Image:
    target_w, target_h = size
    src_w, src_h = source.size
    scale = max(target_w / src_w, target_h / src_h)
    new_size = (round(src_w * scale), round(src_h * scale))
    resized = source.resize(new_size, Image.Resampling.LANCZOS)
    left = (new_size[0] - target_w) // 2
    top = round((new_size[1] - target_h) * 0.10)
    return resized.crop((left, top, left + target_w, top + target_h))


def main() -> None:
    canvas = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(canvas)

    draw.ellipse((690, 60, 1260, 690), fill="#EFE3CA")
    draw.ellipse((1010, -160, 1450, 270), fill=MINT)

    pill_font = font(F_BOLD, 21)
    pill_text = "LIVE PRODUCT DEMO"
    pill_w = draw.textbbox((0, 0), pill_text, font=pill_font)[2] + 44
    draw.rounded_rectangle((72, 56, 72 + pill_w, 106), radius=25, fill=GREEN)
    draw.text((94, 68), pill_text, font=pill_font, fill=CREAM)

    draw.rounded_rectangle((72, 142, 142, 212), radius=18, fill=GREEN)
    draw.rounded_rectangle((88, 157, 126, 197), radius=7, fill=CREAM)
    for y, x2 in ((168, 116), (177, 116), (186, 106)):
        draw.rounded_rectangle((95, y, x2, y + 4), radius=2, fill=GREEN)
    rupee_font = font(F_BLACK, 25)
    draw.ellipse((112, 178, 139, 205), fill=SAFFRON)
    draw.text((120, 180), "₹", font=rupee_font, fill=GREEN_DARK)

    draw.text((162, 157), "UDHAAR", font=font(F_BLACK, 40), fill=GREEN)

    draw.text((72, 246), "SPEAK THE", font=font(F_BLACK, 46), fill=CLAY)
    draw.text((69, 292), "UDHAAR.", font=font(F_BLACK, 104), fill=GREEN)
    draw.text((69, 412), "GET PAID.", font=font(F_BLACK, 104), fill=SAFFRON)

    draw.text(
        (76, 556),
        "Voice-first credit ledger for Indian shopkeepers",
        font=font(F_REG, 29),
        fill=INK,
    )
    draw.text(
        (76, 600),
        "Hindi + English  ·  WhatsApp reminders  ·  One-tap undo",
        font=font(F_BOLD, 23),
        fill="#4B6B60",
    )

    phone_source = Image.open(SHOT).convert("RGB")
    phone_size = (318, 640)
    phone = rounded_phone(phone_source, phone_size)

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((852, 72, 852 + 354, 72 + 676), radius=54, fill=(9, 62, 46, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    canvas.paste(shadow, (0, 0), shadow)

    draw.rounded_rectangle((846, 46, 1206, 726), radius=58, fill=CREAM)
    draw.rounded_rectangle((846, 46, 1206, 726), radius=58, outline=GREEN, width=6)
    canvas.paste(phone, (868, 64), phone)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT, format="PNG", optimize=True)
    print(OUT)


if __name__ == "__main__":
    main()
