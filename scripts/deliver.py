"""Deliver one card, rendering the PNG on demand with a local Chromium browser."""
import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from privacy import redact
from build_benji_card import ROOT, resolve, flip_html, front_html, detail_html, PROFILES

PRIVATE_SCHEMA = 'cyber-benji/private-volume'
PRIVATE_VERSION = 1


def render_png(html, dest):
    browsers = [shutil.which(name) for name in ('msedge','google-chrome','chromium','chromium-browser','chrome')]
    for var in ('PROGRAMFILES(X86)', 'PROGRAMFILES', 'LOCALAPPDATA'):
        if os.environ.get(var):
            browsers.extend(Path(os.environ[var])/p for p in ('Microsoft/Edge/Application/msedge.exe','Google/Chrome/Application/chrome.exe'))
    browsers.extend(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
                     '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'])
    browser = next((str(p) for p in browsers if p and Path(p).is_file()), None)
    if not browser:
        return False
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            page = Path(tmp)/'card.html'
            image = Path(tmp)/'card.png'
            page.write_text(html, encoding='utf8')
            subprocess.run([browser, '--headless', '--no-first-run', '--disable-background-networking',
                            f'--user-data-dir={tmp}/profile', '--window-size=1080,1620',
                            '--force-device-scale-factor=1', '--hide-scrollbars', '--virtual-time-budget=1200',
                            f'--screenshot={image}', page.as_uri()], timeout=25, check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            with image.open('rb') as f:
                header = f.read(24)
            if header[:8]!=b'\x89PNG\r\n\x1a\n' or header[16:24]!=bytes.fromhex('0000043800000654'):
                return False
            shutil.copyfile(image,dest)
            return True
    except (OSError, subprocess.SubprocessError):
        return False


def deliver(verdict, out):
    t=resolve(verdict)
    name=t['title']
    png=ROOT/'web'/'cards'/(t['key']+'.png')
    # Render from the canonical card HTML when no pre-rendered PNG is present.
    public=flip_html({'key':t['key']})
    private=detail_html(verdict)
    alias,honor,intro,quote,tags=PROFILES[name]
    content=f'{name} · {alias}\n{honor}\n\n{intro}\n\n{quote}\n#赛博本纪 '+ ' '.join('#'+t for t in tags.split())
    out.mkdir(parents=True,exist_ok=False)
    share=out/'公开';share.mkdir()
    personal=out/'个人卷';personal.mkdir()
    target=share/(name+'.png')
    if png.is_file():
        shutil.copyfile(png,target)
    else:
        front=front_html({'key':t['key']})
        if not render_png(front,target):
            (share/(name+'.html')).write_text(front,encoding='utf8')
            print('本机未能渲染 PNG，已生成可在浏览器中打开的独立卡面 HTML。')
    (share/'翻开本纪卡.html').write_text(public,encoding='utf8')
    (share/'同型说明.txt').write_text(content,encoding='utf8')
    (personal/'我的本纪.html').write_text(private,encoding='utf8')
    volume={'schema':PRIVATE_SCHEMA,'version':PRIVATE_VERSION,'key':t['key']}
    for field in ('honor','desc','architecture','history','boundary'):
        if isinstance(verdict.get(field),str):volume[field]=redact(verdict[field])
    if verdict.get('variant')=='delegate':volume['variant']='delegate'
    axis_notes={}
    for k,v in (verdict.get('axis_notes') or {}).items():
        if k not in ('ming','cong','zhi','qin') or not isinstance(v,dict):continue
        axis_notes[k]={f:redact(v[f][:30] if f=='quote' else v[f]) for f in ('quote','note') if isinstance(v.get(f),str)}
    volume['axis_notes']=axis_notes
    source=personal/'个人本纪.json'
    source.write_text(json.dumps(volume,ensure_ascii=False,indent=2),encoding='utf8')
    builder=ROOT/'three'/'private.py'
    if builder.is_file() and (ROOT/'web/stage/models'/(t['key']+'.js')).is_file():
        import sys
        subprocess.run([sys.executable,'-X','utf8',str(builder),str(source.resolve()),str((personal/'三维本纪.html').resolve())],check=True)
    print(content)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('verdict',type=Path)
    ap.add_argument('--out',required=True,type=Path)
    args=ap.parse_args()
    deliver(json.loads(args.verdict.read_text(encoding='utf-8-sig')),args.out)
