"""Build the static, offline web edition from the public catalog only.

Card and gallery images are no longer pre-rendered into PNG files: the build
ships the original WebP character art, a local canvas renderer and public copy.
Browsers render downloadable 1080x1620 cards on demand, including via file://.
"""
import argparse
from os.path import relpath
from bonus import install_bonus
from base64 import b64encode
import json
import shutil
from html import escape
from pathlib import Path
import unicodedata
from build_benji_card import (ROOT, TYPES, PROFILES, LORE, portrait, PROFILES_EN,
                              EN_NAME, EN_DISPLAY, EN_VERSE)
from annals import collection, succession_label
from sigils import sigil
from sync_prompts import extract_prompt


def prompt_text(relpath):
    """Pull the opening prompt out of the ```text block of a prompt document."""
    return extract_prompt(ROOT / relpath).strip()


def en_slug(index, name):
    """English card slug, used for downloadable filenames and gallery anchors."""
    return f'{index:02d}-' + unicodedata.normalize('NFD', EN_NAME[name]).encode('ascii', 'ignore').decode()


def js_json(value):
    return json.dumps(value, ensure_ascii=False).replace('</', '<\\/')


def card_meta(name, en=False):
    emblem = LORE[name][1]
    idx = list(LORE).index(name)
    rar = next(t['rar'] for t in TYPES if t['title'] == name)
    verse = list(EN_VERSE[name]) if en else [LORE[name][2], LORE[name][3]]
    return dict(idx=idx, emblem=emblem, rar=rar, glow=LORE[name][4], verse=verse, sigil=sigil(emblem))


def art_data_uri(emblem):
    data = (ROOT / 'assets' / 'court' / (emblem + '.webp')).read_bytes()
    return 'data:image/webp;base64,' + b64encode(data).decode('ascii')


def write_art(folder):
    art_dir = folder / 'art'
    art_dir.mkdir(parents=True, exist_ok=True)
    items = [(t['key'], LORE[t['title']][1]) for t in TYPES]
    items.append(('chairfrog', '令'))
    for key, emblem in items:
        uri = art_data_uri(emblem)
        body = 'window.BENJI_ART=window.BENJI_ART||{};window.BENJI_ART[' + json.dumps(key) + ']=' + json.dumps(uri) + ';'
        (art_dir / (key + '.js')).write_text(body, encoding='ascii')


def write_card_lib(folder):
    shutil.copyfile(ROOT / 'scripts' / 'benji-cards.js', folder / 'benji-cards.js')


def en_catalog(folder=None):
    """English portal data: PROFILES_EN + English annals + public card metadata."""
    tales = collection(True, lang='en')[2]
    data = {}
    for i, t in enumerate(TYPES, 1):
        name = t['title']
        alias, honor, profile, share, tags = PROFILES_EN[name]
        caption, story = tales[name]
        data[t['key']] = dict(key=t['key'], zh=name, name=EN_NAME[name], display=EN_DISPLAY[name],
                              alias=alias, honor=honor, profile=profile, share=share, tags=tags,
                              rank=t['rar'], slug=en_slug(i, name), meta=card_meta(name, en=True),
                              tale=dict(caption=caption, story=story, order=succession_label(name, 'en')))
    if len(data) != len(TYPES) or len({v['slug'] for v in data.values()}) != len(TYPES):
        raise ValueError('英文卡面与帝号未能一一对应')
    return data


def terms_text():
    paths = [ROOT/'NOTICE', ROOT/'LICENSE', *sorted((ROOT/'LICENSES').glob('*.txt'))]
    return '\n\n'.join(p.read_text(encoding='utf8') for p in paths)


def add_exports(page, folder, en=False):
    script = (ROOT/'scripts/portal.export.html').read_text(encoding='utf8')
    script = script.replace('@@TERMS@@', json.dumps(terms_text(),ensure_ascii=False).replace('<',r'\u003c'))
    label = 'Credits and licenses' if en else '署名与许可'
    link = '../license.html' if en else 'license.html'
    footer = f'<footer>© 2026 Cyber Benji contributors · <a href="{link}">{label}</a></footer>'
    if not en:
        third = '\n\n'.join(p.read_text(encoding='utf8') for p in sorted((ROOT/'web/stage').glob('*-LICENSE.txt')))
        doc = '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>赛博本纪 · Credits and licenses</title><style>body{max-width:850px;margin:auto;padding:5%;background:#0b0b20;color:#f6efdf}pre{font:16px/1.7 system-ui;white-space:pre-wrap;overflow-wrap:anywhere}a{color:#edca8e}</style><a href="index.html">返回领卡</a> · <a href="en/index.html">Back to cards</a><h1>署名与许可 · Credits and licenses</h1><pre>' + escape(terms_text()+'\n\n'+third) + '</pre></html>'
        (folder/'license.html').write_text(doc,encoding='utf8')
    return page.replace('</body>',script+footer+'</body>')


def build_en(folder):
    """Write the English card portal to folder/en/index.html."""
    out = folder / 'en'
    out.mkdir(parents=True, exist_ok=True)
    data = en_catalog(folder)
    prompt = prompt_text('prompts/web-chat.en.md')
    template = (ROOT / 'scripts/portal.en.html').read_text(encoding='utf8')
    catalog = js_json(data)
    content = template.replace('@@DATA@@', catalog).replace('@@PROMPT@@', js_json(prompt))
    content = content.replace('@@ART@@', portrait(LORE['蛙敬宗'][1]))
    content = content.replace('@@CARDLIB@@', '<script src="../benji-cards.js"></script><script>window.BENJI_ART_BASE=\'../art/\';</script>')
    content = add_exports(install_bonus(content, folder, en=True), folder, en=True)
    (out / 'index.html').write_text(content, encoding='utf8')


def build_gallery(folder):
    """Write the English gallery; images are rendered locally in the browser."""
    out = folder / 'en'
    out.mkdir(parents=True, exist_ok=True)
    data = en_catalog(folder)
    nav = []
    articles = []
    gallery = {}
    rows = (ROOT / 'references/profiles.en.md').read_text(encoding='utf8').splitlines()
    raw_rows = {}
    for line in rows:
        if line.startswith('|蛙'):
            row = [cell.strip() for cell in line.strip().strip('|').split('|')]
            raw_rows[row[0]] = row
    for i, t in enumerate(TYPES, 1):
        name_zh = t['title']
        c = data[t['key']]
        row = raw_rows[name_zh]
        en_name = row[1]
        line1, line2 = row[3], row[4]
        slug = c['slug']
        tag_text = ' '.join('#' + part for part in row[8].split())
        small = f'{i:02} / 22　·　Emperor {en_name}　·　{t["rar"]}'
        nav.append(f'<a href="#{slug}">{escape(c["alias"])}</a>')
        articles.append(f'''<article id="{slug}"><a class="card-link" data-key="{c['key']}" download="Cyber-Benji-{slug}.png" href="#"><img alt="Emperor {escape(en_name)}. {escape(line1)} {escape(line2)}" data-key="{c['key']}" width="1080" height="1620"></a><section><small>{escape(small)}</small><h2>{escape(c['alias'])}</h2><strong>{escape(c['honor'])}</strong><p>{escape(c['profile'])}</p><blockquote>“{escape(c['share'])}”</blockquote><footer>{escape(tag_text)}</footer><aside><a class="profile-link" data-key="{c['key']}" download="Cyber-Benji-Profile-{slug}.png" href="#">Full profile image</a><a href="#top">Back to index ↑</a></aside></section></article>''')
        gallery[c['key']] = dict(
            name=c['display'], alias=c['alias'], rarity=c['rank'], glow=c['meta']['glow'],
            verse=c['meta']['verse'], idx=c['meta']['idx'], emblem=c['meta']['emblem'],
            sigil=c['meta']['sigil'], slug=slug, small=small, honor=c['honor'],
            profile=c['profile'], quote=c['share'], tags=tag_text)
    template = (ROOT / 'scripts/gallery.en.html').read_text(encoding='utf8')
    style = (ROOT / 'scripts/gallery.en.css').read_text(encoding='utf8')
    page = (template.replace('@@STYLE@@', style)
                    .replace('@@NAV@@', ''.join(nav))
                    .replace('@@ARTICLES@@', ''.join(articles))
                    .replace('@@GALLERY@@', js_json(gallery)))
    (out / 'gallery.html').write_text(page, encoding='utf8')


def embed_standalone(content, folder, standalone):
    art = {t['key']: art_data_uri(LORE[t['title']][1]) for t in TYPES}
    art['chairfrog'] = art_data_uri('令')
    lib = (ROOT / 'scripts' / 'benji-cards.js').read_text(encoding='utf8').replace('</script', '<\\/script')
    old = '<script src="benji-cards.js"></script><script>window.BENJI_ART_BASE=\'art/\';</script>'
    inline = ('<script>window.BENJI_ART=' + js_json(art) + ';</script>'
              '<script>' + lib + '</script>')
    if old not in content:
        raise ValueError('找不到内联卡面脚本占位')
    page = content.replace(old, inline, 1)
    root = Path(relpath(folder.resolve(), standalone.resolve().parent)).as_posix()
    for target in ('stage/index.html','en/index.html','license.html'):
        page = page.replace(f'href="{target}"',f'href="{root}/{target}"')
    return page


def build(folder, render=False, standalone=None):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    write_art(folder)
    write_card_lib(folder)
    data = {}
    for t in TYPES:
        name = t['title']
        data[name] = dict(key=t['key'], profile=PROFILES[name], tale=collection(True)[2][name],
                          reign=succession_label(name), meta=card_meta(name))
    prompt = prompt_text('prompts/web-chat.md')
    template = (ROOT / 'scripts/portal.html').read_text(encoding='utf8')
    catalog = js_json(data)
    content = template.replace('@@DATA@@', catalog).replace('@@PROMPT@@', js_json(prompt))
    content = content.replace('@@ART@@', portrait(LORE['蛙敬宗'][1]))
    content = content.replace('@@CARDLIB@@', '<script src="benji-cards.js"></script><script>window.BENJI_ART_BASE=\'art/\';</script>')
    content = add_exports(install_bonus(content, folder), folder)
    (folder / 'index.html').write_text(content, encoding='utf8')
    build_en(folder)
    build_gallery(folder)
    if standalone:
        standalone = Path(standalone)
        page = embed_standalone(content, folder, standalone)
        standalone.write_text(page, encoding='utf8')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--render', action='store_true', help='deprecated; cards render locally on demand')
    ap.add_argument('--out', type=Path, default=ROOT/'web')
    ap.add_argument('--standalone', type=Path)
    args = ap.parse_args()
    build(args.out, args.render, args.standalone)
