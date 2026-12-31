"""Portal-only Easter egg. Never register this character in the typing roster."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def install_bonus(page, folder=None, en=False):
    image = 'chairfrog'
    data = dict(name='Chairfrog', honor='Secret 00 · The Two-Pixel Commander',
        intro='You gave the team complete creative freedom. Three minutes later, you were leaning over the designer’s shoulder with a ruler.',
        quote='“Two pixels to the left. Who said three? Back one.”',
        tag='#Chairfrog #TwoPixels #LetMeDrive', chapter='The Missing Pixel', order='A tale outside the succession',
        story='The Chair gave the court artists free rein to design a seal. “No need to run it by me.”\n\nBefore the ink was dry, three orders arrived. Two pixels left. One right. One more right.\n\nThe apprentice quietly put the original back. The Chair studied it for a long time. “There. Dead center.”\n\nThe clerk recorded one revision. The artists recorded three. The seal had not moved.') if en else dict(
        name='蛙委员长', honor='隐藏款 〇〇 · 蛙中正 · 微操大师',
        intro='开工时说「你们放手去做」。三分钟后，搬了把椅子坐到设计师身边，手里还带了把尺。',
        quote='「往左挪两像素。谁让你挪三个的？退回来一个。」',
        tag='#蛙中正 #微操大师 #鼠标给我', chapter='一像素未动', order='蛙朝番外 · 不入传位次序',
        story='委员长命画院制印，曰：「诸君放手去做，不必事事请示。」\n\n墨未干，手令三至。先令左移两像素，继令右移一像素，旋又令右移一像素。\n\n小吏悄悄换回初稿。委员长端详良久，颔首曰：「这就中正了。」\n\n史官记其事曰：公好放权，事无巨细，皆亲授方略。')
    data['artKey'] = image
    return page.replace('@@BONUS@@', SCRIPT.replace('@@ROW@@', json.dumps(data, ensure_ascii=False)))


SCRIPT = r'''
const bonus=@@ROW@@;
async function openBonus(raw){
 const code=raw.toLowerCase().replace(/[\s，。！？！,.「」“”]/g,'');
 if(!['chairfrog','蛙委员长','蛙中正','中正','往左挪两像素','往左边挪两像素','往左挪2像素','往左边挪2像素','2pxleft','twopixelstotheleft'].includes(code))return false;
 try{
  const still=await BenjiCards.ensureArt(bonus.artKey);
  const lang=document.documentElement.lang==='en'?'en':'zh';
  const drawn=await BenjiCards.renderBonusCard({lang,still});
  window.__benjiCurrentPortrait=still;
  for(const id of ['name','honor','intro','quote','tag','chapter','order','story'])$(id).textContent=bonus[id];
  if($('zh'))$('zh').textContent='';
  $('card').src=drawn.dataUrl;$('card').alt=bonus.name;
  $('save').href=drawn.dataUrl;$('save').download=bonus.name+'.png';
  $('stage').hidden=true;$('result-hint').hidden=true;
  switcher.href=home+'#chairfrog';
  $('share').onclick=()=>copy([bonus.name,bonus.quote,bonus.tag].join('\n'),'feedback','manualShare',document.documentElement.lang==='en'?'Copied.':'分享句已复制。');
  $('failed').textContent='';$('start').hidden=true;$('result').hidden=false;$('name').focus({preventScroll:true});window.scrollTo(0,0);
 }catch(err){$('failed').textContent=document.documentElement.lang==='en'?'Could not render the secret card — please refresh.':'隐藏款生成失败，请刷新重试。';}
 return true;
}
$('retry').addEventListener('click',()=>{$('result-hint').hidden=false});
if(location.hash==='#chairfrog')openBonus('chairfrog');
window.addEventListener('hashchange',()=>{if(location.hash==='#chairfrog')openBonus('chairfrog')});
'''
