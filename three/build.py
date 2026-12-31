"""Generate the 3D viewer in web/stage and the offline single-file editions.

Pass the folder of raw Blender GLBs only when the compressed models need to be
re-exported. Every generated stage page carries the public roster, data-URI
stills and the complete succession annals:

* ``cyber-benji/web/stage/index.html`` loads models from ``models/*.js``.
* ``cyber-benji/web/en/stage/index.html`` is a tiny redirect stub that lands
  on the bilingual stage with ``?lang=en``.
* ``../赛博本纪·三维登场.html`` embeds all 22 models for offline 3D playback.
* ``../赛博本纪·开卷模板.html`` is the lightweight double-clickable template:
  it carries stills, roster and annals, and falls back to a static portrait
  unless a sibling ``models/`` folder is present.

Every page carries both languages: the Chinese globals (``court``, ``stills``,
``annals``) stay byte-for-byte as before, and a second data block
(``id="benji-i18n"``) adds ``courtEn``, ``annalsEn`` and ``ui``. Keeping the
English block separate means ``three/private.py`` (which swaps out only
``id="benji-data"``) still inherits the interface strings it needs.
"""
import base64
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parent
repo = root.parent
sys.path.insert(0, str(repo / 'scripts'))
import annals as A
import build_benji_card as c

stage = repo / 'web' / 'stage'
assets = stage / 'models'
release = repo.parent
standalone_out = release / '赛博本纪·三维登场.html'
template_out = release / '赛博本纪·开卷模板.html'
UI_FILE = repo / 'references' / 'ui.json'
EN_STUB = '<html lang="en"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=../../stage/index.html?lang=en"><a href="../../stage/index.html?lang=en">Cyber Benji →</a></html>'
DATA_SLOT = '@@BENJI_DATA@@'


def js_json(value):
    """JSON safe to embed inside an inline <script> element."""
    return json.dumps(value, ensure_ascii=False).replace('</', '<\\/').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')


def court_data():
    models = {}
    for t in c.TYPES:
        name = t['title']
        models[t['key']] = [name, c.PROFILES[name][0], t['rar'], c.LORE[name][4], *c.PROFILES[name][1:]]
    assert len(models) == 22 and all(len(row) == 8 for row in models.values())
    return models


def court_en_data():
    """English roster: display name, alias, rarity, tone, honor, profile, share, tags."""
    models = {}
    for t in c.TYPES:
        name = t['title']
        alias, honor, profile, share, tags = c.PROFILES_EN[name]
        models[t['key']] = [c.EN_DISPLAY[name], alias, c.RARITY[t['key']], c.LORE[name][4], honor, profile, share, tags]
    assert len(models) == 22 and all(len(row) == 8 for row in models.values())
    return models


def still_data():
    return {t['key']: c.portrait(c.LORE[t['title']][1]) for t in c.TYPES}


def annals_data():
    _, _, tales = A.collection(True)
    names = list(tales)
    by_title = {t['title']: t['key'] for t in c.TYPES}
    assert set(names) == set(by_title) and len(names) == 22
    return {by_title[name]: {'name': name, 'title': tales[name][0], 'body': tales[name][1], 'order': A.succession_label(name)} for name in names}


def annals_en_data():
    _, _, tales = A.collection(True, 'en')
    zh_names = list(A.collection(True)[2])
    by_title = {t['title']: t['key'] for t in c.TYPES}
    assert set(tales) == set(by_title) and len(tales) == 22 and list(tales) == zh_names
    return {by_title[name]: {'name': c.EN_DISPLAY[name], 'title': tales[name][0], 'body': tales[name][1], 'order': A.succession_label(name, 'en')} for name in zh_names}


def ui_data():
    """Interface strings from references/ui.json (W2). Missing file is a hard error."""
    if not UI_FILE.is_file():
        raise FileNotFoundError('缺少界面文案表 ' + str(UI_FILE) + '；请先补齐 references/ui.json 再运行 three/build.py')
    data = json.loads(UI_FILE.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or set(data) != {'zh', 'en'} or not all(isinstance(data[k], dict) for k in data):
        raise ValueError('references/ui.json 必须只含 zh 与 en 两个对象')
    if set(data['zh']) != set(data['en']):
        raise ValueError('references/ui.json 的 zh 与 en 键集合不一致')
    return data


def i18n_data():
    return {'courtEn': court_en_data(), 'annalsEn': annals_en_data(), 'ui': ui_data()}


def data_script(parts, slot='benji-data'):
    body = ''.join('window.' + name + '=' + js_json(value) + ';' for name, value in parts.items() if value is not None)
    return '<script id="' + slot + '">' + body + '</script>'


def bind_template(raw, data, inline_code=None, licenses='', extra=None):
    html = raw.replace('@@BACK@@', c.back_fragment()).replace('@@CARDSTYLE@@', c.CSS.split('.face{isolation')[1].split('.leaf .face')[0].join(['.face{isolation', '']))
    # Collapse any placeholder-bearing script into one slot so the payload is embedded once.
    html = re.sub(r'<script[^>]*>(?:(?!</script>).)*@@(?:MODELS|COURT|STILLS|ANNALS)@@(?:(?!</script>).)*</script>', DATA_SLOT, html, flags=re.S)
    for leftover in ('@@MODELS@@', '@@COURT@@', '@@STILLS@@', '@@ANNALS@@'):
        html = html.replace(leftover, 'null')
    payload = data_script(data) + (data_script(extra, 'benji-i18n') if extra else '')
    if DATA_SLOT in html:
        html = html.replace(DATA_SLOT, payload, 1)
    elif 'src="viewer.js"' in html or "@@VIEWER@@" in html:
        marker = '<script src="viewer.js"></script>' if '<script src="viewer.js"></script>' in html else '@@VIEWER@@'
        html = html.replace(marker, payload + marker, 1)
    else:
        html = html.replace('</body>', payload + '</body>', 1)
    if inline_code is not None:
        inline = '<script>' + inline_code.replace('</script', '<\\/script') + '</script>'
        if '<script src="viewer.js"></script>' in html:
            html = html.replace('<script src="viewer.js"></script>', inline, 1)
        elif '@@VIEWER@@' in html:
            html = html.replace('@@VIEWER@@', inline, 1)
        else:
            html = html.replace('</body>', inline + '</body>', 1)
    if licenses:
        html = html.rstrip() + '\n<!-- ' + licenses.replace('--', '—') + ' -->\n'
    return html


def build(glb_dir=None):
    stage.mkdir(parents=True, exist_ok=True)
    assets.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        for t in c.TYPES:
            key = t['key']; name = t['title']; emblem = c.LORE[name][1]; file = Path(tmp) / (key + '.glb')
            if glb_dir:
                subprocess.run(['node', str(root / 'node_modules/gltfpack/cli.js'), '-i', str(Path(glb_dir) / (emblem + '.glb')), '-o', str(file), '-cc', '-si', '0.52', '-se', '0.0009'], check=True)
                (assets / (key + '.js')).write_text('window.frogAsset(' + json.dumps(key) + ',"' + base64.b64encode(file.read_bytes()).decode() + '")', encoding='ascii')
            assert (assets / (key + '.js')).is_file()
    court = court_data()
    stills = still_data()
    annals = annals_data()
    i18n = i18n_data()
    embedded = {k: json.loads((assets / (k + '.js')).read_text('ascii').split(',', 1)[1][:-1]) for k in court}
    raw = (root / 'stage.html').read_text(encoding='utf8')
    shutil.copy(root / 'node_modules/three/LICENSE', stage / 'THREE-LICENSE.txt')
    shutil.copy(root / 'node_modules/gltfpack/LICENSE.md', stage / 'MESHOPT-LICENSE.txt')
    # Web deployment: one data script, external viewer and model scripts.
    (stage / 'index.html').write_text(bind_template(raw, {'court': court, 'stills': stills, 'annals': annals}, extra=i18n), encoding='utf8')
    # English stage route: redirect stub into the bilingual stage.
    en_stage = repo / 'web' / 'en' / 'stage'
    en_stage.mkdir(parents=True, exist_ok=True)
    (en_stage / 'index.html').write_text(EN_STUB, encoding='utf8')
    subprocess.run(['node', 'node_modules/esbuild/bin/esbuild', 'viewer.js', '--bundle', '--minify', '--outfile=' + str(stage / 'viewer.js')], cwd=root, check=True)
    for key, still in stills.items():
        (assets / (key + '.webp')).write_bytes(base64.b64decode(still.split(',', 1)[1]))
    code = (stage / 'viewer.js').read_text(encoding='utf8')
    licenses = '\n'.join(p.read_text(encoding='utf8') for p in [repo/'LICENSE', repo/'NOTICE', stage/'THREE-LICENSE.txt', stage/'MESHOPT-LICENSE.txt'])
    # Full offline standalone, compatible with the previous single-file edition.
    standalone = bind_template(raw, {'court': court, 'stills': stills, 'annals': annals, 'embeddedModels': embedded}, inline_code=code, licenses=licenses, extra=i18n)
    standalone_out.write_text(standalone, encoding='utf8')
    # Double-clickable template: embeds all models, works from any folder with WebGL.
    template = bind_template(raw, {'court': court, 'stills': stills, 'annals': annals, 'embeddedModels': embedded}, inline_code=code, licenses=licenses, extra=i18n)
    template_out.write_text(template, encoding='utf8')
    return {'court': court, 'stills': stills, 'annals': annals, 'courtEn': i18n['courtEn'], 'annalsEn': i18n['annalsEn'], 'ui': i18n['ui']}


if __name__ == '__main__':
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
