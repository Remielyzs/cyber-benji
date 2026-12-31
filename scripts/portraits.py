"""Make a portrait-only contact sheet and offline magnifiable catalog."""
from pathlib import Path
import sys
from io import BytesIO
from PIL import Image
from playwright.sync_api import sync_playwright
from build_benji_card import ROOT, LORE, portrait
EMBLEMS=[v[1] for v in LORE.values()]

def bake():
    for e in EMBLEMS:
        path=ROOT/'assets'/'court'/(e+'.png')
        img=Image.open(path).convert('RGBA')
        x,y,w,h=img.getchannel('A').getbbox()
        if min(x,y,img.width-w,img.height-h)<2: raise ValueError('cropped '+e)
        img=img.crop((x,y,w,h))
        img.thumbnail((888,888),Image.Resampling.LANCZOS)
        out=Image.new('RGBA',(960,960));out.alpha_composite(img,((960-img.width)//2,(960-img.height)//2))
        out.save(path.with_suffix('.webp'),quality=94,method=5)


def render(folder):
    html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>赛博本纪 · 二十二御像</title><style>*{box-sizing:border-box}body{background:#131329;color:#ffdfa1;margin:0}main{display:grid;grid-template-columns:repeat(4,1fr);max-width:1600px;margin:auto}button{border:0;background:none;cursor:zoom-in;padding:0;color:inherit;font:1.2rem KaiTi,serif}button:focus-visible{outline:2px solid gold;outline-offset:-3px}img{display:block;width:100%;height:auto}span{display:block;padding-bottom:18px}dialog{border:1px solid #d5ab6d;background:#19162d;color:inherit;width:min(92vw,78vh);padding:0}dialog button{cursor:zoom-out;width:100%}dialog::backdrop{background:#060615de}@media(max-width:720px){main{grid-template-columns:repeat(2,1fr)}}</style><main>'''
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge')
        page=browser.new_page(viewport={'width':400,'height':400},offline=True)
        sheet=Image.new('RGB',(1600,2400),'#131329')
        for i,e in enumerate(EMBLEMS):
            uri=portrait(e)
            page.set_content(f'<body style="margin:0;background:#131329"><img width="400" src="{uri}">')
            im=Image.open(BytesIO(page.screenshot()))
            assert page.evaluate('document.images[0].naturalWidth===960'),e
            sheet.paste(im,(400*(i%4+(i>=20)),400*(i//4)))
            html+=f'<button><img alt="{e}纹" src="{uri}"><span>{e}</span></button>'
        sheet.save(folder/'二十二御像.png')
        for name,(_,e,*_) in LORE.items(): html=html.replace(f'<span>{e}</span>',f'<span>{name} · {e}</span>')
        html+='''</main><dialog><button aria-label="收起御像"></button></dialog><script>const d=document.querySelector('dialog');document.querySelectorAll('main button').forEach(b=>b.onclick=()=>{d.firstChild.innerHTML=b.innerHTML;d.showModal()});d.onclick=()=>d.close()</script></html>'''
        out=folder/'二十二御像.html'
        out.write_text(html,encoding='utf8');page.goto(out.as_uri());page.locator('main button').first.click();assert page.locator('dialog').is_visible();page.keyboard.press('Escape');assert not page.locator('dialog').is_visible()
        browser.close()

if __name__=='__main__':
    if '--bake' in sys.argv: bake()
    render(Path(sys.argv[1]).resolve())
