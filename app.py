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
.hud{width:100%;max-width:500px;display:flex;justify-content:space-between;align-items:center;gap:8px;background:#f3f4f6;border:1px solid #e5e7eb;border-radius:10px;padding:8px 14px;margin-bottom:8px;font-weight:700;font-size:.95rem}
.hud span{color:#16a34a;margin-left:4px}
.sprint-tag{font-size:.82rem;color:#374151}
.sprint-tag b{color:#2563eb}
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
  <div class="sprint-tag">Sprint [Shift]: <b id="spState">PRONTO</b></div>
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
const sc=document.getElementById("sc"),spState=document.getElementById("spState"),fr=document.getElementById("fr");
const ov=document.getElementById("ov"),fs=document.getElementById("fs"),rb=document.getElementById("rb");
const G=26,CS=c.width/G,BASE_SPD=115,SPRINT_MULT=1.95,TURN_SPD=7.5,BODY_R=9.5,FRUIT_R=16;
const MIN_LEN=36,START_LEN=80,SHRINK_RATE=26;
const FR=["🍎","🍌","🍇","🍓","🍊","🍉","🍍","🍒"];
const FLOWERS=Array.from({length:18},(_,i)=>({x:((i*37)%G)+.5,y:((i*61)%G)+.5,r:2+i%3,col:i%2?"#fef08a":"#fbcfe8"}));
let head={x:180,y:260},angle=0,targetPt=null,trail=[],targetLen=START_LEN;
let fruit={x:360,y:260,i:0},parts=[],score=0,bonusSpd=0,shiftHeld=false;
let lastT=0,over=false,raf;

function normA(a){while(a>Math.PI)a-=Math.PI*2;while(a<-Math.PI)a+=Math.PI*2;return a;}
function spawnFruit(){
  let i=Math.floor(Math.random()*FR.length);
  if(i===fruit.i)i=(i+1)%FR.length;
  fruit={x:44+Math.random()*(c.width-88),y:44+Math.random()*(c.height-88),i};
  fr.textContent=FR[i];
}
function burst(x,y){
  for(let k=0;k<16;k++){
    const a=(Math.PI*2*k)/16+Math.random()*.3,spd=1.4+Math.random()*2.8;
    parts.push({x,y,vx:Math.cos(a)*spd,vy:Math.sin(a)*spd,life:1,col:k%2?"#fde047":"#ffffff"});
  }
}
function hud(){sc.textContent=score;fr.textContent=FR[fruit.i];}
function init(){
  head={x:180,y:260};angle=0;targetPt=null;targetLen=START_LEN;bonusSpd=0;score=0;parts=[];over=false;
  trail=[];for(let d=0;d<=targetLen;d+=3)trail.push({x:head.x-d,y:head.y});
  spawnFruit();hud();ov.classList.remove("on");
  lastT=performance.now();if(raf)cancelAnimationFrame(raf);raf=requestAnimationFrame(loop);
}
function setPt(cx,cy){
  if(over)return;
  const r=c.getBoundingClientRect();
  targetPt={x:(cx-r.left)*(c.width/r.width),y:(cy-r.top)*(c.height/r.height)};
}
c.addEventListener("mousemove",e=>setPt(e.clientX,e.clientY));
c.addEventListener("mousedown",e=>setPt(e.clientX,e.clientY));
c.addEventListener("touchstart",e=>{e.preventDefault();setPt(e.touches[0].clientX,e.touches[0].clientY)},{passive:false});
c.addEventListener("touchmove",e=>{e.preventDefault();setPt(e.touches[0].clientX,e.touches[0].clientY)},{passive:false});
window.addEventListener("keydown",e=>{if(e.key==="Shift")shiftHeld=true;});
window.addEventListener("keyup",e=>{if(e.key==="Shift")shiftHeld=false;});
rb.onclick=init;

function update(dt){
  if(over)return;
  const canSprint=targetLen>MIN_LEN;
  const sprinting=shiftHeld&&canSprint;
  if(sprinting){
    targetLen=Math.max(MIN_LEN,targetLen-SHRINK_RATE*dt);
    spState.textContent="ATIVO";spState.style.color="#16a34a";
    if(Math.random()<.4&&trail.length>1){
      const tail=trail[trail.length-1];
      parts.push({x:tail.x,y:tail.y,vx:(Math.random()-.5)*.8,vy:(Math.random()-.5)*.8,life:.7,col:"#93c5fd"});
    }
  }else{
    spState.textContent=canSprint?"PRONTO":"CURTA";
    spState.style.color=canSprint?"#2563eb":"#ef4444";
  }
  if(targetPt){
    const desired=Math.atan2(targetPt.y-head.y,targetPt.x-head.x);
    const diff=normA(desired-angle);
    angle=normA(angle+Math.sign(diff)*Math.min(Math.abs(diff),TURN_SPD*dt));
  }
  const spd=(BASE_SPD+bonusSpd)*(sprinting?SPRINT_MULT:1);
  head.x=(head.x+Math.cos(angle)*spd*dt+c.width)%c.width;
  head.y=(head.y+Math.sin(angle)*spd*dt+c.height)%c.height;
  trail.unshift({x:head.x,y:head.y});
  let acc=0,kept=[trail[0]];
  for(let i=1;i<trail.length;i++){
    const dx=trail[i].x-trail[i-1].x,dy=trail[i].y-trail[i-1].y;
    const dist=Math.hypot(dx,dy);
    if(dist>c.width*.5){kept.push(trail[i]);continue;}
    acc+=dist;kept.push(trail[i]);
    if(acc>=targetLen)break;
  }
  trail=kept;
  const skipPts=Math.max(12,Math.round(BODY_R*3.4/(spd*dt||1)));
  for(let i=skipPts;i<trail.length;i++){
    const dx=head.x-trail[i].x,dy=head.y-trail[i].y;
    if(Math.hypot(dx,dy)<BODY_R*1.25){
      over=true;fs.textContent="Placar final: "+score;ov.classList.add("on");return;
    }
  }
  if(Math.hypot(head.x-fruit.x,head.y-fruit.y)<BODY_R+FRUIT_R*.85){
    score++;targetLen+=18;bonusSpd=Math.min(130,bonusSpd+5);
    burst(fruit.x,fruit.y);spawnFruit();hud();
  }
}
function draw(now){
  for(let y=0;y<G;y++)for(let x=0;x<G;x++){ctx.fillStyle=(x+y)%2?"#7ab42b":"#86c232";ctx.fillRect(x*CS,y*CS,CS,CS);}
  const windX=((now*.06)%(c.width+160))-80;
  const grad=ctx.createLinearGradient(windX-80,0,windX+80,0);
  grad.addColorStop(0,"rgba(255,255,255,0)");grad.addColorStop(.5,"rgba(255,255,255,.11)");grad.addColorStop(1,"rgba(255,255,255,0)");
  ctx.fillStyle=grad;ctx.fillRect(0,0,c.width,c.height);
  FLOWERS.forEach((fl,idx)=>{
    const sway=Math.sin(now*.003+idx)*2.2;
    ctx.fillStyle=fl.col;ctx.beginPath();ctx.arc(fl.x*CS+sway,fl.y*CS,fl.r,0,7);ctx.fill();
  });
  const pulse=1+Math.sin(now*.007)*.09;
  ctx.save();ctx.shadowColor="rgba(0,0,0,.35)";ctx.shadowBlur=6;
  ctx.font=Math.floor(FRUIT_R*2.15*pulse)+"px sans-serif";ctx.textAlign="center";ctx.textBaseline="middle";
  ctx.fillText(FR[fruit.i],fruit.x,fruit.y+1);ctx.restore();
  ctx.save();ctx.lineCap="round";ctx.lineJoin="round";
  const path=()=>{ctx.beginPath();trail.forEach((p,i)=>{
    if(!i)return ctx.moveTo(p.x,p.y);
    const pv=trail[i-1];
    if(Math.abs(p.x-pv.x)>c.width*.5||Math.abs(p.y-pv.y)>c.height*.5)ctx.moveTo(p.x,p.y);
    else ctx.lineTo(p.x,p.y);
  });};
  const sprinting=shiftHeld&&targetLen>MIN_LEN;
  ctx.strokeStyle="#1d4ed8";ctx.lineWidth=BODY_R*2.2;path();ctx.stroke();
  ctx.strokeStyle=sprinting?"#60a5fa":"#3b82f6";ctx.lineWidth=BODY_R*1.85;path();ctx.stroke();
  ctx.fillStyle="#2563eb";ctx.beginPath();ctx.arc(head.x,head.y,BODY_R*1.08,0,Math.PI*2);ctx.fill();
  const fx=Math.cos(angle)*4.2,fy=Math.sin(angle)*4.2,sx=-Math.sin(angle)*4.2,sy=Math.cos(angle)*4.2;
  const e1={x:head.x+fx+sx,y:head.y+fy+sy},e2={x:head.x+fx-sx,y:head.y+fy-sy};
  ctx.fillStyle="#fff";ctx.beginPath();ctx.arc(e1.x,e1.y,3.6,0,7);ctx.arc(e2.x,e2.y,3.6,0,7);ctx.fill();
  ctx.fillStyle="#0f172a";ctx.beginPath();ctx.arc(e1.x+Math.cos(angle)*1.2,e1.y+Math.sin(angle)*1.2,1.8,0,7);ctx.arc(e2.x+Math.cos(angle)*1.2,e2.y+Math.sin(angle)*1.2,1.8,0,7);ctx.fill();
  ctx.restore();
  parts=parts.filter(p=>p.life>0);
  parts.forEach(p=>{p.x+=p.vx;p.y+=p.vy;p.life-=.035;ctx.globalAlpha=Math.max(0,p.life);ctx.fillStyle=p.col;ctx.beginPath();ctx.arc(p.x,p.y,3.2,0,7);ctx.fill();});
  ctx.globalAlpha=1;
}
function loop(now){
  const dt=Math.min(.05,(now-lastT)/1000||0);
  lastT=now;update(dt);draw(now);
  if(!over)raf=requestAnimationFrame(loop);
}
init();
</script>
</body>
</html>"""

components.html(GAME_HTML, height=620, scrolling=False)
