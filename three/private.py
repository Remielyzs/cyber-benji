"""Make a private single-role copy from a local verdict. Keep it outside web/."""
from pathlib import Path
import argparse
import base64
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))


def js_json(value):
    return json.dumps(value, ensure_ascii=False).replace('</', '<\\/').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')


def court_row(key):
    import build_benji_card as c
    t = next(item for item in c.TYPES if item['key'] == key)
    name = t['title']
    row = [name, c.PROFILES[name][0], t['rar'], c.LORE[name][4], *c.PROFILES[name][1:]]
    assert len(row) == 8
    return row


def annals_data():
    import annals as A
    import build_benji_card as c
    _, _, tales = A.collection(True)
    by_title = {t['title']: t['key'] for t in c.TYPES}
    assert set(tales) == set(by_title) and len(tales) == 22
    return {by_title[name]: {'name': name, 'title': tales[name][0], 'body': tales[name][1], 'order': A.succession_label(name)} for name in tales}


def clean_volume(v):
    clean = {field: v[field] for field in ('key', 'honor', 'desc', 'architecture', 'history', 'boundary') if field in v}
    clean['axis_notes'] = {name: {f: record[f] for f in ('quote', 'note') if f in record} for name, record in (v.get('axis_notes') or {}).items() if name in ['ming', 'cong', 'zhi', 'qin'] and isinstance(record, dict)}
    return clean


def build(verdict, out):
    stage = ROOT / 'web/stage'
    if out.resolve().is_relative_to(ROOT):
        raise ValueError('私人卷须保存在发布目录外')
    v = json.loads(verdict.read_text(encoding='utf-8-sig'))
    raw = (stage / 'index.html').read_text(encoding='utf8')
    key = v['key']
    row = court_row(key)
    embedded = json.loads((stage / 'models' / (key + '.js')).read_text('ascii').split(',', 1)[1][:-1])
    still = 'data:image/webp;base64,' + base64.b64encode((stage / 'models' / (key + '.webp')).read_bytes()).decode('ascii')
    script = (data_script([('court', {key: row}), ('stills', {key: still}), ('annals', annals_data()), ('privateVolume', clean_volume(v)), ('embeddedModels', {key: embedded})]))
    js = (stage / 'viewer.js').read_text(encoding='utf8').replace('</script', '<\\/script')
    license_text = '\n'.join(p.read_text(encoding='utf8') for p in [stage.parents[1]/'LICENSE', stage.parents[1]/'NOTICE', *sorted(stage.glob('*-LICENSE.txt'))])
    html = re.sub(r'<script id="benji-data">.*?</script>', '', raw, count=1, flags=re.S)
    payload = '<style>#pick,.step{display:none}</style>' + script + '<script>' + js + '</script>'
    viewer = re.compile(r'<script[^>]*src=["\']viewer\.js["\'][^>]*></script>')
    if viewer.search(html):
        html = viewer.sub(lambda _: payload, html, count=1)
    elif '@@VIEWER@@' in html:
        html = html.replace('@@VIEWER@@', payload, 1)
    else:
        html = html.replace('</body>', payload + '</body>', 1)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html.rstrip() + '\n<!-- ' + license_text.replace('--', '—') + ' -->\n', encoding='utf8')


def data_script(parts):
    return '<script id="benji-data">' + ''.join('window.' + name + '=' + js_json(value) + ';' for name, value in parts) + '</script>'


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('verdict', type=Path)
    ap.add_argument('out', type=Path)
    args = ap.parse_args()
    build(args.verdict, args.out)
