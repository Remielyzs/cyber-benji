"""Offline fiction reader. Its only inputs are the public story collection and portraits."""
from html import escape
from functools import lru_cache
from pathlib import Path
from court import ROOT, TYPES, portrait

# A second reading path pairs similar decisions with different consequences.
PAIRS = ('太宗仁宗','敬宗肃宗','太祖孝宗','文宗幽宗','宣宗景宗','武宗安宗','思宗神宗',
         '世宗荒宗','徽宗睿宗','厉宗献宗','炀宗和宗')
COUNTER = {}
for pair in PAIRS:
    a,b='蛙'+pair[:2],'蛙'+pair[2:]
    COUNTER[a],COUNTER[b]=b,a

# Markdown/HTML that must never leak into the plain-text English chapters.
MARKUP_LINES = ('- ', '* ', '+ ', '> ', '#', '```')


def _en_tales(reigns, chapters):
    """Map pinyin chapter headings back to the Chinese emperor keys."""
    from build_benji_card import EN_NAME
    pinyin = {value: name for name, value in EN_NAME.items()}
    if len(pinyin) != 22:
        raise ValueError('英文帝号表须为二十二型')
    tales = {}
    for chapter in chapters:
        header, text = chapter.strip().split('\n', 1)
        hero, caption = header.split(' · ')
        if hero not in pinyin:
            raise ValueError('未知拼音帝号: ' + header)
        name = pinyin[hero]
        body = text.strip()
        if name in tales or not body or not caption.strip():
            raise ValueError(header)
        if '**' in body or '<' in body or any(line.lstrip().startswith(prefix) for line in [caption, *body.splitlines()] for prefix in MARKUP_LINES):
            raise ValueError('英文正文含标记: ' + header)
        tales[name] = (caption.strip(), body)
    if len(chapters) != 22 or len(tales) != 22:
        raise ValueError('英文故事须为二十二章')
    if list(tales) != list(collection(reigns, 'zh')[2]):
        raise ValueError('英文故事次序与中文不一致')
    return tales


@lru_cache(maxsize=4)
def collection(reigns=False, lang='zh'):
    if lang not in ('zh','en'): raise ValueError('未知语言: ' + str(lang))
    filename=(('succession' if reigns else 'qingping') + ('.en.md' if lang=='en' else '.md'))
    source=(ROOT/'references'/filename).read_text(encoding='utf-8')
    intro,*chapters=source.strip().split('\n## ')
    title,opening=intro.removeprefix('# ').split('\n',1)
    if len(chapters)!=22: raise ValueError(filename+' 须有二十二章')
    tales={}
    if lang=='en':
        tales=_en_tales(reigns, chapters)
    else:
        for chapter in chapters:
            header,text=chapter.strip().split('\n',1)
            hero,caption=header.split(' · ')
            if hero in tales or not text.strip(): raise ValueError(header)
            tales[hero]=(caption,text.strip())
    if set(tales)!=set(COUNTER) or set(tales)!={t['title'] for t in TYPES}:
        raise ValueError('故事与帝号未能一一对应')
    return title,opening.strip(),tales


def paragraphs(text):
    return ''.join(f'<p>{escape(block)}</p>' for block in text.split('\n\n'))


def succession_label(name, lang='zh'):
    if lang=='en':
        from build_benji_card import EN_NAME
        names=list(collection(True, 'en')[2]); i=names.index(name)
        before=f'Received from Emperor {EN_NAME[names[i-1]]}' if i else 'First elected by the ferries'
        after=f'Passed to Emperor {EN_NAME[names[i+1]]}' if i+1<len(names) else 'Next election pending'
        return f'No. {i+1:02d} of 22 · {before} · {after}'
    names=list(collection(True)[2]); i=names.index(name)
    before=f'受印于{names[i-1]}' if i else '诸渡初选'
    after=f'让印于{names[i+1]}' if i+1<len(names) else '下届待选'
    return f'第 {i+1} 任　·　{before}　·　{after}'


def after_flip(name):
    caption,body=collection(True)[2][name]
    return f'''<details class="tale" id="tale"><summary>读{escape(name)}小传</summary>
    <article><small>蛙朝传印录 · 虚构小传</small><h1>{escape(caption)}</h1>
    <p class="lead">{succession_label(name)}</p>
    {paragraphs(body)}<a href="#card">↑ 回到本纪卡</a></article></details>'''

FLIP_CSS='''button#card{width:min(100vw,calc((100dvh - 48px)*2/3))}.tale summary{text-align:center;cursor:pointer;color:#e6ca97;font:16px/48px KaiTi,serif}.tale summary:focus-visible{outline:2px solid #a9e2ef;outline-offset:-3px}button[aria-pressed=false]~.tale{display:none}.tale article{font-family:STKaiti,KaiTi,serif;line-height:1.9;padding-top:1em}.tale h1{font-size:clamp(29px,6vw,44px)}.tale .lead{color:#bfbed7;padding-bottom:1em;border-bottom:1px solid #4d4560}.tale p{margin:1em 0}'''

BOOK_CSS='''*{box-sizing:border-box}html{background:#0d1024;color:#ede8db;color-scheme:dark}body{margin:0;font:clamp(18px,2.2vw,21px)/1.88 STKaiti,KaiTi,serif}a{color:#f6d595;text-decoration:none;text-underline-offset:5px}a:hover{text-decoration:underline}a:focus-visible{outline:2px solid #98d8ed;outline-offset:3px}nav,footer{display:flex;align-items:center;gap:1em;justify-content:space-between;flex-wrap:wrap;font:16px/1.55 system-ui,sans-serif}main{width:min(100%,45rem);margin:auto;padding:0 clamp(21px,5vw,56px) 3rem}nav{padding:20px 0;border-bottom:1px solid #40394d;color:#bbb5c7}article{display:none;outline:0}article:target,#preface{display:block}main:has(article:target) #preface{display:none}header{text-align:center;padding-top:1.4em}h1,h2{font-weight:normal;color:#ffe1a8;line-height:1.35;text-wrap:balance;margin:.4em 0 .72em;font-size:clamp(30px,6.1vw,48px)}h2{font-size:1.32em;margin-top:2em}small{color:#b0cbdc;letter-spacing:.14em;font-size:.84em}img{display:block;width:clamp(145px,30vh,245px);margin:0 auto .6em;aspect-ratio:1;filter:drop-shadow(0 9px 14px #030414)}p{margin:1.1em 0}footer{border-top:1px solid #554764;margin-top:2em;padding:1.4em 0}footer a{padding:6px 0}ol{list-style:none;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:0 2em}li a{display:block;padding:.68rem 0;border-bottom:1px solid #35334a;font-size:.9em}li span{color:#a6c3ce;padding-right:.7em}#contents{scroll-margin-top:1rem}.next{display:block;text-align:center;border-block:1px solid #554764;padding:.6em;margin-top:2em}.seal{display:block;margin:1em auto;width:86px;height:86px;border:3px double #d3ad76;color:#f4d6a4;font:30px/1.16 KaiTi,serif;padding:6px}::selection{color:#151629;background:#ffd88f}@media(max-width:665px){ol{grid-template-columns:1fr}footer{gap:10px}footer a:last-child{margin-left:auto}}'''


def book_html(lore, reigns=False, lang='zh'):
    if lang not in ('zh','en'): raise ValueError('未知语言: ' + str(lang))
    en = lang=='en'
    title,opening,tales=collection(reigns, lang)
    if en:
        from build_benji_card import EN_NAME
        shown={name:'Emperor '+EN_NAME[name] for name in tales}
        seal='Lotus<br>Assembly' if reigns else 'Qingping<br>Night Ferry'
        genre='Frog Dynasty · A Chronicle of Succession' if reigns else 'Frog Dynasty · Twenty-Two Night Tales'
        heading='The Twenty-Two Reigns in Succession' if reigns else 'One Night, Twenty-Two Dawns'
        brand='Cyber Benji'
        catalogue='Twenty-Two Chapters'
        doc_title='Cyber Benji'
    else:
        shown={name:name for name in tales}
        seal='莲会<br>传印' if reigns else '青萍<br>夜渡'
        genre='蛙朝传印 · 虚构纪年' if reigns else '蛙朝夜话 · 虚构短篇集'
        heading='二十二任传印次序' if reigns else '同一夜，二十二种天明'
        brand='赛博本纪'
        catalogue='二十二篇目录'
        doc_title='赛博本纪'
    names=list(tales)
    keys={t['title']:t['key'] for t in TYPES}
    contents=[];sections=[]
    for i,name in enumerate(names):
        caption,text=tales[name];key=keys[name];other=COUNTER[name]
        display=shown[name]
        if reigns:
            number=(f'{i+1:02d} · ' if en else f'{i+1:02d}　')
        else:
            number=''
        contents.append(f'<li><a href="#{key}"><span>{number}{display}</span>{escape(caption)}</a></li>')
        if i:
            before=f'<a href="#{keys[names[i-1]]}">← 前任 {names[i-1]}</a>' if (reigns and not en) else (f'<a href="#{keys[names[i-1]]}">← {shown[names[i-1]]}</a>' if reigns else (f'<a href="#{keys[names[i-1]]}">← Previous chapter</a>' if en else f'<a href="#{keys[names[i-1]]}">← 上一篇</a>'))
        else:
            before='<a href="#preface">← Preface</a>' if en else '<a href="#preface">← 序</a>'
        if i+1<len(names):
            after=f'<a href="#{keys[names[i+1]]}">继任 {names[i+1]} →</a>' if (reigns and not en) else (f'<a href="#{keys[names[i+1]]}">{shown[names[i+1]]} →</a>' if reigns else (f'<a href="#{keys[names[i+1]]}">Next chapter →</a>' if en else f'<a href="#{keys[names[i+1]]}">下一篇 →</a>'))
        else:
            after='<a href="#preface">Back to the opening ↺</a>' if en else '<a href="#preface">再读开篇 ↺</a>'
        if reigns:
            related='<a href="#contents">Succession order</a>' if en else '<a href="#contents">传印次序</a>'
            label=f'No. {i+1:02d} · {display}' if en else f'第 {i+1} 任　·　{name}'
        else:
            related=f'<a href="#{keys[other]}">What about {shown[other]}?</a>' if en else f'<a href="#{keys[other]}">换作{other}呢？</a>'
            label=f'{display} · {i+1} / {len(names)}' if en else f'{name}　·　{i+1} / {len(names)}'
        sections.append(f'''<article id="{key}" tabindex="-1"><header><img alt="{display}" src="{portrait(lore[name][1])}"><small>{label}</small><h1>{escape(caption)}</h1></header>
{paragraphs(text)}<footer>{before}{related}{after}</footer></article>''')
    next_line=f'Begin with {shown[names[0]]} →' if en else f'从{names[0]}读起 →'
    lang_attr='en' if en else 'zh-CN'
    return f'''<!doctype html><html lang="{lang_attr}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)} · {doc_title}</title><style>{BOOK_CSS}</style>
<body><main><nav><a href="#preface">{brand}</a><a href="#contents">{catalogue}</a></nav>
<section id="preface"><header><span class="seal">{seal}</span><small>{genre}</small><h1>{escape(title)}</h1></header>{paragraphs(opening)}
<a class="next" href="#{keys[names[0]]}">{next_line}</a><h2 id="contents">{heading}</h2><ol>{''.join(contents)}</ol></section>
{''.join(sections)}</main><script>function turn(){{if(location.hash!=='#contents')window.scrollTo(0,0);else document.getElementById('contents').scrollIntoView()}}window.addEventListener('hashchange',turn);turn()</script></body></html>'''
