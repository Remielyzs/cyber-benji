"""赛博本纪。公共成品只由内置类型和文案编号生成。"""
import argparse
from court import portrait, mark, TYPES, RARITY
from html import escape
import json
from pathlib import Path
import random
from privacy import redact
from annals import FLIP_CSS, after_flip, book_html

ROOT = Path(__file__).resolve().parents[1]
# 姿态、星官纹样、两行状、主题光色
LORE = {
'蛙太宗': ('a','冕','诸卿尽管畅所欲言。','朕把原文也打开了。','91deeb'),
'蛙敬宗': ('d','镜','六部可以同时开工。','写折子的，不许自批。','8bafff'),
'蛙太祖': ('b','玺','登基头一件事，','给满朝文武写章程。','ff9064'),
'蛙文宗': ('c','竹','奏折只留一句。','这一句还能再短些。','7ad7aa'),
'蛙宣宗': ('d','衡','先别报喜。','把前后两本账都拿来。','a9bfff'),
'蛙武宗': ('a','戈','舆图刚刚铺开，','御驾已过了三关。','ff7766'),
'蛙思宗': ('e','笔','朱批写到第七稿，','还是头一稿最妙。','cf99ef'),
'蛙仁宗': ('c','莲','此议甚好。','方才那位也别走。','ffb7be'),
'蛙世宗': ('b','枢','今日免朝。','有事按朕定的规矩办。','70d3be'),
'蛙神宗': ('a','火','新法明日推行。','今晚先改改新法。','eb9959'),
'蛙徽宗': ('e','花','江山先放一放。','这抹青，还差半分。','ffa5ce'),
'蛙幽宗': ('c','月','圣旨只有三个字。','满朝写了八种注。','9297df'),
'蛙厉宗': ('a','山','众卿呈上了反例。','朕又圈了一遍原句。','ff777e'),
'蛙炀宗': ('b','舟','运河才挖了个头，','朕又相中了一片海。','f7b963'),
'蛙荒宗': ('c','云','爱卿办事朕放心。','折子就搁在去年那摞。','ada3ec'),
'蛙献宗': ('d','棋','朕刚要拿主意，','圣旨已经拟好了。','94c2e8'),
'蛙睿宗': ('','灯','且慢，朕还有一问。','换个例子，还成立吗？','f9d773'),
'蛙肃宗': ('','鉴','两位都说得好。','现在，互挑三处错。','af9bfb'),
'蛙景宗': ('','苗','先种一畦。','出齐了芽，再谈天下。','bbee75'),
'蛙安宗': ('','盾','出征的路看过了。','退兵走哪条？','79d8aa'),
'蛙和宗': ('','结','两派争了一宿。','朕从两份奏折里读出第三策。','e79784'),
'蛙孝宗': ('','书','朕写一行，你接一行。','慢着，这笔再来。','eab760')}
if [t['title'] for t in TYPES] != list(LORE) or len(RARITY)!=22:
    raise ValueError('类型表与卡面不一致')
ALT = {'蛙太宗': ('分头去办。','最后那一笔，朕来批。'), '蛙世宗': ('朕只说了一声继续。','六部各自领了差事。')}
BY_KEY = {t['key']: t for t in TYPES}

def resolve(v):
    key = v.get('key')
    key = {'mingtaizong':'zhaotaizong','taizu':'xiangtaizu'}.get(key,key)
    if key not in BY_KEY:
        raise ValueError('缺少有效帝号 key，暂不出卡')
    return BY_KEY[key]


def sky():
    rng = random.Random(31)
    stars = ''.join(f'<circle cx="{rng.randrange(45,1035)}" cy="{rng.randrange(45,1575)}" r="{rng.choice([1,1.5,2,3])}" opacity="{rng.random()*.68+.17:.2f}"/>' for _ in range(230))
    corners = ''.join(f'<g transform="translate({x} {y}) scale({a} {b})"><path d="M36 243V36H243 M52 207Q52 52 207 52 M75 156L75 75H156 M36 155L57 134L36 113 M155 36L134 57L113 36"/><path fill="#f7d391" d="M75 54L80 70 96 75 80 80 75 96 70 80 54 75 70 70Z"/></g>' for x,y,a,b in [(0,0,1,1),(1080,0,-1,1),(0,1620,1,-1),(1080,1620,-1,-1)])
    return f'<svg class="sky" viewBox="0 0 1080 1620" aria-hidden="true"><g fill="#fff6dc">{stars}</g><g stroke="#dbb677" stroke-width="2" fill="none"><rect x="36" y="36" width="1008" height="1548"/><path opacity=".55" d="M52 205V1415 M1028 205V1415 M205 52H875 M205 1568H875"/>{corners}</g></svg>'


def dial(n=None):
    ticks = ''.join(f'<path transform="rotate({i*5})" d="M0 -386v{26 if i%6==0 else 10}"/>' for i in range(72))
    rays = ''.join(f'<path transform="rotate({i*22.5})" d="M0 -360Q38 -221 0 -106Q-38 -221 0 -360Z"/>' for i in range(16)) if n is None else ''
    orbit = ''.join(f'<ellipse rx="391" ry="{155 if n is None else 293}" transform="rotate({a})"/>' for a in [-32,32])
    return f'<svg class="dial" viewBox="-430 -430 860 860" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2"><g opacity=".5">{orbit}{rays}</g><circle r="395"/><circle r="361" opacity=".55"/>{ticks}<g transform="rotate({(n or 0)*360/len(TYPES)})"><path fill="currentColor" d="M0 -426L9 -405 32 -395 9 -386 0 -362 -9 -386 -32 -395 -9 -405Z"/></g></g></svg>'

CSS = '''*{box-sizing:border-box}body{margin:0;background:#090817;color:#fff0cf;font-family:STKaiti,KaiTi,SimSun,serif}::selection{background:#edd090;color:#180e25}main,button{display:block;width:min(100vw,66.666667dvh);margin:auto;aspect-ratio:2/3;container-type:inline-size}button{background:none;border:0;padding:0;color:inherit;font:inherit;cursor:pointer;perspective:1700px}button:focus-visible{outline:3px solid #aeebff;outline-offset:-5px}.leaf,.face{display:block;width:100%;height:100%;position:relative}.leaf{transform-style:preserve-3d;transition:transform .83s cubic-bezier(.2,.74,.2,1)}.face{isolation:isolate;overflow:hidden;text-align:center;background:radial-gradient(ellipse at 50% 41%,var(--glow,#624388) 0%,#2c2049 32%,#12132d 54%,#090817 87%)}.face>*{position:absolute;left:0;width:100%}.sky{inset:0}.face .dial{width:82%;top:18%;left:9%;color:#e7c285}.brand{top:7%;letter-spacing:.38em;padding-left:.38em;font-size:4.3cqw;color:#f7d99a}.face .frog{top:25%;left:18%;width:64%;filter:drop-shadow(0 2cqw 2cqw #0e091b8f)}.face .crown{overflow:visible;filter:drop-shadow(0 .6cqw .5cqw #24122860)}.face .badge{width:11%;left:44.5%;top:63%;background:#211831;border:.2cqw solid #e7c285;transform:rotate(45deg);aspect-ratio:1;display:grid;place-items:center}.badge b{transform:rotate(-45deg);font-size:5.4cqw;color:#ffdc96}.name{top:72%;font-weight:bold;letter-spacing:.13em;padding-left:.13em;font-size:10cqw;line-height:1.1}.verse{top:82%;font-size:4.35cqw;line-height:1.5}.rank{top:92.3%;font: bold 3.5cqw Georgia,serif;letter-spacing:.18em;color:#f2c77c}.back .dial{top:22.66%}.back .mark{top:39%;left:39%;width:22%;height:22%;display:grid;place-items:center;border:.25cqw solid #dec08c;background:#15122f;box-shadow:inset 0 0 0 .8cqw #15122f,inset 0 0 0 1cqw #ac8858;font-size:8cqw;line-height:1.35;color:#f5d492}.hint{bottom:10%;font-size:4.2cqw;letter-spacing:.25em;padding-left:.25em}.leaf .face{position:absolute;inset:0;backface-visibility:hidden}.leaf .front,button[aria-pressed=true] .leaf{transform:rotateY(180deg)}button:hover .hint{color:#fff}article{max-width:46rem;padding:clamp(22px,6vw,64px);margin:auto;line-height:1.85;font:clamp(17px,2.3vw,21px)/1.85 'Microsoft YaHei',sans-serif;overflow-wrap:anywhere;color:#e6e1ec}h1,h2,small{color:#edcc92;font-family:KaiTi,serif}h1{font-size:2.7em;margin:.35em 0}h2{margin:1.6em 0 .35em;font-size:1.35em}p{margin:.55em 0}q{color:#b4e0eb}article a{color:#b4e0eb} @media(prefers-reduced-motion:reduce){.leaf{transition:none}}'''


PROFILE_ROWS=[line.strip('|').split('|') for line in (ROOT/'references/profiles.md').read_text(encoding='utf8').splitlines() if line.startswith('|蛙')]
PROFILES={name:(alias,honor,body,share,tags) for name,alias,honor,body,share,tags in PROFILE_ROWS}
if list(PROFILES)!=list(LORE) or len(PROFILE_ROWS)!=len(LORE):
    raise ValueError('每型须有一份公开说明')
# English profiles: |Emperor|Name|Alias|First line|Second line|Honorific|Profile|Share line|Tags|
EN_ROWS=[[cell.strip() for cell in line.strip().strip('|').split('|')] for line in (ROOT/'references/profiles.en.md').read_text(encoding='utf8').splitlines() if line.startswith('|蛙')]
if len(EN_ROWS)!=len(LORE) or [row[0] for row in EN_ROWS]!=list(LORE) or any(len(row)!=9 for row in EN_ROWS):
    raise ValueError('每型须有一份英文公开说明，且顺序与类型表一致')
EN_NAME={row[0]:row[1] for row in EN_ROWS}
EN_VERSE={row[0]:(row[3],row[4]) for row in EN_ROWS}
EN_DISPLAY={name:'Emperor '+EN_NAME[name] for name in EN_NAME}
PROFILES_EN={row[0]:(row[2],row[5],row[6],row[7],row[8]) for row in EN_ROWS}
if len(EN_NAME)!=22 or len(PROFILES_EN)!=22:
    raise ValueError('英文公开说明须为二十二型')
CSS+='''.front .alias{top:12%;font: bold 4.3cqw/1.35 KaiTi,serif;color:#ffe4af;letter-spacing:.08em}.profile{max-width:38rem;margin:auto;padding:14px 6vw 10px;font:17px/1.8 "Microsoft YaHei",sans-serif;color:#e6e1ec;text-align:left;box-sizing:content-box}.profile h2{margin:0;text-align:center;font-size:1.15em}.profile small{display:block;text-align:center;font-size:16px}.profile .caption{padding:10px 0;border-block:1px solid #544563;color:#fff0cf;user-select:all}.profile .tags{color:#abd4e7;font-size:15px}button[aria-pressed=false]~.profile{display:none}'''

def public_profile(name):
    alias,honor,body,share,tags=map(escape,PROFILES[name])
    return f'<section class="profile"><h2>{name} · {alias}</h2><small>{honor}</small><p>{body}</p><p class="caption">{share}</p><div class="tags">'+ '　'.join('#'+tag for tag in tags.split())+'</div></section>'

def front_fragment(v):
    t = resolve(v)
    name = t['title']
    pose, emblem, first, second, glow = LORE[name]
    if v.get('variant') == 'delegate':
        first, second = ALT.get(name, (first, second))
    idx = list(LORE).index(name)
    style = 'width:74%;left:13%;top:16.6%'
    tint = ''.join(f'{int(glow[i:i+2],16)//3:02x}' for i in (0,2,4))
    img = portrait(emblem)
    return f'''<span class="face front" style="--glow:#{tint}">{sky()}<span class="brand">赛博本纪</span>{dial(idx)}<span class="alias">✧　{escape(PROFILES[name][0])}　✧</span><img class="frog" style="{style}" alt="{name} · {emblem}纹御像" src="{img}"><span class="badge">{mark(emblem)}</span><span class="name">{name}</span><span class="verse">{first}<br>{second}</span><span class="rank">✦　{RARITY[t['key']]}　✦</span></span>'''


def back_fragment(active=False):
    return f'''<span class="face back">{sky()}{dial()}<span class="mark">赛博<br>本纪</span><span class="hint">{'轻触翻卡' if active else '蛙朝二十二卷'}</span></span>'''


def doc(body):
    credit = (ROOT/'LICENSE').read_text(encoding='utf8').replace('--','—')
    return f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>赛博本纪 · 本纪卡</title><style>{CSS}</style><body>{body}</body></html><!-- {credit} -->'


def front_html(v): return doc('<main>'+front_fragment(v)+'</main>')
def back_html(): return doc('<main>'+back_fragment()+'</main>')


def flip_html(v):
    return doc('<style>'+FLIP_CSS+'</style><button id="card" aria-label="翻开本纪卡" aria-pressed="false"><span class="leaf">'+back_fragment(True)+front_fragment(v)+'</span></button>'+public_profile(resolve(v)['title'])+after_flip(resolve(v)['title'])+'''<script>
const card=document.querySelector('button'),tale=document.querySelector('#tale');tale.ontoggle=()=>{if(tale.open)tale.scrollIntoView({block:'start'})};tale.querySelector('a').onclick=()=>{tale.open=false};card.onclick=()=>{const open=card.getAttribute('aria-pressed')==='false';tale.open=false;card.setAttribute('aria-pressed',open);card.setAttribute('aria-label',open?card.querySelector('.name').textContent+'，'+card.querySelector('.alias').textContent+'，'+card.querySelector('.verse').innerText+'，'+card.querySelector('.rank').textContent+'，轻触收起':'翻开本纪卡')};</script>''')


def detail_html(v, extra=None):
    def clean(s): return escape(redact(s, extra))
    name = resolve(v)['title']
    parts = [f'<article><small>赛博本纪　/　个人卷</small><h1>{name}</h1>']
    for field in ['honor','desc']:
        if v.get(field): parts.append(f'<p>{clean(v[field])}</p>')
    for key,label in [('ming','断事'),('cong','纳谏'),('zhi','驭臣'),('qin','勤逸')]:
        item = (v.get('axis_notes') or {}).get(key) or {}
        parts.append(f'<h2>{label}</h2>')
        if item.get('quote'): parts.append(f'<q>{clean(item["quote"][:30])}</q>')
        parts.append('<p>'+clean(item.get('note') or '这段记录里还看不清。')+'</p>')
    for key,label in [('architecture','朝堂分工'),('history','史中一笔'),('boundary','尚待分晓')]:
        if v.get(key): parts.append(f'<h2>{label}</h2><p>{clean(v[key])}</p>')
    return doc(''.join(parts)+'</article>')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('verdict',nargs='?')
    ap.add_argument('--mode',choices=['front','detail','back','flip','share','private','book','reigns'],default='front')
    ap.add_argument('--lang',choices=['zh','en'],default='zh')
    ap.add_argument('--redact-extra',default='')
    ap.add_argument('--out',default='card.html')
    a = ap.parse_args()
    if a.mode in ('book','reigns'): html = book_html(LORE,reigns=a.mode=='reigns',lang=a.lang)
    elif a.mode=='back': html = back_html()
    else:
        if not a.verdict: ap.error('请提供 verdict.json')
        v=json.loads(Path(a.verdict).read_text(encoding='utf-8-sig'))
        if a.mode in ('private','detail'): html=detail_html(v,a.redact_extra.split(','))
        elif a.mode=='flip': html=flip_html(v)
        else: html=front_html(v)
    Path(a.out).write_text(html,encoding='utf-8')

if __name__=='__main__': main()
