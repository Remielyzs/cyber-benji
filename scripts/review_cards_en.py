"""Build the public English set. Run with uv run --with playwright python -X utf8 cyber-benji/scripts/review_cards_en.py"""
import re
import sys
import unicodedata
from hashlib import sha256
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from playwright.sync_api import sync_playwright
from review_cards import BASE, STYLE

OUT=BASE/'Cyber-Benji-EN'
SOURCE=Path(__file__).resolve().parents[1]/'references/profiles.en.md'
CARD='''body{font-family:Georgia,serif}.brand{font:small-caps 4.4cqw/1 Georgia;letter-spacing:.14em;padding-left:.14em}.front .alias{font:italic 4.35cqw/1.1 Georgia;letter-spacing:0;top:12%}.name{font: bold 7.2cqw/1.2 Georgia;letter-spacing:0;padding:0;top:72.5%}.verse{font:italic 3.88cqw/1.45 Georgia;top:81%;white-space:nowrap}'''
EXTRA='''body{font:18px/1.56 system-ui,sans-serif}h1,h2,blockquote{font-family:Georgia,serif}h2{font-size:clamp(29px,3.3vw,43px);line-height:1.13}strong{font:italic 1.07em Georgia,serif}blockquote{font-size:1.29em;line-height:1.32}footer{font-size:.85em;word-spacing:.5em}nav{gap:10px 23px}nav a{font-size:16px}small{letter-spacing:.045em}header p{max-width:66ch;color:#dcd8e9}section{min-width:0}aside a{display:inline-block}@media print{article{font-size:21px}h2{font-size:42px}img{width:480px;height:720px}}@media(max-width:720px){body{font-size:16px}header{padding-top:24px}h1{line-height:1.2}nav{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}nav a{font-size:14px}}'''


def build(c):
    rows=[line.strip('|').split('|') for line in SOURCE.read_text(encoding='utf8').splitlines() if line.startswith('|蛙')]
    assert [row[0] for row in rows]==list(c.LORE) and len(rows)==22
    for folder in ['Cards','Profiles']:
        (OUT/folder).mkdir(parents=True,exist_ok=True)
    nav=[];entries=[];text=['# Cyber Benji · The Frog Dynasty'];files=[];checksums=set()
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='msedge');p=b.new_page(offline=True,viewport={'width':1080,'height':1620})
        for i,(t,row) in enumerate(zip(c.TYPES,rows),1):
            n,name,alias,line1,line2,honor,body,quote,tags=map(escape,row)
            tag=' '.join('#'+s for s in tags.split());assert len(tags.split())==3
            slug=f'{i:02}-'+unicodedata.normalize('NFD',name).encode('ascii','ignore').decode()
            files.append(slug);png=OUT/'Cards'/(slug+'.png')
            page=c.front_html(t).replace('zh-CN','en').replace('赛博本纪 · 本纪卡','Cyber Benji · The Frog Dynasty').replace('赛博本纪','Cyber Benji').replace('</style>',CARD+'</style>')
            for cls,content in [('alias',alias),('name','Emperor '+name),('verse',line1+'<br>'+line2)]:
                page,num=re.subn('(<span class="'+cls+'">).*?(</span>)',lambda m:m[1]+content+m[2],page);assert num==1
            p.set_content(page);p.evaluate('document.querySelector("img").decode()');assert not re.search('[一-龥]',p.inner_text('body'))
            assert p.evaluate('''()=>{let el=s=>document.querySelector('.'+s),r=s=>el(s).getBoundingClientRect();return r('brand').bottom<r('alias').top&&r('alias').bottom<r('dial').top&&r('name').bottom<r('verse').top&&r('verse').bottom<r('rank').top&&['alias','verse','name'].every(s=>{let range=document.createRange();range.selectNodeContents(el(s));let rect=range.getBoundingClientRect();return rect.left>60&&rect.right<1020})}'''),name
            checksums.add(sha256(p.screenshot(path=str(png))).digest())
            nav.append(f'<a href="#{slug}">{alias}</a>')
            entries.append(f'''<article id="{slug}"><a href="Cards/{slug}.png"><img alt="Emperor {name}. {line1} {line2}" src="Cards/{slug}.png"></a><section><small>{i:02} / 22　·　Emperor {name}　·　{t['rar']}</small><h2>{alias}</h2><strong>{honor}</strong><p>{body}</p><blockquote>“{quote}”</blockquote><footer>{tag}</footer><aside><a href="Profiles/{slug}.png">Full profile image</a><a href="#top">Back to index ↑</a></aside></section></article>''')
            text.append(f'## {i:02} · Emperor {name} · {alias} ({t["rar"]})\n\n*{honor}*\n\n> {line1}  \n> {line2}\n\n{body}\n\n“{quote}”\n\n{tag}')
        assert len(checksums)==22
        index=OUT/'index.html';index.write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cyber Benji · The Frog Dynasty</title><style>{STYLE}{EXTRA}</style><header id="top"><p style="margin:0 0 6px"><a href="../index.html" hreflang="zh-CN" lang="zh-CN">中文版 · 赛博本纪</a></p><h1>Cyber Benji · The Frog Dynasty</h1><p>If your AI sat on the imperial council, what kind of emperor would it say you are? Meet the 22 rulers of the Frog Dynasty.</p><nav>{''.join(nav)}</nav></header>{''.join(entries)}</html>''',encoding='utf8')
        (OUT/'Profiles.md').write_text('\n\n'.join(text),encoding='utf8')
        p.goto(index.as_uri());p.evaluate('Promise.all([...document.images].map(i=>i.decode()))');assert p.evaluate('Array.from(document.images).every(i=>i.naturalWidth===1080&&i.naturalHeight===1620)')
        for w in (320,390,768,1280):
            p.set_viewport_size({'width':w,'height':840});assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
        p.set_viewport_size({'width':1200,'height':840});p.emulate_media(media='print');assert p.evaluate('Array.from(document.querySelectorAll("article")).every(a=>a.scrollHeight<=840&&a.scrollWidth<=1200&&a.querySelector("section").offsetHeight<740)')
        pdf=OUT/'Cyber-Benji.pdf';p.pdf(path=str(pdf),print_background=True,prefer_css_page_size=True);assert len(re.findall(rb'/Type\s*/Page\b',pdf.read_bytes()))==22
        for i,slug in enumerate(files):
            section=p.locator('article').nth(i);assert section.locator('p').text_content()==rows[i][6];section.screenshot(path=str(OUT/'Profiles'/(slug+'.png')))
        b.close()
    with ZipFile(OUT.with_suffix('.zip'),'w') as z:
        for file in sorted(OUT.rglob('*')):
            if file.is_file():z.write(file,file.relative_to(OUT))
    print('22 cards, 22 profiles, 22 PDF pages, 4 screen widths passed')

if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        with ZipFile(BASE/'emperor-type.zip') as pack:pack.extractall(tmp)
        sys.path.insert(0,str(Path(tmp)/'emperor-type/scripts'))
        import build_benji_card as c
        build(c)
