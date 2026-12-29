"""Rigenera il PDF A4. Richiede reportlab e Pillow. Eseguire dalla radice del progetto."""
from pathlib import Path
from io import BytesIO
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
import math

ROOT = Path(__file__).resolve().parents[1]
for name, path in [('Fraunces','fraunces.ttf'),('Playfair','playfair-italic.ttf'),('Jost','jost.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(ROOT/'fonts'/path)))
c = canvas.Canvas(str(ROOT/'menu-di-capodanno.pdf'), pagesize=A4)
c.setTitle('Menù di Capodanno 2026')
W,H = A4
navy='#102039'; gold='#9b692a'; paper='#fff9ed'
def col(s): return HexColor(s)
def center(s,y,font,size,color=navy):
    c.setFillColor(col(color)); c.setFont(font,size); c.drawCentredString(W/2,y*mm,s)
def star(x,y,r):
    p=c.beginPath()
    for i in range(8):
        a=math.pi/2+i*math.pi/4; rad=r if i%2==0 else r*.24
        xx=(x+math.cos(a)*rad)*mm; yy=(y+math.sin(a)*rad)*mm
        if not i:p.moveTo(xx,yy)
        else:p.lineTo(xx,yy)
    p.close(); c.setFillColor(col(gold)); c.drawPath(p,fill=1,stroke=0)
def heading(s,y):
    center(s,y,'Fraunces',15,gold)
    half=pdfmetrics.stringWidth(s,'Fraunces',15)/2
    c.setStrokeColor(col(gold));c.setLineWidth(.65)
    for sign in (-1,1):
        c.line(W/2+sign*(half+4*mm),y*mm+4,W/2+sign*(half+13*mm),y*mm+4)
c.setFillColor(col(paper));c.rect(0,0,W,H,fill=1,stroke=0)
c.setStrokeColor(col(gold));c.setLineWidth(.8);c.roundRect(5*mm,5*mm,W-10*mm,H-10*mm,4*mm,fill=0,stroke=1)
hero=Image.open(ROOT/'assets/notte.webp').convert('RGB')
# Il cielo stellato è il fondale della testata.
hero=hero.crop((0,0,hero.width,round(hero.width*58/194)))
buf=BytesIO();hero.save(buf,format='JPEG',quality=94);buf.seek(0)
c.drawImage(ImageReader(buf),8*mm,231*mm,194*mm,58*mm)
center('Menù di',268,'Playfair',19,'#ffdfa5')
center('Capodanno',252,'Fraunces',31,'#ffdfa5')
center('Lonate Pozzolo · 31 dicembre 2026',240,'Jost',10,'#ffdfa5')
def dish(name,asset,y,left):
    im=Image.open(ROOT/'assets'/f'{asset}.webp').convert('RGBA')
    scale=min(34*mm/im.width,18*mm/im.height)
    w,h=im.width*scale,im.height*scale
    x=(32 if left else 178)*mm
    c.drawImage(ImageReader(im),x-w/2,y*mm-h/2,w,h,mask='auto')
    center(name,y-1.6,'Playfair',16)
heading('Antipasti',220)
for j,(name,asset) in enumerate([('Tartine al salmone','tartine'),('Insalata russa','russa'),('Giardiniera','giardiniera'),('Salumi e formaggi','salumi')]):
    dish(name,asset,206-j*19,j%2==0)
heading('Primo',133);dish('Lasagnette al salmone','lasagnette',120,True)
heading('Secondo',104);dish('Dentice al forno con patate','dentice',91,False)
heading('A mezzanotte',75);dish('Cotechino e lenticchie','cotechino',61,True)
for x in (100,105,110):star(x,29,1.9 if x==105 else .9)
center('Buon 2027',16,'Playfair',15,gold)
c.showPage();c.save()
