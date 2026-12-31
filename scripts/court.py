"""Single public roster, derived from the behavioral reference table."""
from pathlib import Path
from base64 import b64encode
from functools import lru_cache
from sigils import sigil
ROOT=Path(__file__).resolve().parents[1]

def catalog():
    rows=(ROOT/'references'/'taxonomy.md').read_text(encoding='utf-8').splitlines()
    return [dict(title=title,key=key,rar=rar) for line in rows if line.startswith('|蛙') for title,key,rar in [line.split('|')[1:4]]]

TYPES=catalog()
RARITY={t['key']:t['rar'] for t in TYPES}

@lru_cache(maxsize=22)
def portrait(emblem):
    data=(ROOT/'assets'/'court'/(emblem+'.webp')).read_bytes()
    return 'data:image/webp;base64,'+b64encode(data).decode('ascii')


def mark(e):
    return '<svg aria-hidden="true" viewBox="0 0 100 100" style="width:85%;transform:rotate(-45deg)">'+sigil(e)+'</svg>'
