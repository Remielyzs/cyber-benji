"""Run with uv run --with playwright python -X utf8 cyber-benji/scripts/review_cards.py"""
from pathlib import Path
from html import escape
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from hashlib import sha256
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
import sys

BASE = Path(__file__).resolve().parents[2]
OUT = BASE/'赛博本纪·二十二型图鉴'
STYLE = '''*{box-sizing:border-box}body{margin:0;color:#f1ebf4;background:#0b0b1e;font:18px/1.8 'Microsoft YaHei',sans-serif}header,article{width:min(1100px,92%);margin:auto}header{padding:42px 0 25px}h1,h2,blockquote{font-family:KaiTi,serif;color:#ffe0a6}h1{font-size:clamp(32px,5vw,50px);margin:0 0 16px}nav{display:flex;flex-wrap:wrap;gap:6px 22px}a{color:#c3deee;text-underline-offset:5px}article{display:grid;grid-template-columns:39% 1fr;align-items:center;gap:5%;border-top:1px solid #544962;padding:44px 0}img{width:100%;display:block}h2{font-size:clamp(32px,4vw,46px);margin:8px 0;line-height:1.2}small{letter-spacing:.1em;color:#bdb9d2}strong{color:#ebc583;font-weight:normal}blockquote{font-size:1.4em;border-block:1px solid #524863;padding:16px 0;margin:22px 0;line-height:1.6}footer{color:#b6d6ee;font-size:.92em}aside{margin-top:22px;font-size:.85em}aside a{margin-right:20px}@media(max-width:720px){article{display:block;padding:30px 0}img{width:min(88%,350px);margin:0 auto 20px}body{font-size:16px}}@page{size:1200px 840px;margin:0}@media print{body{print-color-adjust:exact;-webkit-print-color-adjust:exact}header,aside{display:none}article{width:1200px;height:840px;padding:48px 64px;border:0;grid-template-columns:480px 1fr;break-inside:avoid;break-after:page;font-size:22px}article:last-child{break-after:auto}}'''


def main():
    with TemporaryDirectory() as tmp:
        with ZipFile(BASE/'emperor-type.zip') as z:
            z.extractall(tmp)
        sys.path.insert(0,str(Path(tmp)/'emperor-type/scripts'))
        import build_benji_card as c
        from deliver import render_png
        for folder in ['高清牌面','图文合页']:
            (OUT/folder).mkdir(exist_ok=True,parents=True)
        def draw(t):
            dest=OUT/'高清牌面'/(t['title']+'.png')
            if not render_png(c.front_html(t),dest): raise RuntimeError(t['title'])
            return sha256(dest.read_bytes()).digest()
        with ThreadPoolExecutor(3) as pool:
            assert len(set(pool.map(draw,c.TYPES)))==22
        sections=[];nav=[];text=['# 赛博本纪 · 二十二型公共说明']
        for i,t in enumerate(c.TYPES,1):
            n=t['title'];alias,honor,body,quote,tags=map(escape,c.PROFILES[n]);tag='　'.join('#'+x for x in tags.split())
            nav.append(f'<a href="#{n}">{n}</a>')
            sections.append(f'''<article id="{n}"><a href="高清牌面/{n}.png"><img alt="{n} · {alias}" src="高清牌面/{n}.png"></a><section><small>{i:02} / 22　·　{n}　·　{t['rar']}</small><h2>{alias}</h2><strong>{honor}</strong><p>{body}</p><blockquote>{quote}</blockquote><footer>{tag}</footer><aside><a href="图文合页/{n}.png">看图文合页</a><a href="#top">回到目录 ↑</a></aside></section></article>''')
            text.append(f'## {n} · {alias}（{t["rar"]}）\n\n{honor}\n\n{body}\n\n> {quote}\n\n{tag}')
        index=OUT/'index.html';index.write_text(f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>赛博本纪 · 二十二型</title><style>{STYLE}</style><header id="top"><h1>赛博本纪 · 二十二型</h1><nav>{"".join(nav)}</nav></header>{"".join(sections)}</html>',encoding='utf8')
        (OUT/'公共说明.md').write_text('\n\n'.join(text),encoding='utf8')
        with sync_playwright() as pw:
            b=pw.chromium.launch(channel='msedge');p=b.new_page(offline=True,viewport={'width':1200,'height':840});p.goto(index.as_uri());p.evaluate('Promise.all([...document.images].map(i=>i.decode()))');assert p.evaluate('Array.from(document.images).every(i=>i.naturalWidth===1080&&i.naturalHeight===1620)');p.emulate_media(media='print');assert p.evaluate('Array.from(document.querySelectorAll("article")).every(a=>a.scrollHeight<=840&&a.scrollWidth<=1200)');p.pdf(path=str(OUT/'二十二型图鉴.pdf'),print_background=True,prefer_css_page_size=True)
            for i,t in enumerate(c.TYPES):
                section=p.locator('article').nth(i);assert c.PROFILES[t['title']][2] in section.inner_text();section.screenshot(path=str(OUT/'图文合页'/(t['title']+'.png')))
            p.emulate_media(media='screen');p.set_viewport_size({'width':360,'height':760});assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');b.close()
    with ZipFile(OUT.with_suffix('.zip'),'w') as z:
        for path in sorted(OUT.rglob('*')):
            if path.is_file() and path.suffix!='.pdf':z.write(path,path.relative_to(OUT))
    print('Verified 22 distinct renders, profiles, mobile layout and print bounds')

if __name__=='__main__':main()
