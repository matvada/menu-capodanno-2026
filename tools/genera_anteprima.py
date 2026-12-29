"""Crea la tavola di condivisione usando le illustrazioni del sito."""
from pathlib import Path
import subprocess
import tempfile
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader

ROOT = Path(__file__).resolve().parents[1]
for name, filename in [("Fraunces", "fraunces.ttf"), ("PlayfairItalic", "playfair-italic.ttf")]:
    pdfmetrics.registerFont(TTFont(name, str(ROOT / "fonts" / filename)))

def picture(c, name, x, y, w, h):
    with Image.open(ROOT / "assets" / (name + ".webp")) as image:
        c.drawImage(ImageReader(image.convert("RGBA")), x, y, w, h, mask="auto")

with tempfile.TemporaryDirectory() as temp:
    pdf = Path(temp) / "anteprima.pdf"
    c = canvas.Canvas(str(pdf), pagesize=(1200, 630), pageCompression=1)
    picture(c, "cielo", 0, 0, 1200, 630)
    c.setStrokeColor(HexColor("#ad8248"))
    c.setLineWidth(1)
    c.roundRect(20, 20, 1160, 590, 18, stroke=1, fill=0)
    c.setStrokeColor(HexColor("#705735"))
    c.roundRect(28, 28, 1144, 574, 14, stroke=1, fill=0)
    picture(c, "fuoco", 65, 440, 165, 110)
    picture(c, "fuoco", 1030, 456, 110, 75)
    # Orologio e lancette della copertina.
    picture(c, "orologio", 770, 111, 350, 346)
    cx, cy = 945, 457 - 346 * .5217
    c.setStrokeColor(HexColor("#825122"))
    c.setLineCap( round(1) )
    c.setLineWidth(5)
    c.line(cx, cy, cx, cy + 61)
    c.setLineWidth(4)
    c.line(cx, cy, cx, cy + 89)
    c.setFillColor(HexColor("#bd843c"))
    c.circle(cx, cy, 5, fill=1, stroke=0)
    for label, font, size, y, color in [
        ("Capodarremail", "Fraunces", 77, 345, "#ffe1a3"),
        ("2027", "PlayfairItalic", 145, 202, "#edc783"),
    ]:
        c.setFont(font, size)
        c.setFillColor(HexColor(color))
        c.drawCentredString(410, y, label)
    c.setStrokeColor(HexColor("#ad8248"))
    c.setLineWidth(1.2)
    c.line(265, 150, 384, 150)
    c.line(436, 150, 555, 150)
    c.setFillColor(HexColor("#edc783"))
    p = c.beginPath()
    p.moveTo(410, 161)
    for x, y in [(413,153),(421,150),(413,147),(410,139),(407,147),(399,150),(407,153)]:
        p.lineTo(x, y)
    p.close()
    c.drawPath(p, fill=1, stroke=0)
    c.showPage()
    c.save()
    subprocess.run(["pdftoppm", "-r", "72", "-jpeg", "-jpegopt", "quality=92",
                    "-singlefile", str(pdf), str(Path(temp) / "card")], check=True)
    subprocess.run(["cp", str(Path(temp) / "card.jpg"),
                    str(ROOT / "assets" / "anteprima-whatsapp.jpg")], check=True)
