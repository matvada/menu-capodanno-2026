"""Impagina il menu illustrato blu e oro in A4. Richiede Pillow e ReportLab."""
from pathlib import Path
from io import BytesIO
import argparse
import math
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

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
GOLD = "#edc783"
LIGHT = "#fff0ce"
MUTED = "#e1bb79"

def yy(top):
    return H - top * mm

def center(text, top_baseline, font, size, color=LIGHT):
    c.setFillColor(HexColor(color))
    c.setFont(font, size)
    c.drawCentredString(W / 2, yy(top_baseline), text)

def star(x, top, radius, color=GOLD):
    p = c.beginPath()
    for i in range(8):
        a = math.pi / 2 + i * math.pi / 4
        r = radius if i % 2 == 0 else radius * .24
        px = (x + math.cos(a) * r) * mm
        py = yy(top) + math.sin(a) * r * mm
        if i == 0:
            p.moveTo(px, py)
        else:
            p.lineTo(px, py)
    p.close()
    c.setFillColor(HexColor(color))
    c.drawPath(p, fill=1, stroke=0)

def heading(text, top):
    # Il filetto resta separato dal titolo anche nelle intestazioni più lunghe.
    label = text.upper()
    size = 15.5
    center(label, top, "Fraunces", size, GOLD)
    half = pdfmetrics.stringWidth(label, "Fraunces", size) / (2 * mm)
    y = yy(top) + 2.0 * mm
    c.setStrokeColor(HexColor(MUTED))
    c.setLineWidth(.55)
    for sign in (-1, 1):
        a, b = 105 + sign * (half + 3.5), 105 + sign * (half + 11)
        c.line(a * mm, y, b * mm, y)
        star(b, top - 2, .75, MUTED)

def artwork(asset, x, top, max_width=55, max_height=34):
    im = Image.open(ROOT / "assets" / (asset + ".webp")).convert("RGBA")
    box = im.getchannel("A").getbbox()
    if box:
        im = im.crop(box)
    # Un campionamento adatto alla stampa A4 limita anche il peso del PDF.
    im.thumbnail((480, 480), Image.Resampling.LANCZOS)
    scale = min(max_width / im.width, max_height / im.height)
    w, h = im.width * scale, im.height * scale
    c.drawImage(ImageReader(im), (x - w / 2) * mm, yy(top + h / 2),
                w * mm, h * mm, mask="auto")

def dish(name, asset, top, side, baseline, subtitle=None, height=34):
    x = 28.5 if side == "left" else 181.5
    artwork(asset, x, top, 54, height)
    if subtitle:
        center(name, baseline, "Playfair", 16.2)
        center(subtitle, baseline + 5.2, "PlayfairItalic", 13.8, GOLD)
    else:
        center(name, baseline, "Playfair", 16.2)

# Cornice dipinta a tutta pagina, con il centro libero per la tipografia.
c.drawImage(str(ROOT / "assets" / "cornice-stampa.jpg"), 0, 0, W, H)
center("Capodarremail", 32, "Fraunces", 29, GOLD)
center("2027", 44, "PlayfairItalic", 23, LIGHT)
heading("Antipasti", 57)
dish("Tartine al salmone", "tartine", 71, "left", 73)
dish("Insalata russa", "russa", 89, "right", 91)
dish("Giardiniera", "giardiniera", 107, "left", 109)
dish("Salumi e formaggi", "salumi", 125, "right", 127)
heading("Primo", 142)
dish("Lasagnette al salmone", "lasagnette", 155, "left", 157, height=36)
heading("Secondo", 171)
dish("Dentice al forno", "dentice", 185, "right", 184, "con patate", height=33)
dish("Seppioline in umido", "seppioline", 207, "left", 205, "con piselli", height=34)
heading("Dolci", 222)
dish("Panettone", "panettone", 233, "right", 235, height=34)
heading("A mezzanotte", 248)
dish("Cotechino e lenticchie", "cotechino", 259, "left", 261, height=28)
c.showPage()
c.save()
