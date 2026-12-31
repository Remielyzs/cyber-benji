import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {effects} from './effects.js';
import {mountImport} from './importer.js';
import {mountShare} from './share.js';
import {mountWiki} from './wiki.js';
import {createEntrance} from './entrance.js';
const param=new URLSearchParams(location.search).get('lang');
let lang=['en','zh'].includes(param)?param:(/^en/i.test(document.documentElement.lang)?'en':'zh');
const getLang=()=>lang,T=k=>window.ui?.[lang]?.[k]??window.ui?.zh?.[k]??k;
const row=k=>(lang==='en'?window.courtEn?.[k]:null)||window.court[k];
const $=id=>document.getElementById(id),keys=Object.keys(window.court),body=document.body,field=$('field');
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches,portrait=matchMedia('(orientation:portrait)');
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n)),mix=(a,b,p)=>a+(b-a)*p,smooth=x=>{x=clamp(x,0,1);return x*x*(3-2*x)};
const back=$('sky').getContext('2d'),front=$('fx').getContext('2d');
const stars=Array.from({length:260},()=>[Math.random(),Math.random(),Math.random(),Math.random()*6.283]);
const fx=effects(back,front,stars),scene=new THREE.Scene(),pivot=new THREE.Group(),loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const band={value:-8},tint={value:new THREE.Color()},cam=new THREE.OrthographicCamera(-2.45,2.45,2.45,-2.45,.01,40);cam.position.z=12;
const entrance=createEntrance({seal:$('seal'),field,front,back,fx,stars,band,pivot});
const files=new Map(),pending=new Map(),fingers=new Map(),notes=new Map();
let renderer,model,key,token=0,w,h,side,span,cy,progress=0,clock=0,opened=false,still=false,requested=0,dirty=true,last=0;
let yaw=0,pitch=0,inertia=0,zoom=1,goal=1,layer=0,dragTime=0;
const controls=['prev','next','down','minus','zoom','plus','reset'];
if(window.privateVolume){const v=window.privateVolume;notes.set(v.key,v)}
for(const k of keys)$('pick').add(new Option('',k));
const mark=$('seal').querySelector('.mark'),hint=$('seal').querySelector('.hint'),originalHint=hint?.textContent;
let noticeKey='noticeLoading';
function notice(id){noticeKey=id;$('notice').textContent=id?T(id):''}
function zoomLabel(){$('zoom').textContent=goal===1?T('zoomCloseup'):Math.round(goal*100)+'%'}
function cardTitle(){return T('docTitleCard').replace('{name}',row(key)[0])}
// Keep the original single-line headings and links on narrow screens.
function fitNames(){
 if(lang!=='en')return;
 for(const box of [$('title'),$('emperor'),$('labelHonor'),$('honor')]){
  const label=box.querySelector('.wiki-emperor-link')||box;
  if(label.firstElementChild)label.textContent=label.textContent;
  for(let i=0;i<4&&box.scrollWidth>box.clientWidth;i++){
   const small=document.createElement('small');
   small.append(label.firstChild);label.append(small);
  }
 }
}
function renderCard(){
 const [name,alias,rar,,honor,profile,quote,tags]=row(key);
 document.title=body.dataset.ready===key?cardTitle():T('docTitleStage');
 const values={title:name,alias,labelHonor:honor,emperor:name,emperorAlias:alias,rar:T('rarLine').replace('{rar}',rar),honor,profile,quote,tags:tags.split(' ').map(x=>'#'+x).join('　')};
 for(const [target,value] of Object.entries(values))$(target).textContent=value;
}
function applyLang(){
 document.documentElement.lang=lang==='en'?'en':'zh-CN';
 for(const el of document.querySelectorAll('[data-i18n]'))el.textContent=T(el.dataset.i18n);
 $('lang').textContent=T('langSwitch');
 for(const [id,label] of Object.entries({lang:'langSwitchAria',retry:'replay',pick:'pickAria',seal:'sealAria',field:'fieldAria',prev:'prevAria',next:'nextAria',minus:'zoomInAria',plus:'zoomOutAria',upload:'uploadAria'}))$(id).setAttribute('aria-label',T(label));
 $('still').alt=T('stillAlt');$('notes').placeholder=T('textareaPlaceholder');
 $('down').replaceChildren(T('downHint'),$('down').querySelector('span'));
 // The two-line seal and its caption are injected by back_fragment().
 if(mark){const brand=T('brand'),parts=lang==='en'?brand.split(' '):[brand.slice(0,2),brand.slice(2)];mark.replaceChildren(parts[0],document.createElement('br'),parts[1])}
 if(hint)hint.textContent=lang==='en'?T('share.canvasFooter').split('✦').pop().trim():originalHint;
 for(const option of $('pick').options){const [name,alias]=row(option.value);option.textContent=`${name} · ${alias}`}
 zoomLabel();notice(noticeKey);
}
function setLang(next){
 lang=next;applyLang();renderCard();analysis(true);
 importer?.refresh();share.refresh?.();measure();
 try{const url=new URL(location.href);url.searchParams.set('lang',lang);history.replaceState(history.state,'',url)}catch{}
}
$('lang').onclick=()=>setLang(lang==='en'?'zh':'en');
function put(parent,kind,text){if(typeof text!=='string'||!text.trim())return;const el=document.createElement(kind);el.textContent=text;parent.append(el)}
function analysis(keepDraft=false){
 const v=notes.get(key),root=$('analysis');root.replaceChildren();
 if(!keepDraft){$('notes').value='';$('upload').value=''}
 $('warning').textContent='';$('tools').hidden=!!v;$('edit').hidden=!v;
 $('head').textContent=v?.honor||T('headDefault');
 if(v){for(const p of (v.desc||'').split(/\n+/))put(root,'p',p);
  for(const [id,title] of Object.entries({ming:'axisMing',cong:'axisCong',zhi:'axisZhi',qin:'axisQin',architecture:'axisArchitecture',history:'axisHistory',boundary:'axisBoundary'})){
   const item=v.axis_notes?.[id];if(!item?.note&&!v[id])continue;
   const part=document.createElement('section');put(part,'h3',T(title));put(part,'q',item?.quote);put(part,'p',item?.note||v[id]);root.append(part)
  }}
 wiki.refresh();fitNames();
}
function saveNote(v){
 if(!v||v.key!==key||typeof v.desc!=='string'||!v.desc.trim())throw Error(T('warningKey'));
 notes.set(key,v);analysis();$('personal').scrollIntoView({block:'start'})
}
$('apply').onclick=()=>{try{saveNote({key,desc:$('notes').value})}catch(e){$('warning').textContent=T('warningEmpty')}};
$('upload').onchange=async e=>{const f=e.target.files[0];if(!f)return;try{if(f.size>250000)throw Error();saveNote(JSON.parse(await f.text()))}catch{$('warning').textContent=T('warningMismatch')}};
$('edit').onclick=()=>{notes.delete(key);analysis()};
function setup(){
 renderer=new THREE.WebGLRenderer({alpha:true,antialias:true,powerPreference:'high-performance'});field.append(renderer.domElement);
 renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12;
 scene.add(pivot,new THREE.HemisphereLight(0xfff5f0,0xb0a1d1,1.1));cam.updateMatrixWorld();
 for(const [x,y,z,color,power] of [[-4,6,5,0xffecd7,2.25],[4,2,4,0xc5deff,1.28],[2,5,-4,0xffdda1,3.24],[-3,1,-2,0x9acaff,1.6]]){const l=new THREE.DirectionalLight(color,power);l.position.set(x,y,z);scene.add(l)}
 renderer.domElement.addEventListener('webglcontextlost',()=>fallback('webglLost'));
}
function studio(o){
 if(!o.isMesh)return;const src=o.material;
 const m=new THREE.MeshStandardMaterial({color:src.color,roughness:clamp(src.roughness,.26,.72),metalness:src.metalness*.68,emissive:src.emissive,emissiveIntensity:src.emissiveIntensity,side:THREE.FrontSide});
 m.onBeforeCompile=s=>{s.uniforms.band=band;s.uniforms.tint=tint;
 s.fragmentShader='uniform float band; uniform vec3 tint;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
  float edge=pow(1.-clamp(normal.z,0.,1.),3.);
  float delta=abs(vViewPosition.y-.32*vViewPosition.x-band);
  vec3 softbox=reflect(vec3(0.,0.,-1.),normal);
  float reflection=smoothstep(.42,.65,softbox.y)*.32+smoothstep(.78,.94,abs(softbox.x))*.28;
  outgoingLight+=tint*edge*.28+reflection*(.11+metalnessFactor)*diffuseColor.rgb;
  if(delta<1.7)outgoingLight+=vec3(1.,.76,.37)*(exp(-delta*20.)*(.54+edge*2.5)+exp(-delta*4.)*.19);
  #include <opaque_fragment>`)};
 o.material=m;src.dispose();
}
function free(obj){obj.traverse(o=>{if(o.isMesh){o.geometry.dispose();o.material.dispose()}})}
window.frogAsset=(k,encoded)=>pending.get(k)?.(encoded);
function read(k){
 if(window.embeddedModels)return Promise.resolve(window.embeddedModels[k]);
 if(!files.has(k))files.set(k,new Promise((resolve,reject)=>{
  const s=document.createElement('script');s.src=`models/${k}.js`;pending.set(k,resolve);
  s.onload=s.onerror=()=>{s.remove();pending.delete(k);reject(Error('model unavailable'))};document.body.append(s)
 }).catch(e=>{files.delete(k);throw e}));
 return files.get(k)
}
function fallback(msg){still=true;$('still').src=window.stills?.[key]||`models/${key}.webp`;$('still').hidden=false;if(renderer)renderer.domElement.hidden=true;notice(msg)}
function reset(){yaw=pitch=inertia=0;setZoom(1)}
function setZoom(n){goal=clamp(n,.72,2.05);zoomLabel();body.classList.toggle('closeup',goal>1.2&&progress<.15);dirty=true;wake()}
function wake(){if(!requested)requested=requestAnimationFrame(frame)}
function drawSky(t=0,pulse=0){
 back.clearRect(0,0,w,h);back.save();for(const [x,y,r,a] of stars){let alpha=.58+.29*Math.sin(a);if(r>.947)fx.spark(back,x*w,y*h,r*3,alpha);else{back.fillStyle='#ede4ff';back.globalAlpha=alpha;back.fillRect(x*w,y*h,.5+r,.5+r)}}back.restore();
 if(pulse>0){fx.orbit(back,t,pulse);const g=back.createRadialGradient(w/2,cy,0,w/2,cy,span*.72);g.addColorStop(0,`rgba(255,222,160,${pulse*.72})`);g.addColorStop(1,'#aa71ff00');back.fillStyle=g;back.fillRect(0,0,w,h)}
}
function size(){
 w=document.documentElement.clientWidth;h=innerHeight;const vertical=portrait.matches;cy=h*(vertical?.391:.427);span=Math.min(h*(vertical?.51:.60),w*.795);side=Math.round(span*1.36);
 field.style.width=field.style.height=side+'px';const ratio=Math.min(devicePixelRatio,1.65,920/side);
 for(const ctx of [back,front]){ctx.canvas.width=w;ctx.canvas.height=h}
 if(renderer){renderer.setSize(Math.round(side*ratio),Math.round(side*ratio),false)}
 fx.place(w/2,cy,span);drawSky();dirty=true;layout();
}
function layout(){
 const d=$('intro').offsetHeight;const oldLayer=layer;progress=clamp(scrollY/d,0,1);layer=smooth(progress);const slot=$('slot').getBoundingClientRect();
 const dock=Math.min(slot.width,slot.height)*1.18;
 const scale=mix(1,dock/side,layer)*mix(zoom,1,layer);
 const x=mix(w/2,slot.left+slot.width/2,layer),y=mix(cy,slot.top+slot.height/2,layer);
 field.style.transform=`translate3d(${x-side*scale/2}px,${y-side*scale/2}px,0) scale(${scale})`;
 body.style.setProperty('--level',smooth((progress-.38)/.56));
 body.classList.toggle('docked',progress>.55);body.classList.toggle('closeup',goal>1.2&&progress<.15);
 $('show').style.opacity=1-smooth(progress/.44);
 field.style.pointerEvents=opened&&!clock&&progress<.06?'auto':'none';
 if(opened&&oldLayer!==layer&&(Math.abs(yaw)+Math.abs(pitch)>.0001)){dirty=true;wake()}
}
function measure(){body.classList.toggle('unstable',$('public').offsetHeight+parseFloat(getComputedStyle($('book')).paddingTop)+10>innerHeight);layout()}
function setButtons(on){for(const id of controls){const b=$(id);if(b)b.disabled=!on}const r=$('retry');if(r)r.disabled=!on;const p=$('pick');if(p)p.disabled=!on}
function resetModel(){if(model){pivot.rotation.set(.178,0,0);pivot.scale.setScalar(1);pivot.position.y=0}band.value=-8}
function showBack(){
 window.scrollTo(0,0);opened=false;clock=0;delete body.dataset.ready;
 entrance.reset();resetModel();document.title=T('docTitleStage');
 body.classList.add('closed');body.classList.remove('playing','closeup','docked');
 $('book').inert=true;
 $('retry').hidden=true;$('pick').disabled=true;
 $('seal').hidden=false;$('seal').disabled=false;$('seal').removeAttribute('style');
 $('show').style.visibility='hidden';$('label').style.opacity='';
 field.style.visibility='hidden';field.style.opacity='';
 $('still').hidden=!still;
 notice(still?'noticeStill':'noticeReady');
 setButtons(false);
 front.clearRect(0,0,w,h);drawSky();
 measure();dirty=true;
}
function play(){
 if($('seal').disabled||opened||body.dataset.loaded!==key)return;
 delete body.dataset.ready;window.scrollTo(0,0);reset();zoom=1;goal=1;zoomLabel();
 opened=true;clock=performance.now();last=clock;
 body.classList.remove('closed','closeup');body.classList.add('playing');
 $('book').inert=true;
 $('seal').hidden=false;$('seal').style.pointerEvents='none';
 notice(null);$('retry').hidden=true;
 $('show').style.visibility='hidden';$('label').style.opacity='0';
 setButtons(false);
 field.style.visibility='visible';
 measure();dirty=true;
 entrance.start({key,tone:row(key)[3],reduced});
 wake();
}
function finishEntrance(){
 clock=0;
 front.clearRect(0,0,w,h);drawSky();
 resetModel();
 $('seal').hidden=true;$('seal').style.pointerEvents='none';
 field.style.opacity='';field.style.visibility='visible';
 $('show').style.visibility='';$('label').style.opacity='1';
 body.classList.remove('playing');
 $('book').inert=false;$('retry').hidden=false;
 setButtons(true);
 document.title=cardTitle();
 body.dataset.ready=key;
 layout();
 if(model&&!still&&renderer)renderer.render(scene,cam);
 dirty=false;
}
async function load(k){
 const id=++token;delete body.dataset.loaded;delete body.dataset.ready;
 key=k;opened=false;clock=0;still=false;last=0;
 entrance.reset();
 window.scrollTo(0,0);reset();
 body.classList.add('closed');body.classList.remove('playing','closeup','docked');
 $('book').inert=true;
 $('pick').value=k;$('pick').disabled=true;
 const tone=row(k)[3];body.style.setProperty('--tone','#'+tone);tint.value.set('#'+tone);
 renderCard();
 analysis();
 setButtons(false);
 $('retry').hidden=true;field.style.visibility='hidden';field.style.opacity='';
 $('seal').hidden=false;$('seal').disabled=true;$('seal').removeAttribute('style');
 notice('noticeLoading');
 $('show').style.visibility='hidden';$('label').style.opacity='';
 $('still').hidden=true;if(renderer)renderer.domElement.hidden=false;
 front.clearRect(0,0,w,h);drawSky();layout();
 if(model){pivot.remove(model);free(model);model=null}
 resetModel();
 try{
  if(!renderer||renderer.getContext().isContextLost())throw Error('WebGL unavailable');
  renderer.domElement.hidden=false;const raw=await read(k);if(id!==token)return;
  const buf=Uint8Array.fromBase64?Uint8Array.fromBase64(raw):Uint8Array.from(atob(raw),x=>x.charCodeAt(0));const {scene:obj}=await loader.parseAsync(buf.buffer,'');if(id!==token){free(obj);return}
  const box=new THREE.Box3().setFromObject(obj,true),center=box.getCenter(new THREE.Vector3()),dims=box.getSize(new THREE.Vector3());const s=3.55/Math.max(dims.x,dims.y);obj.scale.setScalar(s);obj.position.copy(center).multiplyScalar(-s);obj.traverse(studio);
  model=obj;pivot.add(obj);resetModel();
  renderer.compile(scene,cam);renderer.render(scene,cam);
 }catch(e){if(id!==token)return;console.warn(e);fallback('staticPreview')}
 notice(still?'noticeStill':'noticeReady');
 $('seal').disabled=false;body.dataset.loaded=k;
}
function frame(now){
 requested=0;const dt=clamp((now-last)/1000,.001,.05);last=now;if(!opened)return;
 if(clock){
  const t=Math.max(0,(now-clock)/1000);
  front.clearRect(0,0,w,h);drawSky();
  const done=entrance.frame({t,w,h,cy,span,layer,yaw,pitch,still});
  if(t>1.1&&!done){$('show').style.visibility='visible';$('label').style.opacity=smooth((t-1.1)/.55)}
  if(model&&!still&&renderer)renderer.render(scene,cam);
  if(done){finishEntrance();return}
  dirty=true;wake();return;
 }
 if(!fingers.size&&Math.abs(inertia)>.0006){yaw+=inertia*dt*60;inertia*=Math.exp(-dt*8);dirty=true}
 if(Math.abs(goal-zoom)>.001){zoom+=(goal-zoom)*(reduced?1:1-Math.exp(-dt*15));layout()}
 if(dirty&&model&&!still&&renderer){
  pivot.rotation.set(.178+pitch*(1-layer),yaw*(1-layer),0,'YXZ');
  pivot.scale.setScalar(1);pivot.position.y=0;band.value=-8;
  renderer.render(scene,cam);
 }
 dirty=false;if(clock||(!fingers.size&&Math.abs(inertia)>.0006)||Math.abs(goal-zoom)>.001)wake()
}
function step(i){location.hash=keys[(keys.indexOf(key)+i+keys.length)%keys.length]}
function scrollToY(y){window.scrollTo({top:y,behavior:reduced?'instant':'smooth'})}
$('down').onclick=()=>scrollToY($('intro').offsetHeight);$('top').onclick=()=>scrollToY(0);
$('pick').onchange=e=>location.hash=e.target.value;
window.onhashchange=()=>{const k=location.hash.slice(1);load(keys.includes(k)?k:(window.privateVolume?.key||'gongjingzong'))};
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);$('seal').onclick=play;$('retry').onclick=showBack;
$('plus').onclick=()=>setZoom(goal+.22);$('minus').onclick=()=>setZoom(goal-.22);$('zoom').onclick=()=>setZoom(goal>1.2?1:1.55);$('reset').onclick=reset;
const distance=()=>{const [a,b]=fingers.values();return Math.hypot(a.x-b.x,a.y-b.y)};
field.onpointerdown=e=>{if(!opened||clock)return;field.setPointerCapture(e.pointerId);fingers.set(e.pointerId,e);inertia=0};
field.onpointermove=e=>{if(!opened||clock)return;const old=fingers.get(e.pointerId);if(!old)return;const d=fingers.size===2?distance():0;fingers.set(e.pointerId,e);if(d>0){setZoom(goal*distance()/d);return}const dx=(e.x-old.x)/span*3.65;yaw+=dx;dragTime=performance.now();inertia=reduced?0:clamp(dx,-.065,.065);if(e.pointerType==='mouse')pitch=clamp(pitch+(e.y-old.y)/span*2,-.42,.48);dirty=true;wake()};
field.onpointerup=field.onpointercancel=field.onlostpointercapture=e=>{fingers.delete(e.pointerId);if(performance.now()-dragTime>90)inertia=0;wake()};field.ondblclick=e=>{if(opened&&!clock)$('zoom').onclick()};
window.onkeydown=e=>{if(/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;if(!opened){if(e.target===$('lang'))return;if(e.key==='Enter'||e.key===' '){e.preventDefault();play()}return}if(clock)return;if(e.key==='Escape')reset();if(e.key==='ArrowLeft'||e.key==='ArrowRight'){yaw+=e.key==='ArrowLeft'?-.28:.28;dirty=true;wake()}if(e.key==='+'||e.key==='=')setZoom(goal+.2);if(e.key==='-')setZoom(goal-.2)};
try{setup()}catch{renderer=null}
history.scrollRestoration='manual';window.addEventListener('scroll',layout,{passive:true});window.addEventListener('resize',()=>{size();fitNames();measure();wake()});
const start=location.hash.slice(1);
key=keys.includes(start)?start:(window.privateVolume?.key||'gongjingzong');
applyLang();
const wiki=mountWiki({getKey:()=>key,getLang});
const share=mountShare({root:$('shareRoot'),getKey:()=>key,getLang});
let importer;
if(window.privateVolume)$('importRoot').hidden=true;
else importer=mountImport({root:$('importRoot'),keys,getLang,onImport:v=>{
 if(!v||typeof v!=='object'||!keys.includes(v.key))return;
 notes.set(v.key,v);
 load(v.key);
}});
setButtons(false);
size();
load(key);
