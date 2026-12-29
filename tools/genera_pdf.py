"""Compone il menu A4 con gli stessi file illustrati utilizzati dal sito."""
from pathlib import Path
import argparse
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--output", type=Path, default=ROOT / "menu-di-capodanno.pdf")
args = parser.parse_args()
for name, filename in [
    ("Fraunces", "fraunces.ttf"),
    ("Playfair", "playfair-regular.ttf"),
    ("PlayfairItalic", "playfair-italic.ttf"),
]:
    pdfmetrics.registerFont(TTFont(name, str(ROOT / "fonts" / filename)))

c = canvas.Canvas(str(args.output), pagesize=A4, pageCompression=1)
c.setTitle("Capodarremail 2027")
c.setSubject("Menù illustrato di Capodanno")
W, H = A4
GOLD, IVORY = "#edc783", "#fff0ce"
c.drawImage(str(ROOT / "assets" / "menu-cornice.jpg"), 0, 0, W, H)

def center(text, top, font, size, color=IVORY, width=68):
    measured = pdfmetrics.stringWidth(text, font, size)
    if measured > width * mm:
        size *= width * mm / measured
    c.setFillColor(HexColor(color))
    c.setFont(font, size)
    c.drawCentredString(W / 2, H - top * mm, text)

def heading(text, top):
    label, size = text.upper(), 14
    center(label, top, "Fraunces", size, GOLD, 60)
    half = pdfmetrics.stringWidth(label, "Fraunces", size) / (2 * mm)
    y = H - (top - 1.8) * mm
    c.setStrokeColor(HexColor(GOLD))
    c.setLineWidth(.55)
    for sign in (-1, 1):
        c.line((105 + sign * (half + 2.5)) * mm, y,
               (105 + sign * (half + 7)) * mm, y)

def art(asset, side, top, width=60, height=26):
    # Decodifica il WebP del sito mantenendone il canale alfa.
    with Image.open(ROOT / "assets" / (asset + ".webp")) as source:
        im = source.convert("RGBA")
    im.thumbnail((460, 460), Image.Resampling.LANCZOS)
    scale = min(width * mm / im.width, height * mm / im.height)
    w, h = im.width * scale, im.height * scale
    x = (32 if side == "left" else 178) * mm
    c.drawImage(ImageReader(im), x - w / 2, H - top * mm - h / 2,
                w, h, mask="auto")

def dish(text, asset, baseline, side, subtitle=None, height=22):
    # L'illustrazione è centrata sul gruppo di righe della propria portata.
    lines = [subtitle] if isinstance(subtitle, str) else (subtitle or [])
    optical_center = baseline + (len(lines) * 2.3 - 1.7) if lines else baseline - 2
    art(asset, side, optical_center, width=57, height=height)
    center(text, baseline, "Playfair", 14.5)
    for index, line in enumerate(lines):
        center(line, baseline + 4.6 * (index + 1), "PlayfairItalic", 11.5, GOLD)

# Le coordinate sono espresse in millimetri dal bordo superiore.
# Le intestazioni e le portate hanno spaziature costanti per tutta la pagina.
center("Capodarremail", 32, "Fraunces", 24, GOLD, 54)
center("2027", 58, "PlayfairItalic", 88, GOLD, 80)
heading("Antipasti", 69)
dish("Tartine miste", "tartine-miste", 77, "left",
     ["salmone, uova di lompo, gamberetti", "alici e burrata"], 18)
dish("Insalata russa", "russa", 94, "right", height=18)
dish("Giardiniera", "giardiniera", 102, "left", height=18)
dish("Salumi e formaggi", "salumi", 111, "right", height=18)
dish("Ostriche", "ostriche", 120, "left", height=18)
dish("Baccalà mantecato", "baccala", 130, "right", "su letto di polenta croccante", 19)

heading("Primo", 143)
dish("Lasagnette al salmone", "lasagnette", 153, "left", height=24)

heading("Secondo", 164)
dish("Ricciola al forno", "ricciola", 175, "right", "con patate e patata dolce", 24)
dish("Seppioline in umido", "seppioline", 190, "left", "con piselli", 24)

heading("Dolci", 204)
dish("Panettone", "panettone", 215, "right", height=21)
dish("Frutta secca e assaggini vari", "frutta-assaggi", 226, "left", height=22)

heading("Cantina", 236)
art("cantina", "right", 243, width=38, height=22)
center("Selezione di vini", 246, "Playfair", 14.5)
center("a tutto pasto", 250.6, "PlayfairItalic", 11.5, GOLD)

heading("A mezzanotte", 257)
art("cotechino", "left", 260, width=50, height=19)
center("Cotechino e lenticchie", 263, "Playfair", 14.5, width=48)
c.showPage()
c.save()
