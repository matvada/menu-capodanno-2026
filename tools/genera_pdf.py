"""Compone il menu A4 con gli stessi file illustrati utilizzati dal sito."""
from pathlib import Path
from io import BytesIO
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

def center(text, top, font, size, color=IVORY, width=76):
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

def dish(text, asset, baseline, side, subtitle=None, height=26):
    art(asset, side, baseline - 2.5, height=height)
    center(text, baseline, "Playfair", 14.5)
    if subtitle:
        center(subtitle, baseline + 5, "PlayfairItalic", 12, GOLD)

center("Capodarremail", 32, "Fraunces", 24, GOLD, 72)
center("2027", 42, "PlayfairItalic", 18)
heading("Antipasti", 53)
dish("Tartine al salmone", "tartine-lompo", 64, "left", "con uova di lompo")
dish("Insalata russa", "russa", 77, "right")
dish("Giardiniera", "giardiniera", 90, "left")
dish("Salumi e formaggi", "salumi", 103, "right")
dish("Ostriche", "ostriche", 116, "left")
heading("Primo", 128)
dish("Lasagnette al salmone", "lasagnette", 140, "right", height=30)
heading("Secondo", 152)
dish("Ricciola al forno", "ricciola", 165, "left", "con patate e patata dolce", 30)
dish("Seppioline in umido", "seppioline", 185, "right", "con piselli", 30)
heading("Dolci", 198)
dish("Panettone", "panettone", 209, "right", height=24)
dish("Frutta secca e assaggini vari", "frutta-assaggi", 222, "left", height=26)
heading("Cantina", 229)
art("cantina", "right", 241, width=42, height=28)
center("Selezione di vini", 238, "Playfair", 14.5)
center("a tutto pasto", 243, "PlayfairItalic", 12, GOLD)
center("Champagne e vino bianco", 248, "PlayfairItalic", 10.5, GOLD)
heading("A mezzanotte", 253)
dish("Cotechino e lenticchie", "cotechino", 260, "left", height=22)
c.showPage()
c.save()
