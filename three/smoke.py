from pathlib import Path
from playwright.sync_api import sync_playwright
import os,sys,json
base=Path(__file__).resolve().parents[2];web=base/'cyber-benji/web'
private=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge');p=b.new_page(offline=True,viewport={'width':1100,'height':780},reduced_motion='reduce');errors=[];p.on('pageerror',lambda e: errors.append(str(e)));p.on('console',lambda m:print(m.text[:220]) if m.type in ('warning','error') else None);p.set_default_timeout(6500)
 p.add_init_script('''window.draws=0;const gl=WebGL2RenderingContext.prototype;let orig=gl.drawElements;gl.drawElements=function(...args){window.draws++;return orig.apply(this,args)}''')
 def ready(k):p.wait_for_function('k=>document.body.dataset.ready===k',arg=k)
 def enter(k):
  p.wait_for_function('k=>document.body.dataset.loaded===k',arg=k);assert p.is_visible('#seal');p.click('#seal');ready(k)
 def inspect(screen):
  p.wait_for_timeout(180);p.screenshot(path=str(Path(os.environ['TEMP'])/'benji-3d-preview'/(screen+'.png')))
  print(screen,p.evaluate('''()=>['field','public','personal','slot','label','controls'].map(s=>{let {x,y,width,height}=document.getElementById(s).getBoundingClientRect();return [s,...[x,y,width,height].map(Math.round)]})'''))
 p.goto((base/'赛博本纪·三维登场.html').as_uri());enter('gongjingzong');keys=p.evaluate('Object.keys(window.court)');assert len(keys)==22
 for k in keys:
  p.select_option('#pick',k);ready(k);assert p.locator('#still').is_hidden();assert p.evaluate('document.querySelector("#field canvas").width>0');assert p.inner_text('#profile')
 print('22 scenes OK');p.goto((web/'index.html').as_uri());p.fill('#code','蛙敬宗');p.press('#code','Enter');p.click('#stage');enter('gongjingzong');inspect('full');p.mouse.move(550,280);p.mouse.down();p.mouse.move(735,310,steps=5);p.mouse.up();p.mouse.wheel(0,750);p.wait_for_timeout(240);assert p.evaluate('scrollY>200');p.locator('#notes').fill('我的个人分析 <b>text</b>');p.click('#apply');assert '<b>text</b>' in p.inner_text('#analysis');p.click('#top');p.click('#zoom');assert p.inner_text('#zoom')=='155%';p.click('#reset');p.click('#next');ready(keys[2]);assert not p.inner_text('#analysis');p.click('#prev');ready(keys[1]);p.wait_for_timeout(400);a=p.evaluate('draws');p.wait_for_timeout(450);assert p.evaluate('draws')==a, 'idle redraw';print('idle draws 0')
 if private:
  p.goto(private.as_uri());enter(keys[1]);assert '这个坑' in p.inner_text('#analysis');p.click('#down');inspect('desktop');assert p.evaluate('document.querySelector("#public").getBoundingClientRect().right<document.querySelector("#personal").getBoundingClientRect().left');
  for w,h in [(320,640),(390,844),(844,390),(1440,900)]:
   p.set_viewport_size({'width':w,'height':h});p.evaluate('scrollTo(0,0)');p.wait_for_timeout(250);assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');
   if w==390:inspect('phone-start')
   p.click('#down');p.wait_for_timeout(200)
   if w==390:inspect('phone')
   assert p.evaluate('''()=>{let rect=id=>document.getElementById(id).getBoundingClientRect(),r=rect('field'),s=rect('slot');return Math.abs((r.left+r.right-s.left-s.right)/2)<3&&Math.abs((r.top+r.bottom-s.top-s.bottom)/2)<3}'''),w
  p.emulate_media(reduced_motion='no-preference');p.reload();p.wait_for_function('document.body.dataset.loaded');p.click('#seal');p.wait_for_timeout(950);inspect('entrance');ready(keys[1]);p.click('#retry');p.wait_for_timeout(260);assert p.evaluate('!document.body.dataset.ready');ready(keys[1]);
 assert not errors,errors;print('UI OK');b.close()
