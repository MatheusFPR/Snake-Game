import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Jogo da Cobrinha", page_icon="🐍", layout="centered")
st.markdown("<h2 style='text-align:center;margin:0'>🐍 Jogo da Cobrinha</h2>", unsafe_allow_html=True)

GAME_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<style>
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;padding:8px;font-family:sans-serif;display:flex;flex-direction:column;align-items:center;user-select:none}
.hud{width:100%;max-width:500px;display:flex;justify-content:space-between;background:#f3f4f6;border:1px solid #e5e7eb;border-radius:10px;padding:8px 14px;margin-bottom:8px;font-weight:700}
.hud span{color:#16a34a;margin-left:4px}
.wrap{position:relative;width:100%;max-width:500px;aspect-ratio:1/1;border-radius:14px;overflow:hidden;border:4px solid #3f6212;touch-action:none}
canvas{width:100%;height:100%;display:block;cursor:crosshair}
.ov{position:absolute;inset:0;background:rgba(15,23,42,.85);display:none;flex-direction:column;align-items:center;justify-content:center;color:#fff;text-align:center;padding:20px}
.ov.on{display:flex}
.ov h2{margin:0 0 8px;color:#f87171;font-size:2rem}
.ov .fs{font-size:1.3rem;color:#4ade80;font-weight:700;margin:10px 0 18px}
button{background:#22c55e;color:#052e16;border:0;border-radius:10px;padding:12px 24px;font-size:1rem;font-weight:700;cursor:pointer}
</style>
</head>
<body>
<div class="hud">
  <div>Placar:<span id="sc">0</span></div>
  <div>Vel.:<span id="sp">1.0x</span></div>
  <div>Fruta:<span id="fr">🍎</span></div>
</div>
<div class="wrap">
  <canvas id="c" width="520" height="520"></canvas>
  <div class="ov" id="ov">
    <h2>Fim de Jogo</h2>
    <div>A cobrinha colidiu com ela mesma!</div>
    <div class="fs" id="fs">Placar final: 0</div>
    <button id="rb" type="button">Reiniciar Jogo</button>
  </div>
</div>
<script>
const c=document.getElementById("c"),ctx=c.getContext("2d");
const sc=document.getElementById("sc"),sp=document.getElementById("sp"),fr=document.getElementById("fr");
const ov=document.getElementById("ov"),fs=document.getElementById("fs"),rb=document.getElementById("rb");
const G=26,CS=c.width/G,INIT=190,MIN=65;
const FR=["🍎","🍌","🍇","🍓","🍊","🍉","🍍","🍒"];
const FLOWERS=Array.from({length:18},(_,i)=>({x:((i*37)%G)+.5,y:((i*61)%G)+.5,r:2+i%3,col:i%2?"#fef08a":"#fbcfe8"}));
let sn=[],prevSn=[],d={x:1,y:0},nd={x:1,y:0},f={x:15,y:13,i:0},pt=null,parts=[];
let score=0,stepMs=INIT,last=0,over=false,raf;

function spawn(){
  const occ=new Set(sn.map(s=>s.x+","+s.y)),free=[];
  for(let x=0;x<G;x++)for(let y=0;y<G;y++)if(!occ.has(x+","+y))free.push({x,y});
  if(!free.length)return;
  const p=free[Math.floor(Math.random()*free.length)];
  let i=Math.floor(Math.random()*FR.length);
  if(i===f.i)i=(i+1)%FR.length;
  f={x:p.x,y:p.y,i};fr.textContent=FR[i];
}
function burst(gx,gy){
  const cx=(gx+.5)*CS,cy=(gy+.5)*CS;
  for(let k=0;k<14;k++){
    const a=(Math.PI*2*k)/14+Math.random()*.3,spd=1.2+Math.random()*2.5;
    parts.push({x:cx,y:cy,vx:Math.cos(a)*spd,vy:Math.sin(a)*spd,life:1,col:k%2?"#fde047":"#ffffff"});
  }
}
function hud(){sc.textContent=score;sp.textContent=(INIT/stepMs).toFixed(1)+"x";fr.textContent=FR[f.i];}
function init(){
  sn=[{x:11,y:13},{x:10,y:13},{x:9,y:13}];
  prevSn=sn.map(s=>({...s}));
  d={x:1,y:0};nd={x:1,y:0};pt=null;parts=[];score=0;stepMs=INIT;over=false;
  spawn();hud();ov.classList.remove("on");last=performance.now();
  if(raf)cancelAnimationFrame(raf);raf=requestAnimationFrame(loop);
}
function setPt(cx,cy){
  if(over)return;
  const r=c.getBoundingClientRect();
  pt={x:(cx-r.left)*(c.width/r.width),y:(cy-r.top)*(c.height/r.height)};
  steer();
}
function steer(){
  if(!pt||!sn.length)return;
  const h=sn[0],dx=pt.x-(h.x+.5)*CS,dy=pt.y-(h.y+.5)*CS;
  const cs=Math.abs(dx)>=Math.abs(dy)?[{x:dx>0?1:-1,y:0},{x:0,y:dy>0?1:-1}]:[{x:0,y:dy>0?1:-1},{x:dx>0?1:-1,y:0}];
  for(const k of cs)if(!(k.x===-d.x&&k.y===-d.y)){nd=k;break;}
}
c.addEventListener("mousemove",e=>setPt(e.clientX,e.clientY));
c.addEventListener("mousedown",e=>setPt(e.clientX,e.clientY));
c.addEventListener("touchstart",e=>{e.preventDefault();setPt(e.touches[0].clientX,e.touches[0].clientY)},{passive:false});
c.addEventListener("touchmove",e=>{e.preventDefault();setPt(e.touches[0].clientX,e.touches[0].clientY)},{passive:false});
rb.onclick=init;

function step(){
  steer();d={...nd};
  prevSn=sn.map(s=>({...s}));
  const h=sn[0],nh={x:(h.x+d.x+G)%G,y:(h.y+d.y+G)%G};
  const eat=nh.x===f.x&&nh.y===f.y;
  const body=eat?sn:sn.slice(0,-1);
  if(body.some(s=>s.x===nh.x&&s.y===nh.y)){
    over=true;fs.textContent="Placar final: "+score;ov.classList.add("on");return;
  }
  sn.unshift(nh);
  if(!eat)sn.pop();
  else prevSn.push({...prevSn[prevSn.length-1]});
  if(eat){score++;burst(nh.x,nh.y);stepMs=Math.max(MIN,stepMs-6);spawn();hud();}
}
function interpPt(i,t){
  const cur=sn[i]||sn[sn.length-1];
  const prv=prevSn[i]||cur;
  let dx=cur.x-prv.x,dy=cur.y-prv.y;
  if(Math.abs(dx)>1)dx=cur.x>prv.x?dx-G:dx+G;
  if(Math.abs(dy)>1)dy=cur.y>prv.y?dy-G:dy+G;
  return {x:(prv.x+dx*t+.5)*CS,y:(prv.y+dy*t+.5)*CS,wrap:Math.abs(cur.x-prv.x)>1||Math.abs(cur.y-prv.y)>1};
}
function draw(now){
  const t=over?1:Math.min(1,Math.max(0,(now-last)/stepMs));
  for(let y=0;y<G;y++)for(let x=0;x<G;x++){ctx.fillStyle=(x+y)%2?"#7ab42b":"#86c232";ctx.fillRect(x*CS,y*CS,CS,CS);}
  const windX=((now*.06)%(c.width+160))-80;
  const grad=ctx.createLinearGradient(windX-80,0,windX+80,0);
  grad.addColorStop(0,"rgba(255,255,255,0)");
  grad.addColorStop(.5,"rgba(255,255,255,0.11)");
  grad.addColorStop(1,"rgba(255,255,255,0)");
  ctx.fillStyle=grad;ctx.fillRect(0,0,c.width,c.height);
  FLOWERS.forEach((fl,idx)=>{
    const sway=Math.sin(now*.003+idx)*2.2;
    ctx.fillStyle=fl.col;ctx.beginPath();ctx.arc(fl.x*CS+sway,fl.y*CS,fl.r,0,7);ctx.fill();
  });
  const pulse=1+Math.sin(now*.007)*.09;
  ctx.save();ctx.shadowColor="rgba(0,0,0,.35)";ctx.shadowBlur=6;
  ctx.font=Math.floor(CS*1.38*pulse)+"px sans-serif";ctx.textAlign="center";ctx.textBaseline="middle";
  ctx.fillText(FR[f.i],(f.x+.5)*CS,(f.y+.56)*CS);ctx.restore();
  const pts=sn.map((_,i)=>interpPt(i,t));
  ctx.save();ctx.lineCap="round";ctx.lineJoin="round";
  const path=()=>{ctx.beginPath();pts.forEach((p,i)=>{if(!i||p.wrap)ctx.moveTo(p.x,p.y);else ctx.lineTo(p.x,p.y);});};
  ctx.strokeStyle="#1d4ed8";ctx.lineWidth=CS*.9;path();ctx.stroke();
  ctx.strokeStyle="#3b82f6";ctx.lineWidth=CS*.76;path();ctx.stroke();
  const h=pts[0];
  ctx.fillStyle="#2563eb";ctx.beginPath();ctx.arc(h.x,h.y,CS*.47,0,Math.PI*2);ctx.fill();
  const ex1={x:h.x+d.x*3.5-d.y*3.5,y:h.y+d.y*3.5+d.x*3.5};
  const ex2={x:h.x+d.x*3.5+d.y*3.5,y:h.y+d.y*3.5-d.x*3.5};
  ctx.fillStyle="#fff";ctx.beginPath();ctx.arc(ex1.x,ex1.y,3.6,0,7);ctx.arc(ex2.x,ex2.y,3.6,0,7);ctx.fill();
  ctx.fillStyle="#0f172a";ctx.beginPath();ctx.arc(ex1.x+d.x,ex1.y+d.y,1.8,0,7);ctx.arc(ex2.x+d.x,ex2.y+d.y,1.8,0,7);ctx.fill();
  ctx.restore();
  parts=parts.filter(p=>p.life>0);
  parts.forEach(p=>{
    p.x+=p.vx;p.y+=p.vy;p.life-=.035;
    ctx.globalAlpha=Math.max(0,p.life);ctx.fillStyle=p.col;
    ctx.beginPath();ctx.arc(p.x,p.y,3.2,0,7);ctx.fill();
  });
  ctx.globalAlpha=1;
}
function loop(now){
  if(!over&&now-last>=stepMs){step();last=now;}
  draw(now);if(!over)raf=requestAnimationFrame(loop);
}
init();
</script>
</body>
</html>"""

components.html(GAME_HTML, height=620, scrolling=False)
