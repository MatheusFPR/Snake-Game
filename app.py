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
canvas{width:100%;height:100%;display:block;cursor:crosshair;outline:none}
.joy-base{position:absolute;left:18px;bottom:18px;width:104px;height:104px;border-radius:50%;background:rgba(15,23,42,.35);border:2px solid rgba(255,255,255,.45);display:flex;align-items:center;justify-content:center;pointer-events:none;z-index:5}
.joy-knob{width:42px;height:42px;border-radius:50%;background:rgba(255,255,255,.85);box-shadow:0 3px 10px rgba(0,0,0,.3);transform:translate(0px,0px);transition:transform .04s linear}
.ov{position:absolute;inset:0;background:rgba(15,23,42,.85);display:none;flex-direction:column;align-items:center;justify-content:center;color:#fff;text-align:center;padding:20px;z-index:10}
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
<div class="wrap" id="wrap">
  <canvas id="c" width="520" height="520" tabindex="0"></canvas>
  <div class="joy-base" id="joyBase"><div class="joy-knob" id="joyKnob"></div></div>
  <div class="ov" id="ov">
    <h2>Fim de Jogo</h2>
    <div id="reason">Você colidiu!</div>
    <div class="fs" id="fs">Placar final: 0</div>
    <button id="rb" type="button">Reiniciar Jogo</button>
  </div>
</div>
<div class="hint">Analógico na tela (mobile/touch), W A S D, setas ou mouse • Shift dá sprint</div>
<script>
const c=document.getElementById("c"),ctx=c.getContext("2d");
const wrapEl=document.getElementById("wrap"),joyBase=document.getElementById("joyBase"),joyKnob=document.getElementById("joyKnob");
const sc=document.getElementById("sc"),spState=document.getElementById("spState"),fr=document.getElementById("fr");
const ov=document.getElementById("ov"),fs=document.getElementById("fs"),rb=document.getElementById("rb"),reasonEl=document.getElementById("reason");
const MAP=1200,TILE=40,BASE_SPD=125,SPRINT_MULT=1.9,TURN_SPD=8.2,FRUIT_R=16,MIN_FRUITS=26;
const MIN_LEN=36,START_LEN=85,SHRINK_RATE=26,ENEMY_COUNT=4,BASE_R=8.5,MAX_R=26,GROWTH_MULT=0.3;
const FR=["🍎","🍌","🍇","🍓","🍊","🍉","🍍","🍒"];
const E_COLS=[["#ef4444","#991b1b"],["#a855f7","#6b21a8"],["#f97316","#9a3412"],["#ec4899","#9d174d"]];
const FLOWERS=Array.from({length:64},(_,i)=>({x:((i*97)%MAP),y:((i*151)%MAP),r:2.5+i%3,col:i%2?"#fef08a":"#fbcfe8"}));
let head,angle,targetPt=null,joyAngle=null,joyActive=false,joyTouchId=null;
let inputMode="mouse",keys={},trail=[],targetLen=START_LEN;
let fruits=[],parts=[],rings=[],enemies=[],score=0,bonusSpd=0,shiftHeld=false,cam={x:0,y:0},lastT=0,over=false,raf;

function normA(a){while(a>Math.PI)a-=Math.PI*2;while(a<-Math.PI)a+=Math.PI*2;return a;}
function wrap(v){return (v%MAP+MAP)%MAP;}
function wDist(ax,ay,bx,by){
  let dx=bx-ax,dy=by-ay;
  if(dx>MAP/2)dx-=MAP;if(dx<-MAP/2)dx+=MAP;
  if(dy>MAP/2)dy-=MAP;if(dy<-MAP/2)dy+=MAP;
  return {dx,dy,d:Math.hypot(dx,dy)};
}
function playerRadius(){return Math.min(MAX_R,BASE_R+Math.max(0,targetLen-START_LEN)*0.09);}
function enemyRadius(e){return Math.min(MAX_R,BASE_R+Math.max(0,e.len-75)*0.09);}
function randomFruit(x,y,excludeIdx){
  let i=Math.floor(Math.random()*FR.length);
  if(excludeIdx!==undefined&&i===excludeIdx)i=(i+1)%FR.length;
  return {x:x!==undefined?wrap(x):60+Math.random()*(MAP-120),y:y!==undefined?wrap(y):60+Math.random()*(MAP-120),i};
}
function ensureFruits(){
  while(fruits.length<MIN_FRUITS){
    fruits.push(randomFruit(undefined,undefined,fruits.length?fruits[fruits.length-1].i:0));
  }
}
function dropFruitsFromTrail(tr,maxCount){
  const step=Math.max(1,Math.floor(tr.length/maxCount));
  let dropped=0;
  for(let i=0;i<tr.length&&dropped<maxCount;i+=step){
    const p=tr[i];
    fruits.push(randomFruit(p.x+(Math.random()-.5)*18,p.y+(Math.random()-.5)*18));
    dropped++;
  }
}
function makeEnemy(idx){
  let x,y;
  do{x=Math.random()*MAP;y=Math.random()*MAP;}while(head&&wDist(head.x,head.y,x,y).d<280);
  const a=Math.random()*Math.PI*2,tr=[];
  for(let k=0;k<=75;k+=4)tr.push({x:wrap(x-Math.cos(a)*k),y:wrap(y-Math.sin(a)*k)});
  return {
    x,y,angle:a,trail:tr,len:75,spd:95+Math.random()*24,
    col:E_COLS[idx%E_COLS.length],tactic:idx%2===0?"ambush":"flank",
    side:idx%2===0?1:-1,wTimer:0,wAngle:a
  };
}
function burst(x,y,col){
  rings.push({x:wrap(x),y:wrap(y),r:8,maxR:48,life:1,col:col||"#fde047"});
  for(let k=0;k<20;k++){
    const a=(Math.PI*2*k)/20+Math.random()*.3,spd=1.5+Math.random()*3.2;
    parts.push({x:wrap(x),y:wrap(y),vx:Math.cos(a)*spd,vy:Math.sin(a)*spd,life:1,col:k%2?"#fde047":(col||"#fff")});
  }
}
function endGame(msg){
  dropFruitsFromTrail(trail,10);
  over=true;reasonEl.textContent=msg;fs.textContent="Placar final: "+score;ov.classList.add("on");
}
function hud(){sc.textContent=score;fr.textContent=FR[fruits.length?fruits[0].i:0];}
function resetJoy(){
  joyActive=false;joyTouchId=null;joyAngle=null;
  joyKnob.style.transform="translate(0px,0px)";
}
function init(){
  head={x:MAP/2,y:MAP/2};angle=0;targetPt=null;inputMode="mouse";keys={};
  resetJoy();targetLen=START_LEN;bonusSpd=0;score=0;parts=[];rings=[];fruits=[];over=false;
  trail=[];for(let d=0;d<=targetLen;d+=3)trail.push({x:head.x-d,y:head.y});
  enemies=Array.from({length:ENEMY_COUNT},(_,i)=>makeEnemy(i));
  ensureFruits();hud();
  cam={x:head.x-c.width/2,y:head.y-c.height/2};
  ov.classList.remove("on");
  c.focus({preventScroll:true});
  lastT=performance.now();if(raf)cancelAnimationFrame(raf);raf=requestAnimationFrame(loop);
}
function setPt(cx,cy){
  if(over)return;
  c.focus({preventScroll:true});
  const r=c.getBoundingClientRect();
  targetPt={x:(cx-r.left)*(c.width/r.width),y:(cy-r.top)*(c.height/r.height)};
  inputMode="mouse";
}
function updateJoyFromClient(cx,cy){
  const bRect=joyBase.getBoundingClientRect();
  const centerX=bRect.left+bRect.width/2;
  const centerY=bRect.top+bRect.height/2;
  const maxR=bRect.width*0.36;
  let dx=cx-centerX,dy=cy-centerY;
  const dist=Math.hypot(dx,dy);
  if(dist>maxR){dx=(dx/dist)*maxR;dy=(dy/dist)*maxR;}
  joyKnob.style.transform=`translate(${dx.toFixed(1)}px,${dy.toFixed(1)}px)`;
  if(dist>6){
    joyAngle=Math.atan2(dy,dx);
    inputMode="joy";
  }
}
c.addEventListener("mousemove",e=>setPt(e.clientX,e.clientY));
c.addEventListener("mousedown",e=>setPt(e.clientX,e.clientY));
wrapEl.addEventListener("touchstart",e=>{
  if(over)return;
  e.preventDefault();
  const t=e.changedTouches[0];
  joyActive=true;joyTouchId=t.identifier;
  updateJoyFromClient(t.clientX,t.clientY);
},{passive:false});
wrapEl.addEventListener("touchmove",e=>{
  if(over||!joyActive)return;
  e.preventDefault();
  for(const t of e.changedTouches){
    if(t.identifier===joyTouchId){updateJoyFromClient(t.clientX,t.clientY);break;}
  }
},{passive:false});
wrapEl.addEventListener("touchend",e=>{
  for(const t of e.changedTouches){
    if(t.identifier===joyTouchId){resetJoy();break;}
  }
},{passive:false});
wrapEl.addEventListener("touchcancel",()=>resetJoy(),{passive:false});

window.addEventListener("keydown",e=>{
  const code=e.code||"";
  const k=(e.key||"").toLowerCase();
  if(k==="shift"||code.startsWith("Shift"))shiftHeld=true;
  const moveKeys=["w","a","s","d","arrowup","arrowdown","arrowleft","arrowright"];
  const moveCodes=["KeyW","KeyA","KeyS","KeyD","ArrowUp","ArrowDown","ArrowLeft","ArrowRight"];
  if(moveKeys.includes(k)||moveCodes.includes(code)){
    keys[k]=true;keys[code]=true;inputMode="keys";e.preventDefault();
  }
},{passive:false});
window.addEventListener("keyup",e=>{
  const code=e.code||"";
  const k=(e.key||"").toLowerCase();
  if(k==="shift"||code.startsWith("Shift"))shiftHeld=false;
  keys[k]=false;keys[code]=false;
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

function dangerScore(e,eR,candAngle,pR){
  let danger=0;
  for(const dist of [26,52,82]){
    const px=wrap(e.x+Math.cos(candAngle)*dist);
    const py=wrap(e.y+Math.sin(candAngle)*dist);
    for(let i=14;i<e.trail.length;i+=2){
      const d=wDist(px,py,e.trail[i].x,e.trail[i].y).d;
      if(d<eR*2.1)danger+=(eR*2.1-d)*3.2;
    }
    for(let i=0;i<trail.length;i+=2){
      const d=wDist(px,py,trail[i].x,trail[i].y).d;
      if(d<pR+eR*1.65)danger+=(pR+eR*1.65-d)*4.5;
    }
    for(const other of enemies){
      if(other===e)continue;
      const oR=enemyRadius(other);
      for(let i=0;i<other.trail.length;i+=3){
        const d=wDist(px,py,other.trail[i].x,other.trail[i].y).d;
        if(d<oR+eR*1.5)danger+=(oR+eR*1.5-d)*2.8;
      }
    }
  }
  return danger;
}

function chooseEnemyAngle(e,eR,pR,dt){
  const wd=wDist(e.x,e.y,head.x,head.y);
  let goalAngle=e.wAngle;
  let nearFruit=null,bestFD=210;
  for(const f of fruits){
    const fd=wDist(e.x,e.y,f.x,f.y).d;
    if(fd<bestFD){bestFD=fd;nearFruit=f;}
  }
  if(wd.d<340){
    if(eR>pR*1.25){
      const away=Math.atan2(-wd.dy,-wd.dx);
      goalAngle=normA(away+e.side*0.95);
    }else if(e.tactic==="ambush"){
      const lead=Math.min(155,wd.d*0.52);
      const ax=wrap(head.x+Math.cos(angle)*lead);
      const ay=wrap(head.y+Math.sin(angle)*lead);
      const ad=wDist(e.x,e.y,ax,ay);
      goalAngle=Math.atan2(ad.dy,ad.dx);
    }else{
      const baseA=Math.atan2(wd.dy,wd.dx);
      goalAngle=normA(baseA+e.side*(wd.d>120?0.42:0.15));
    }
  }else if(nearFruit){
    const fd=wDist(e.x,e.y,nearFruit.x,nearFruit.y);
    goalAngle=Math.atan2(fd.dy,fd.dx);
  }else{
    e.wTimer-=dt;
    if(e.wTimer<=0){e.wTimer=1.2+Math.random()*2;e.wAngle=e.angle+(Math.random()-.5)*2.0;}
    goalAngle=e.wAngle;
  }
  const offsets=[0,-0.32,0.32,-0.68,0.68,-1.1,1.1];
  let bestAng=normA(goalAngle),bestScore=Infinity;
  for(const off of offsets){
    const cand=normA(goalAngle+off);
    const turnCost=Math.abs(normA(cand-e.angle))*9;
    const scVal=dangerScore(e,eR,cand,pR)+turnCost;
    if(scVal<bestScore){bestScore=scVal;bestAng=cand;}
  }
  return bestAng;
}

function update(dt){
  if(over)return;
  const pR=playerRadius();
  const canSprint=targetLen>MIN_LEN,sprinting=shiftHeld&&canSprint;
  if(sprinting){
    targetLen=Math.max(MIN_LEN,targetLen-SHRINK_RATE*dt);
    spState.textContent="ATIVO";spState.style.color="#16a34a";
    if(Math.random()<.55&&trail.length>1){
      const tail=trail[trail.length-1];
      parts.push({x:tail.x,y:tail.y,vx:(Math.random()-.5)*1.2,vy:(Math.random()-.5)*1.2,life:.8,col:"#bae6fd"});
    }
  }else{
    spState.textContent=canSprint?"PRONTO":"CURTA";
    spState.style.color=canSprint?"#2563eb":"#ef4444";
  }
  if(inputMode==="joy"&&joyAngle!==null){
    const diff=normA(joyAngle-angle);
    angle=normA(angle+Math.sign(diff)*Math.min(Math.abs(diff),TURN_SPD*1.3*dt));
  }else if(inputMode==="keys"){
    const right=keys["d"]||keys["arrowright"]||keys["KeyD"]||keys["ArrowRight"];
    const left=keys["a"]||keys["arrowleft"]||keys["KeyA"]||keys["ArrowLeft"];
    const down=keys["s"]||keys["arrowdown"]||keys["KeyS"]||keys["ArrowDown"];
    const up=keys["w"]||keys["arrowup"]||keys["KeyW"]||keys["ArrowUp"];
    const kx=(right?1:0)-(left?1:0);
    const ky=(down?1:0)-(up?1:0);
    if(kx||ky){
      const diff=normA(Math.atan2(ky,kx)-angle);
      angle=normA(angle+Math.sign(diff)*Math.min(Math.abs(diff),TURN_SPD*1.35*dt));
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
  cam.x=head.x-c.width/2;
  cam.y=head.y-c.height/2;

  for(let fi=fruits.length-1;fi>=0;fi--){
    const f=fruits[fi];
    if(wDist(head.x,head.y,f.x,f.y).d<pR+FRUIT_R*.95){
      score++;
      targetLen+=28*(1+GROWTH_MULT);
      bonusSpd=Math.min(120,bonusSpd+4);
      burst(f.x,f.y);fruits.splice(fi,1);ensureFruits();hud();
    }
  }

  const skipPts=Math.max(14,Math.round(pR*4.2/(spd*dt||1)));
  for(let i=skipPts;i<trail.length;i++){
    if(wDist(head.x,head.y,trail[i].x,trail[i].y).d<pR*1.15){
      return endGame("A cobrinha colidiu com ela mesma!");
    }
  }

  for(let ei=0;ei<enemies.length;ei++){
    const e=enemies[ei],eR=enemyRadius(e);
    const desired=chooseEnemyAngle(e,eR,pR,dt);
    const diff=normA(desired-e.angle);
    e.angle=normA(e.angle+Math.sign(diff)*Math.min(Math.abs(diff),5.4*dt));
    e.x=wrap(e.x+Math.cos(e.angle)*e.spd*dt);
    e.y=wrap(e.y+Math.sin(e.angle)*e.spd*dt);
    e.trail.unshift({x:e.x,y:e.y});
    e.trail=trimTrail(e.trail,e.len);

    for(let fi=fruits.length-1;fi>=0;fi--){
      const f=fruits[fi];
      if(wDist(e.x,e.y,f.x,f.y).d<eR+FRUIT_R*.85){
        e.len+=22*(1+GROWTH_MULT);fruits.splice(fi,1);ensureFruits();
      }
    }
    for(let i=0;i<e.trail.length;i++){
      if(wDist(head.x,head.y,e.trail[i].x,e.trail[i].y).d<pR+eR*.85){
        return endGame("Você bateu em uma cobrinha inimiga!");
      }
    }
    for(let i=skipPts;i<trail.length;i++){
      if(wDist(e.x,e.y,trail[i].x,trail[i].y).d<eR+pR*.85){
        burst(e.x,e.y,e.col[0]);
        dropFruitsFromTrail(e.trail,8);
        score+=3;targetLen+=32*(1+GROWTH_MULT);hud();
        enemies[ei]=makeEnemy(ei);
        break;
      }
    }
  }
}
function toScreen(wx,wy){return {x:wx-cam.x,y:wy-cam.y};}
function drawSnake(tr,hx,hy,ang,colFill,colOut,r){
  if(!tr.length)return;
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
  const eyeOff=Math.max(3.2,r*.45),eyeR=Math.max(2.6,r*.36),pupR=Math.max(1.3,r*.18);
  const fx=Math.cos(ang)*eyeOff,fy=Math.sin(ang)*eyeOff,sx=-Math.sin(ang)*eyeOff,sy=Math.cos(ang)*eyeOff;
  ctx.fillStyle="#fff";ctx.beginPath();ctx.arc(hs.x+fx+sx,hs.y+fy+sy,eyeR,0,7);ctx.arc(hs.x+fx-sx,hs.y+fy-sy,eyeR,0,7);ctx.fill();
  ctx.fillStyle="#0f172a";ctx.beginPath();
  ctx.arc(hs.x+fx+sx+Math.cos(ang)*1.2,hs.y+fy+sy+Math.sin(ang)*1.2,pupR,0,7);
  ctx.arc(hs.x+fx-sx+Math.cos(ang)*1.2,hs.y+fy-sy+Math.sin(ang)*1.2,pupR,0,7);
  ctx.fill();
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
  const breeze=((now*.08)%(c.width+220))-110;
  const bGrad=ctx.createLinearGradient(breeze-110,0,breeze+110,0);
  bGrad.addColorStop(0,"rgba(255,255,255,0)");
  bGrad.addColorStop(.5,"rgba(255,255,255,.10)");
  bGrad.addColorStop(1,"rgba(255,255,255,0)");
  ctx.fillStyle=bGrad;ctx.fillRect(0,0,c.width,c.height);
  FLOWERS.forEach((fl,idx)=>{
    const sp=toScreen(fl.x,fl.y);
    if(sp.x<-20||sp.x>c.width+20||sp.y<-20||sp.y>c.height+20)return;
    ctx.fillStyle=fl.col;ctx.beginPath();ctx.arc(sp.x+Math.sin(now*.003+idx)*2.4,sp.y,fl.r,0,7);ctx.fill();
  });
  const pulse=1+Math.sin(now*.007)*.09;
  ctx.save();ctx.shadowColor="rgba(0,0,0,.35)";ctx.shadowBlur=6;
  ctx.font=Math.floor(FRUIT_R*2.15*pulse)+"px sans-serif";ctx.textAlign="center";ctx.textBaseline="middle";
  fruits.forEach(f=>{
    const fsp=toScreen(f.x,f.y);
    if(fsp.x<-40||fsp.x>c.width+40||fsp.y<-40||fsp.y>c.height+40)return;
    ctx.fillText(FR[f.i],fsp.x,fsp.y+1);
  });
  ctx.restore();
  enemies.forEach(e=>drawSnake(e.trail,e.x,e.y,e.angle,e.col[0],e.col[1],enemyRadius(e)));
  const pR=playerRadius(),sprinting=shiftHeld&&targetLen>MIN_LEN;
  drawSnake(trail,head.x,head.y,angle,sprinting?"#60a5fa":"#3b82f6","#1d4ed8",pR);
  rings=rings.filter(rg=>rg.life>0);
  rings.forEach(rg=>{
    rg.r+=(rg.maxR-rg.r)*.18;rg.life-=.045;
    const sp=toScreen(rg.x,rg.y);
    ctx.save();ctx.globalAlpha=Math.max(0,rg.life*.7);ctx.strokeStyle=rg.col;ctx.lineWidth=3;
    ctx.beginPath();ctx.arc(sp.x,sp.y,rg.r,0,Math.PI*2);ctx.stroke();ctx.restore();
  });
  parts=parts.filter(p=>p.life>0);
  parts.forEach(p=>{
    p.x=wrap(p.x+p.vx);p.y=wrap(p.y+p.vy);p.life-=.035;
    const sp=toScreen(p.x,p.y);
    ctx.globalAlpha=Math.max(0,p.life);ctx.fillStyle=p.col;ctx.beginPath();ctx.arc(sp.x,sp.y,3.2,0,7);ctx.fill();
  });
  ctx.globalAlpha=1;
  const ms=86,mx=c.width-ms-10,my=c.height-ms-10;
  ctx.fillStyle="rgba(15,23,42,.55)";ctx.fillRect(mx,my,ms,ms);
  ctx.strokeStyle="rgba(255,255,255,.4)";ctx.strokeRect(mx,my,ms,ms);
  ctx.fillStyle="#fde047";
  fruits.forEach(f=>{ctx.beginPath();ctx.arc(mx+f.x/MAP*ms,my+f.y/MAP*ms,2,0,7);ctx.fill();});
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
