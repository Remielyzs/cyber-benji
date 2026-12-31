export function effects(back,front,stars){
const tau=Math.PI*2;let cx,cy,span;
function spark(c,x,y,r,alpha){c.globalAlpha=alpha;c.fillStyle='#ffebbb';c.beginPath();c.moveTo(x-r,y);c.lineTo(x-r*.14,y-r*.14);c.lineTo(x,y-r*1.4);c.lineTo(x+r*.14,y-r*.14);c.lineTo(x+r,y);c.lineTo(x+r*.14,y+r*.14);c.lineTo(x,y+r*1.4);c.lineTo(x-r*.14,y+r*.14);c.fill()}
function orbit(c,t,power){
 c.save();c.translate(cx,cy);const radius=span*.585;c.rotate(t*.013);c.lineWidth=.8;
 for(const [r,color] of [[1,'#d7af73aa'],[1.035,'#f7cb854d'],[.91,'#b699d535'],[1.25,'#ac8ed622']]){c.strokeStyle=color;c.beginPath();c.arc(0,0,radius*r,0,tau);c.stroke()}
 c.strokeStyle='#f3d49099';c.beginPath();for(let i=0;i<144;i++){let a=i*tau/144;c.moveTo(Math.cos(a)*radius,Math.sin(a)*radius);let r=radius*(i%12===0?1.065:i%3===0?1.027:1.012);c.lineTo(Math.cos(a)*r,Math.sin(a)*r)}c.stroke();
 for(let i=0;i<12;i++){let a=i*tau/12;spark(c,Math.cos(a)*radius,Math.sin(a)*radius,i%3===0?9:4,.75)}
 c.rotate(-t*.1);for(let j=0;j<2;j++){let a=Math.PI*j;for(let i=0;i<48;i++){c.globalAlpha=(.4+power*.6)*(1-i/48);c.strokeStyle='#ffe3a3';c.lineWidth=2.2;c.beginPath();c.arc(0,0,radius,a-i*.024-.025,a-i*.024);c.stroke()}spark(c,Math.cos(a)*radius,Math.sin(a)*radius,7+power*10,1)}c.restore();
}
function ribbon(t,intensity){
 if(intensity<.003)return;
 for(let j=0;j<2;j++){
  const angle=t*4.45+j*Math.PI;let last;
  for(let i=0;i<=105;i++){
   const f=i/105,a=angle+f*3.7,r=span*(.64-.13*f),x=cx+Math.cos(a)*r,y=cy+span*(.73-t*.49+.36*(1-f)+.135*Math.sin(a)-.095*Math.cos(a));
   const c=Math.sin(a)>0?front:back;
   if(last){c.save();c.globalCompositeOperation='lighter';c.strokeStyle=j?'#88ccff':'#ffcc72';c.lineCap='round';c.beginPath();c.moveTo(...last);c.lineTo(x,y);for(const [width,opacity] of [[19,.055],[7,.15],[1.8,.94]]){c.lineWidth=width*f;c.globalAlpha=intensity*f*opacity;c.stroke()}if(i===105)spark(c,x,y,14,intensity);c.restore()}last=[x,y];
  }
 }
}

return {spark,orbit,ribbon,place(x,y,size){cx=x;cy=y;span=size}}
}