"""Render the two secret cards with Pillow and Windows system fonts."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'web/bonus'
OUT.mkdir(exist_ok=True)
art=Image.open(ROOT/'assets/court/令.webp').convert('RGBA')
art=art.crop(art.getbbox());art.thumbnail((780,770),Image.Resampling.LANCZOS)
gold='#f4cc81'; ivory='#fff2cf'; mint='#bcdfbd'; red='#b1372c'
for en in (False,True):
    im=Image.new('RGB',(1080,1620),'#0a1e22');d=ImageDraw.Draw(im)
    rng=random.Random(23)
    for r in range(765,0,-3):
        u=1-r/765;d.ellipse((540-r,755-r,540+r,755+r),fill=(10+int(45*u),30+int(78*u),34+int(56*u)))
    for i in range(500):
        x,y=rng.randrange(52,1028),rng.randrange(60,1550);r=rng.choice([1,1,2]);d.ellipse((x-r,y-r,x+r,y+r),fill=rng.choice(['#4c6a58','#82917a','#b8ac79']))
    for r in (412,425):d.ellipse((540-r,759-r,540+r,759+r),outline='#af9759',width=2)
    for i in range(120):
        ang=math.pi*i/60;d.line([(540+r*math.cos(ang),759+r*math.sin(ang)) for r in (425,450 if i%5==0 else 434)],gold,2)
    for pad in (27,40):d.rounded_rectangle((pad,pad,1079-pad,1619-pad),34,outline=gold,width=3 if pad==27 else 1)
    for x in (81,999):
        for y in (81,1539):d.polygon([(x-16,y),(x,y-21),(x+16,y),(x,y+21)],fill=gold)
    def text(y,s,n,col=ivory,face='msyhbd.ttc',x=540,width=940):
        f=ImageFont.truetype('C:/Windows/Fonts/'+face,n)
        while f.getlength(s)>width:n-=1;f=ImageFont.truetype('C:/Windows/Fonts/'+face,n)
        a,b,c,h=f.getbbox(s);d.text((x-(a+c)/2,y-(b+h)/2),s,font=f,fill=col)
    text(101,'CYBER BENJI    /    SECRET   00' if en else '赛 博 本 纪     ·     隐 藏 款    〇 〇',34,gold)
    text(223,'Chairfrog' if en else '蛙委员长',126 if en else 146,ivory,'georgiab.ttf' if en else 'simkai.ttf')
    text(337,'The Two-Pixel Commander' if en else '微 操 大 师   ·   蛙 中 正',46,mint)
    shadow=Image.new('L',im.size);x=(1080-art.width)//2;shadow.paste(art.getchannel('A'),(x,439));im.paste('#001317',(0,0,*im.size),shadow.filter(ImageFilter.GaussianBlur(25)));im.paste(art,(x,412),art)
    d.rounded_rectangle((118,1222,962,1336),18,fill=red,outline=gold,width=3)
    text(1279,'“Two pixels to the left.”' if en else '「往左挪两像素。」',69,ivory,'georgiab.ttf' if en else 'simkai.ttf',width=797)
    text(1410,'He gave his staff free rein.' if en else '公好放权，事无巨细，',53,ivory,'georgia.ttf' if en else 'simkai.ttf')
    text(1484,'Then he took the mouse.' if en else '皆亲授方略。',53,ivory,'georgia.ttf' if en else 'simkai.ttf')
    im.save(OUT/('chair-en.png' if en else 'chair.png'))
