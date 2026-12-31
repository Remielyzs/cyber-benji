"""uv run --with playwright --with pillow python gallery.py <sample directory>"""
from pathlib import Path
import sys, json, shutil
from playwright.sync_api import sync_playwright
from PIL import Image
from build_benji_card import ROOT, TYPES, LORE, book_html, front_html, flip_html, detail_html, back_html


def export(page, folder, verdict, prefix):
    for suffix, html in [('front',front_html(verdict)),('back',back_html()),('detail',detail_html(verdict)),('flip',flip_html(verdict))]:
        path = folder/(prefix+suffix+'.html')
        path.write_text(html,encoding='utf-8')
        page.set_viewport_size({'width':1080,'height':1620})
        page.goto(path.as_uri())
        page.screenshot(path=str(path.with_suffix('.png')),full_page=True)
        if suffix=='flip':
            page.emulate_media(reduced_motion='reduce')
            page.keyboard.press('Tab'); page.keyboard.press('Enter')
            assert page.locator('button').get_attribute('aria-pressed')=='true'
            page.locator('button').click()
            assert page.locator('button').get_attribute('aria-pressed')=='false'
        for width in [320,390,768]:
            page.set_viewport_size({'width':width,'height':800})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    report = ['# 赛博本纪 · 个人卷', next(t['title'] for t in TYPES if t['key']==verdict['key']),verdict.get('desc','')]
    for axis,label in [('ming','断事'),('cong','纳谏'),('zhi','驭臣'),('qin','勤逸')]:
        item = verdict.get('axis_notes',{}).get(axis,{})
        report.extend(['## '+label,'> '+item.get('quote','')[:30],item.get('note','未见')])
    report.extend(verdict.get(k,'') for k in ['architecture','history','boundary'])
    from privacy import redact
    (folder/('report.md' if prefix=='benji_' else 'sample-report.md')).write_text(redact('\n\n'.join(report)),encoding='utf-8')
    if prefix=='benji_':
        (folder/'蛙朝传印录.html').write_text(book_html(LORE,reigns=True),encoding='utf-8')
        import base64
        png = base64.b64encode((folder/'benji_front.png').read_bytes()).decode('ascii')
        (folder/'index.html').write_text('''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>赛博本纪 · 开卷</title><style>body{background:#090817;margin:0;color:#ffe8b3;font:17px/1.7 system-ui;text-align:center}iframe{width:100%;height:calc(100dvh - 72px);border:0;display:block}nav{display:flex;justify-content:center;gap:clamp(8px,4vw,60px);padding:14px 0;font-size:clamp(14px,4vw,17px)}a{color:inherit;text-underline-offset:6px;padding:5px}a:focus-visible{outline:2px solid #fff}</style><iframe src="benji_flip.html" title="本纪卡"></iframe><nav><a href="card_share.png" download="本纪卡.png">保存分享图</a><a href="benji_detail.html">读个人本纪</a><a style="color:#b6b0c6;font-size:.9em" href="蛙朝传印录.html">蛙朝传印录</a></nav></html>'''.replace('href="card_share.png"','href="data:image/png;base64,'+png+'"'),encoding='utf-8')
        shutil.copyfile(folder/'benji_front.png',folder/'card_share.png')
        page.goto((folder/'index.html').as_uri())
        page.frame_locator('iframe').locator('button').click()
        assert page.frame_locator('iframe').locator('button').get_attribute('aria-pressed')=='true'
        with page.expect_download() as download: page.locator('a').first.click()
        assert Path(download.value.path()).read_bytes()==(folder/'benji_front.png').read_bytes()
        page.locator('a[href="benji_detail.html"]').click()
        assert page.locator('article').count()==1
        for old,new in [('front','share'),('back','back'),('detail','private'),('flip','flip'),('front','light')]:
            for ext in ['.html','.png']: shutil.copyfile(folder/(prefix+old+ext),folder/('card_'+new+ext))
    else:
        for name in ['sample-card','sample-card-light']: shutil.copyfile(folder/(prefix+'front.png'),folder/(name+'.png'))
        for ext in ['.html','.png']:
            shutil.copyfile(folder/(prefix+'detail'+ext),folder/('sample-card-private'+ext))
            shutil.copyfile(folder/(prefix+'back'+ext),ROOT/'assets'/('card-back'+ext))


def main(folder):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge')
        page = browser.new_page(offline=True)
        page.set_default_timeout(4500)
        errors=[]
        page.on('pageerror',lambda err:errors.append(str(err)))
        sheet=Image.new('RGB',(1440,3240),'#090817')
        for i,t in enumerate(TYPES):
            v={'key':t['key']}
            poisoned=dict(v,**{k:'PRIVATE_MARK' for k in ['title','zhuang','desc','honor','rarity','history','axis_notes','scores','quotes','variant']})
            for render in (front_html,flip_html): assert render(poisoned)==render(v)
            page.set_content(front_html(v))
            if '--deck' in sys.argv:
                deck=folder/'二十二张本纪卡'
                deck.mkdir(exist_ok=True)
                page.set_viewport_size({'width':1080,'height':1620})
                page.screenshot(path=str(deck/(t['title']+'.png')))
                (deck/(t['title']+'.html')).write_text(flip_html(v),encoding='utf-8')
            page.set_viewport_size({'width':360,'height':540})
            assert page.evaluate('''()=>{let r=s=>document.querySelector(s).getBoundingClientRect();return document.querySelector('img').naturalWidth>0&&r('.verse').bottom<r('.rank').top&&r('.name').bottom<r('.verse').top&&r('.rank').bottom<530}'''), t['title']
            from io import BytesIO
            sheet.paste(Image.open(BytesIO(page.screenshot())),(360*(i%4+(i>=20)),540*(i//4)))
        sheet.save(folder/'二十二型.png')
        export(page,folder,json.loads((folder/'verdict.json').read_text(encoding='utf-8-sig')),'benji_')
        if '--examples' in sys.argv:
            examples=ROOT/'examples'
            export(page,examples,json.loads((examples/'verdict.sample.json').read_text(encoding='utf-8-sig')),'sample-benji-')
        assert not errors,errors
        browser.close()
        print('22 faces, privacy isolation, mobile widths, keyboard and click passed')

if __name__=='__main__': main(Path(sys.argv[1]).resolve())
