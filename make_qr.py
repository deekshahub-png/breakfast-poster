"""
Makes the WhatsApp QR code for the breakfast poster number.

The QR points at https://breakfastposter.wwistrichy.com (not straight at
wa.me), so if the WhatsApp number ever changes, only vercel.json needs editing
and printed QR codes keep working.

Output:
  QR-breakfast poster/breakfast_whatsapp_qr.png   plain QR with the school logo in the middle
  QR-breakfast poster/breakfast_whatsapp_card.png printable card with heading and instructions

Usage:  python make_qr.py      (needs: pip install "qrcode[pil]")
"""
import pathlib

import qrcode
from PIL import Image, ImageDraw, ImageFont

LINK = "https://breakfastposter.wwistrichy.com"
BASE = pathlib.Path(__file__).resolve().parent
OUT = BASE / "QR-breakfast poster"
LOGO = BASE / "logo.png"

INK = (42, 29, 20)
MUTED = (107, 88, 72)
ACCENT = (194, 65, 12)
PAPER = (251, 244, 234)
WHITE = (255, 255, 255)


def font(names, size):
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


BOLD = ["georgiab.ttf", "segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
SEMI = ["seguisb.ttf", "segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
REG = ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]


def make_qr() -> Image.Image:
    # H = 30% error correction, so the logo in the middle doesn't break scanning
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=24, border=2)
    qr.add_data(LINK)
    qr.make(fit=True)
    img = qr.make_image(fill_color=INK, back_color=WHITE).convert("RGB")

    if LOGO.exists():
        side = img.size[0] // 5
        logo = Image.open(LOGO).convert("RGBA")
        logo.thumbnail((side, side), Image.LANCZOS)
        pad = side // 7
        box = Image.new("RGB", (logo.width + 2 * pad, logo.height + 2 * pad), WHITE)
        box.paste(logo, (pad, pad), logo)
        pos = ((img.width - box.width) // 2, (img.height - box.height) // 2)
        img.paste(box, pos)
    return img


def centered(draw, y, text, f, fill, width):
    w = draw.textlength(text, font=f)
    draw.text(((width - w) / 2, y), text, font=f, fill=fill)


def make_card(qr_img: Image.Image) -> Image.Image:
    W, H = 1240, 1754  # A5-ish at 150 dpi / A6 at 300 dpi
    card = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((40, 40, W - 40, H - 40), radius=48, outline=(236, 217, 198), width=6, fill=PAPER)

    y = 110
    if LOGO.exists():
        logo = Image.open(LOGO).convert("RGBA")
        logo.thumbnail((150, 150), Image.LANCZOS)
        card.paste(logo, ((W - logo.width) // 2, y), logo)
        y += logo.height + 30

    centered(d, y, "WISDOM WEALTH INTERNATIONAL SCHOOL", font(SEMI, 40), ACCENT, W); y += 80
    centered(d, y, "Healthy Breakfast", font(BOLD, 92), INK, W); y += 110
    centered(d, y, "on WhatsApp", font(BOLD, 92), INK, W); y += 150

    q = qr_img.resize((700, 700), Image.NEAREST)
    fw = q.width + 60
    fx = (W - fw) // 2
    d.rounded_rectangle((fx - 8, y - 8, fx + fw + 8, y + fw + 8), radius=40, fill=ACCENT)
    d.rounded_rectangle((fx, y, fx + fw, y + fw), radius=32, fill=WHITE)
    card.paste(q, (fx + 30, y + 30))
    y += fw + 70

    centered(d, y, "Scan with your phone camera", font(SEMI, 46), INK, W); y += 66
    centered(d, y, "to open our breakfast chat", font(REG, 42), MUTED, W); y += 80
    centered(d, y, "breakfastposter.wwistrichy.com", font(SEMI, 40), ACCENT, W)
    return card


def main():
    OUT.mkdir(exist_ok=True)
    qr_img = make_qr()
    qr_img.save(OUT / "breakfast_whatsapp_qr.png")
    make_card(qr_img).save(OUT / "breakfast_whatsapp_card.png", dpi=(300, 300))
    print("Saved:", *(p.relative_to(BASE) for p in sorted(OUT.glob("*.png"))))


if __name__ == "__main__":
    main()
