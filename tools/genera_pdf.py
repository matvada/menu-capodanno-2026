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
c.setTitle('Capodarremail 2027')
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
hero=Image.open(ROOT/'assets/cielo.webp').convert('RGB')
hero=hero.crop((0,0,hero.width,round(hero.width*58/194)))
buf=BytesIO();hero.save(buf,format='JPEG',quality=94);buf.seek(0)
c.drawImage(ImageReader(buf),8*mm,231*mm,194*mm,58*mm)
clock=Image.open(ROOT/'assets/orologio.webp').convert('RGBA')
c.drawImage(ImageReader(clock),16*mm,239*mm,40*mm,40*mm,mask='auto')
c.drawImage(ImageReader(clock),154*mm,239*mm,40*mm,40*mm,mask='auto')
for x in (36,174):
    y=239+40*(1-.522)
    c.setStrokeColor(col('#795020'));c.setLineCap(1)
    c.setLineWidth(1.7);c.line(x*mm,y*mm,x*mm,(y+6)*mm)
    c.setLineWidth(1.1);c.line(x*mm,y*mm,x*mm,(y+9)*mm)

center('Capodarremail',260,'Fraunces',27,'#ffdfa5')
center('2027',244,'Playfair',18,'#ffdfa5')
def dish(name,asset,y,left):
    im=Image.open(ROOT/'assets'/f'{asset}.webp').convert('RGBA')
    scale=min(34*mm/im.width,15*mm/im.height)
    w,h=im.width*scale,im.height*scale
    x=(32 if left else 178)*mm
    c.drawImage(ImageReader(im),x-w/2,y*mm-h/2,w,h,mask='auto')
    center(name,y-1.6,'Playfair',16)
heading('Antipasti',220)
for j,(name,asset) in enumerate([('Tartine al salmone','tartine'),('Insalata russa','russa'),('Giardiniera','giardiniera'),('Salumi e formaggi','salumi')]):
    dish(name,asset,205-j*17,j%2==0)
heading('Primo',139);dish('Lasagnette al salmone','lasagnette',126,True)
heading('Secondo',112)
dish('Dentice al forno con patate','dentice',99,False)
dish('Seppioline in umido con piselli','seppioline',82,True)
heading('A mezzanotte',68);dish('Cotechino e lenticchie','cotechino',54,False)
for x in (100,105,110):star(x,29,1.9 if x==105 else .9)
center('Buon 2027',16,'Playfair',15,gold)
c.showPage();c.save()
