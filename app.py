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
.hud{width:100%;max-width:520px;display:flex;justify-content:space-between;align-items:center;gap:8px;background:#f3f4f6;border:1px solid #e5e7eb;border-radius:10px;padding:8px 14px;margin-bottom:8px;font-weight:700;font-size:.9rem}
.hud span{color:#16a34a;margin-left:4px}
.sprint-tag{font-size:.8rem;color:#374151}
.sprint-tag b{color:#2563eb}
.wrap{position:relative;width:100%;max-width:520px;aspect-ratio:1/1;border-radius:14px;overflow:hidden;border:4px solid #3f6212;touch-action:none}
canvas{width:100%;height:100%;display:block;cursor:crosshair}
.ov{position:absolute;inset:0;background:rgba(15,23,42,.85);display:none;flex-direction:column;align-items:center;justify-content:center;color:#fff;text-align:center;padding:20px}
.ov.on{display:flex}
.ov h2{margin:0 0 8px;color:#f87171;font-size:2rem}
.ov .fs{font-size:1.3rem;color:#4ade80;font-weight:700;margin:10px 0 18px}
button{background:#22c55e;color:#052e16;border:0;border-radius:10px;padding:12px 24px;font-size:1rem;font-weight:700;cursor:pointer}
.hint{margin-top:6px;font-size:.78rem;color:#6b7280;text-align:center}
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
    <div id="reason">Você colidiu!</div>
    <div class="fs" id="fs">Placar final: 0</div>
    <button id="rb" type="button">Reiniciar Jogo</button>
  </div>
</div>
<div class="hint">Use W A S D, setas ou mouse/touch • Segure Shift para dar sprint (diminui o tamanho)</div>
<script>
const c=document.getElementById("c"),ctx=c.getContext("2d");
const sc=document.getElementById("sc"),spState=document.getElementById("spState"),fr=document.getElementById("fr");
const ov=document.getElementById("ov"),fs=document.getElementById("fs"),rb=document.getElementById("rb"),reasonEl=document.getElementById("reason");
const MAP=1000,TILE=40,BASE_SPD=125,SPRINT_MULT=1.9,TURN_SPD=7.5,BODY_R=9.5,FRUIT_R=16;
const MIN_LEN=36,START_LEN=85,SHRINK_RATE=26,ENEMY_COUNT=4;
const FR=["🍎","🍌","🍇","🍓","🍊","🍉","🍍","🍒"];
const E_COLS=[["#ef4444","#991b1b"],["#a855f7","#6b21a8"],["#f97316","#9a3412"],["#ec4899","#9d174d"]];
const FLOWERS=Array.from({length:48},(_,i)=>({x:((i*83)%MAP),y:((i*137)%MAP),r:2.5+i%3,col:i%2?"#fef08a":"#fbcfe8"}));
let head,angle,targetPt=null,inputMode="mouse",keys={},trail=[],targetLen=START_LEN;
let fruit={x:600,y:500,i:0},enemies=[],parts=[],score=0,bonusSpd=0,shiftHeld=false;
let cam={x:240,y:240},lastT=0,over=false,raf;

function normA(a){while(a>Math.PI)a-=Math.PI*2;while(a<-Math.PI)a+=Math.PI*2;return a;}
function wrap(v){return (v%MAP+MAP)%MAP;}
function wDist(ax,ay,bx,by){
  let dx=bx-ax,dy=by-ay;
  if(dx>MAP/2)dx-=MAP;if(dx<-MAP/2)dx+=MAP;
  if(dy>MAP/2)dy-=MAP;if(dy<-MAP/2)dy+=MAP;
  return {dx,dy,d:Math.hypot(dx,dy)};
}
function spawnFruit(){
  let i=Math.floor(Math.random()*FR.length);
  if(i===fruit.i)i=(i+1)%FR.length;
  fruit={x:60+Math.random()*(MAP-120),y:60+Math.random()*(MAP-120),i};
  fr.textContent=FR[i];
}
function makeEnemy(idx){
  let x,y;
  do{x=Math.random()*MAP;y=Math.random()*MAP;}while(head&&wDist(head.x,head.y,x,y).d<240);
  const a=Math.random()*Math.PI*2,tr=[];
  for(let k=0;k<=75;k+=4)tr.push({x:wrap(x-Math.cos(a)*k),y:wrap(y-Math.sin(a)*k)});
  return {x,y,angle:a,trail:tr,len:75,spd:92+Math.random()*24,col:E_COLS[idx%E_COLS.length],wTimer:0,wAngle:a};
}
function burst(x,y,col){
  for(let k=0;k<16;k++){
    const a=(Math.PI*2*k)/16+Math.random()*.3,spd=1.4+Math.random()*2.8;
    parts.push({x,y,vx:Math.cos(a)*spd,vy:Math.sin(a)*spd,life:1,col:k%2?"#fde047":(col||"#fff")});
  }
}
function endGame(msg){
  over=true;reasonEl.textContent=msg;fs.textContent="Placar final: "+score;ov.classList.add("on");
}
function hud(){sc.textContent=score;fr.textContent=FR[fruit.i];}
function init(){
  head={x:MAP/2,y:MAP/2};angle=0;targetPt=null;inputMode="mouse";targetLen=START_LEN;bonusSpd=0;score=0;parts=[];over=false;
  trail=[];for(let d=0;d<=targetLen;d+=3)trail.push({x:head.x-d,y:head.y});
  enemies=Array.from({length:ENEMY_COUNT},(_,i)=>makeEnemy(i));
  cam={x:head.x-c.width/2,y:head.y-c.height/2};
  spawnFruit();hud();ov.classList.remove("on");
  lastT=performance.now();if(raf)cancelAnimationFrame(raf);raf=requestAnimationFrame(loop);
}
function setPt(cx,cy){
  if(over)return;
  const r=c.getBoundingClientRect();
  targetPt={x:(cx-r.left)*(c.width/r.width),y:(cy-r.top)*(c.height/r.height)};
  inputMode="mouse";
}
c.addEventListener("mousemove",e=>setPt(e.clientX,e.clientY));
c.addEventListener("mousedown",e=>setPt(e.clientX,e.clientY));
c.addEventListener("touchstart",e=>{e.preventDefault();setPt(e.touches[0].clientX,e.touches[0].clientY)},{passive:false});
c.addEventListener("touchmove",e=>{e.preventDefault();setPt(e.touches[0].clientX,e.touches[0].clientY)},{passive:false});
window.addEventListener("keydown",e=>{
  const k=e.key.toLowerCase();
  if(k==="shift")shiftHeld=true;
  if(["w","a","s","d","arrowup","arrowdown","arrowleft","arrowright"].includes(k)){
    keys[k]=true;inputMode="keys";e.preventDefault();
  }
});
window.addEventListener("keyup",e=>{
  const k=e.key.toLowerCase();
  if(k==="shift")shiftHeld=false;
  keys[k]=false;
});
rb.onclick=init;

function trimTrail(tr,maxLen){
  let acc=0,kept=[tr[0]];
  for(let i=1;i<tr.length;i++){
    const dx=Math.abs(tr[i].x-tr[i-1].x),dy=Math.abs(tr[i].y-tr[i-1].y);
    const dist=Math.hypot(dx,dy);
    if(dist>MAP*.4){kept.push(tr[i]);continue;}
    acc+=dist;kept.push(tr[i]);
    if(acc>=maxLen)break;
  }
  return kept;
}
function update(dt){
  if(over)return;
  const canSprint=targetLen>MIN_LEN,sprinting=shiftHeld&&canSprint;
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
  if(inputMode==="keys"){
    let kx=(keys["d"]||keys["arrowright"]?1:0)-(keys["a"]||keys["arrowleft"]?1:0);
    let ky=(keys["s"]||keys["arrowdown"]?1:0)-(keys["w"]||keys["arrowup"]?1:0);
    if(kx||ky){
      const diff=normA(Math.atan2(ky,kx)-angle);
      angle=normA(angle+Math.sign(diff)*Math.min(Math.abs(diff),TURN_SPD*1.2*dt));
    }
  }else if(targetPt){
    const wx=cam.x+targetPt.x,wy=cam.y+targetPt.y;
    const diff=normA(Math.atan2(wy-head.y,wx-head.x)-angle);
    angle=normA(angle+Math.sign(diff)*Math.min(Math.abs(diff),TURN_SPD*dt));
  }
  const spd=(BASE_SPD+bonusSpd)*(sprinting?SPRINT_MULT:1);
  head.x=wrap(head.x+Math.cos(angle)*spd*dt);
  head.y=wrap(head.y+Math.sin(angle)*spd*dt);
  trail.unshift({x:head.x,y:head.y});
  trail=trimTrail(trail,targetLen);
  cam.x=head.x-c.width/2;cam.y=head.y-c.height/2;

  const skipPts=Math.max(12,Math.round(BODY_R*3.4/(spd*dt||1)));
  for(let i=skipPts;i<trail.length;i++){
    if(wDist(head.x,head.y,trail[i].x,trail[i].y).d<BODY_R*1.2)return endGame("A cobrinha colidiu com ela mesma!");
  }
  if(wDist(head.x,head.y,fruit.x,fruit.y).d<BODY_R+FRUIT_R*.85){
    score++;targetLen+=18;bonusSpd=Math.min(120,bonusSpd+4);
    burst(fruit.x,fruit.y);spawnFruit();hud();
  }
  for(let ei=0;ei<enemies.length;ei++){
    const e=enemies[ei],wd=wDist(e.x,e.y,head.x,head.y);
    let desired=e.wAngle;
    if(wd.d<280){
      desired=Math.atan2(wd.dy,wd.dx);
    }else{
      e.wTimer-=dt;
      if(e.wTimer<=0){e.wTimer=1.2+Math.random()*2;e.wAngle=e.angle+(Math.random()-.5)*2.2;}
      desired=e.wAngle;
    }
    const diff=normA(desired-e.angle);
    e.angle=normA(e.angle+Math.sign(diff)*Math.min(Math.abs(diff),4.5*dt));
    e.x=wrap(e.x+Math.cos(e.angle)*e.spd*dt);
    e.y=wrap(e.y+Math.sin(e.angle)*e.spd*dt);
    e.trail.unshift({x:e.x,y:e.y});
    e.trail=trimTrail(e.trail,e.len);
    for(let i=0;i<e.trail.length;i++){
      if(wDist(head.x,head.y,e.trail[i].x,e.trail[i].y).d<BODY_R*1.5)return endGame("Você bateu em uma cobrinha inimiga!");
    }
    for(let i=skipPts;i<trail.length;i++){
      if(wDist(e.x,e.y,trail[i].x,trail[i].y).d<BODY_R*1.5){
        burst(e.x,e.y,e.col[0]);score+=3;targetLen+=24;hud();
        enemies[ei]=makeEnemy(ei);break;
      }
    }
  }
}
function toScreen(wx,wy){
  let sx=wx-cam.x,sy=wy-cam.y;
  if(sx<-MAP/2)sx+=MAP;if(sx>MAP/2)sx-=MAP;
  if(sy<-MAP/2)sy+=MAP;if(sy>MAP/2)sy-=MAP;
  return {x:sx,y:sy};
}
function drawSnake(tr,hx,hy,ang,colFill,colOut,r){
  ctx.save();ctx.lineCap="round";ctx.lineJoin="round";
  const path=()=>{ctx.beginPath();tr.forEach((p,i)=>{
    const sp=toScreen(p.x,p.y);
    if(!i)return ctx.moveTo(sp.x,sp.y);
    const pv=tr[i-1];
    if(Math.abs(p.x-pv.x)>MAP*.4||Math.abs(p.y-pv.y)>MAP*.4)ctx.moveTo(sp.x,sp.y);
    else ctx.lineTo(sp.x,sp.y);
  });};
  ctx.strokeStyle=colOut;ctx.lineWidth=r*2.2;path();ctx.stroke();
  ctx.strokeStyle=colFill;ctx.lineWidth=r*1.85;path();ctx.stroke();
  const hs=toScreen(hx,hy);
  ctx.fillStyle=colOut;ctx.beginPath();ctx.arc(hs.x,hs.y,r*1.08,0,Math.PI*2);ctx.fill();
  const fx=Math.cos(ang)*4,fy=Math.sin(ang)*4,sx=-Math.sin(ang)*4,sy=Math.cos(ang)*4;
  ctx.fillStyle="#fff";ctx.beginPath();ctx.arc(hs.x+fx+sx,hs.y+fy+sy,3.4,0,7);ctx.arc(hs.x+fx-sx,hs.y+fy-sy,3.4,0,7);ctx.fill();
  ctx.fillStyle="#0f172a";ctx.beginPath();ctx.arc(hs.x+fx+sx+Math.cos(ang),hs.y+fy+sy+Math.sin(ang),1.7,0,7);ctx.arc(hs.x+fx-sx+Math.cos(ang),hs.y+fy-sy+Math.sin(ang),1.7,0,7);ctx.fill();
  ctx.restore();
}
function draw(now){
  const startX=Math.floor(cam.x/TILE)*TILE,startY=Math.floor(cam.y/TILE)*TILE;
  for(let y=startY;y<cam.y+c.height+TILE;y+=TILE){
    for(let x=startX;x<cam.x+c.width+TILE;x+=TILE){
      const gx=Math.floor(x/TILE),gy=Math.floor(y/TILE);
      ctx.fillStyle=((gx+gy)&1)?"#7ab42b":"#86c232";
      ctx.fillRect(x-cam.x,y-cam.y,TILE+1,TILE+1);
    }
  }
  FLOWERS.forEach((fl,idx)=>{
    const sp=toScreen(fl.x,fl.y);
    if(sp.x<-20||sp.x>c.width+20||sp.y<-20||sp.y>c.height+20)return;
    ctx.fillStyle=fl.col;ctx.beginPath();ctx.arc(sp.x+Math.sin(now*.003+idx)*2,sp.y,fl.r,0,7);ctx.fill();
  });
  const fsp=toScreen(fruit.x,fruit.y),pulse=1+Math.sin(now*.007)*.09;
  ctx.save();ctx.shadowColor="rgba(0,0,0,.35)";ctx.shadowBlur=6;
  ctx.font=Math.floor(FRUIT_R*2.15*pulse)+"px sans-serif";ctx.textAlign="center";ctx.textBaseline="middle";
  ctx.fillText(FR[fruit.i],fsp.x,fsp.y+1);ctx.restore();
  enemies.forEach(e=>drawSnake(e.trail,e.x,e.y,e.angle,e.col[0],e.col[1],BODY_R*.95));
  const sprinting=shiftHeld&&targetLen>MIN_LEN;
  drawSnake(trail,head.x,head.y,angle,sprinting?"#60a5fa":"#3b82f6","#1d4ed8",BODY_R);
  parts=parts.filter(p=>p.life>0);
  parts.forEach(p=>{
    p.x=wrap(p.x+p.vx);p.y=wrap(p.y+p.vy);p.life-=.035;
    const sp=toScreen(p.x,p.y);
    ctx.globalAlpha=Math.max(0,p.life);ctx.fillStyle=p.col;ctx.beginPath();ctx.arc(sp.x,sp.y,3.2,0,7);ctx.fill();
  });
  ctx.globalAlpha=1;
  // Minimapa
  const ms=86,mx=c.width-ms-10,my=c.height-ms-10;
  ctx.fillStyle="rgba(15,23,42,.55)";ctx.fillRect(mx,my,ms,ms);
  ctx.strokeStyle="rgba(255,255,255,.4)";ctx.strokeRect(mx,my,ms,ms);
  ctx.fillStyle="#fde047";ctx.beginPath();ctx.arc(mx+fruit.x/MAP*ms,my+fruit.y/MAP*ms,3,0,7);ctx.fill();
  enemies.forEach(e=>{ctx.fillStyle=e.col[0];ctx.beginPath();ctx.arc(mx+e.x/MAP*ms,my+e.y/MAP*ms,2.6,0,7);ctx.fill();});
  ctx.fillStyle="#60a5fa";ctx.beginPath();ctx.arc(mx+head.x/MAP*ms,my+head.y/MAP*ms,3.2,0,7);ctx.fill();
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

components.html(GAME_HTML, height=640, scrolling=False)
