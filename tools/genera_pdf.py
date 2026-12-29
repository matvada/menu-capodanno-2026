"""Compone il menu illustrato blu e oro in A4 con Pillow e ReportLab."""
from pathlib import Path
import argparse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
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
c.drawImage(str(ROOT / "assets" / "menu-illustrato.jpg"), 0, 0, W, H)

def center(text, top, font, size, color=IVORY, width=70):
    measured = pdfmetrics.stringWidth(text, font, size)
    if measured > width * mm:
        size *= width * mm / measured
    c.setFillColor(HexColor(color))
    c.setFont(font, size)
    c.drawCentredString(W / 2, H - top * mm, text)

def heading(text, top):
    label = text.upper()
    size = 14
    center(label, top, "Fraunces", size, GOLD, 60)
    half = pdfmetrics.stringWidth(label, "Fraunces", size) / (2 * mm)
    y = H - (top - 1.8) * mm
    c.setStrokeColor(HexColor(GOLD))
    c.setLineWidth(.55)
    for sign in (-1, 1):
        c.line((105 + sign * (half + 2.5)) * mm, y,
               (105 + sign * (half + 7)) * mm, y)

def dish(text, top, subtitle=None):
    center(text, top, "Playfair", 15)
    if subtitle:
        center(subtitle, top + 5.2, "PlayfairItalic", 12.5, GOLD)

center("Capodarremail", 32, "Fraunces", 24, GOLD, 72)
center("2027", 42, "PlayfairItalic", 18, IVORY)
heading("Antipasti", 53)
dish("Tartine al salmone", 64)
dish("Insalata russa", 77)
dish("Giardiniera", 92)
dish("Salumi e formaggi", 106)
heading("Primo", 120)
dish("Lasagnette al salmone", 136)
heading("Secondo", 148)
dish("Dentice al forno", 162, "con patate")
dish("Seppioline in umido", 187, "con piselli")
heading("Dolci", 207)
dish("Panettone", 221)
heading("A mezzanotte", 236)
dish("Cotechino e lenticchie", 251)
c.showPage()
c.save()
