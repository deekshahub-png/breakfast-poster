"""
Makes the WhatsApp QR code for the breakfast poster number.

The QR points at https://breakfastposter.wwistrichy.com (not straight at
wa.me), so if the WhatsApp number ever changes, only vercel.json needs editing
and printed QR codes keep working.

Output:
  QR-breakfast poster/breakfast_whatsapp_qr.png   plain QR (no logo, for easy scanning)
  QR-breakfast poster/breakfast_whatsapp_card.png printable card with heading and instructions
  QR-breakfast poster/AI Mela poster.html     AI Mela poster (add photos, then download)

Usage:  python make_qr.py      (needs: pip install "qrcode[pil]")
"""
import base64
import io
import pathlib

import qrcode
from PIL import Image, ImageChops, ImageDraw, ImageFont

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
    # Plain QR, no logo: fewer, bigger squares scan faster on older phones.
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=24, border=2)
    qr.add_data(LINK)
    qr.make(fit=True)
    return qr.make_image(fill_color=(0, 0, 0), back_color=WHITE).convert("RGB")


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


def data_uri(path: pathlib.Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()


def trimmed_logo_uri() -> str:
    """logo.png has big white margins (logo fills only the middle third); crop them for the poster."""
    logo = Image.open(LOGO).convert("RGB")
    mask = ImageChops.difference(logo, Image.new("RGB", logo.size, WHITE)).convert("L").point(lambda v: 255 if v > 25 else 0)
    l, t, r, b = mask.getbbox()
    pad = 6
    logo = logo.crop((max(l - pad, 0), max(t - pad, 0), min(r + pad, logo.width), min(b + pad, logo.height)))
    buf = io.BytesIO()
    logo.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def photo_uri(name: str) -> str:
    """Presenter photo from OUT/photos/<name>.jpg (already cropped to face and shoulders), or "" if missing.

    The photos folder and the finished poster are in .gitignore: the GitHub repo is public
    and these are photos of students, so they stay on this computer only.
    """
    path = OUT / "photos" / f"{name}.jpg"
    if not path.exists():
        return ""
    return "data:image/jpeg;base64," + base64.b64encode(path.read_bytes()).decode()


def make_ai_mela_poster(qr_png: pathlib.Path) -> pathlib.Path:
    """Fill ai_mela_poster_template.html with the QR, logo and photos, so the page is one self-contained file."""
    html = (BASE / "ai_mela_poster_template.html").read_text(encoding="utf-8")
    html = html.replace("__QR__", data_uri(qr_png)).replace("__LOGO__", trimmed_logo_uri())
    html = html.replace("__PHOTO1__", photo_uri("R_Deeksha")).replace("__PHOTO2__", photo_uri("V_Deeksha"))
    out = OUT / "AI Mela poster.html"
    out.write_text(html, encoding="utf-8")
    return out


def main():
    OUT.mkdir(exist_ok=True)
    qr_img = make_qr()
    qr_png = OUT / "breakfast_whatsapp_qr.png"
    qr_img.save(qr_png)
    make_card(qr_img).save(OUT / "breakfast_whatsapp_card.png", dpi=(300, 300))
    make_ai_mela_poster(qr_png)
    print("Saved:", *(p.relative_to(BASE) for p in sorted(OUT.iterdir())))


if __name__ == "__main__":
    main()
