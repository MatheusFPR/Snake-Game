import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Jogo da Cobrinha 3D", page_icon="🐍", layout="centered")
st.markdown("<h2 style='text-align:center;margin:0'>🐍 Jogo da Cobrinha 3D</h2>", unsafe_allow_html=True)

GAME_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<style>
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;padding:8px;font-family:sans-serif;display:flex;flex-direction:column;align-items:center;user-select:none}
.hud{width:100%;max-width:540px;display:flex;justify-content:space-between;align-items:center;gap:8px;background:#f3f4f6;border:1px solid #e5e7eb;border-radius:10px;padding:8px 14px;margin-bottom:8px;font-weight:700;font-size:.9rem}
.hud span{color:#16a34a;margin-left:4px}
.sprint-tag{font-size:.8rem;color:#374151}
.sprint-tag b{color:#2563eb}
.wrap{position:relative;width:100%;max-width:540px;aspect-ratio:1/1;border-radius:14px;overflow:hidden;border:4px solid #3f6212;background:#1e293b;touch-action:none}
#scene3d{width:100%;height:100%;display:block;cursor:crosshair}
.ov{position:absolute;inset:0;background:rgba(15,23,42,.82);display:none;flex-direction:column;align-items:center;justify-content:center;color:#fff;text-align:center;padding:20px;z-index:5}
.ov.on{display:flex}
.ov h2{margin:0 0 8px;color:#facc15;font-size:2rem}
.ov .fs{font-size:1.3rem;color:#4ade80;font-weight:700;margin:10px 0 18px}
button{background:#22c55e;color:#052e16;border:0;border-radius:10px;padding:12px 24px;font-size:1rem;font-weight:700;cursor:pointer}
.hint{margin-top:6px;font-size:.78rem;color:#6b7280;text-align:center}
</style>
<script src="https://unpkg.com/three@0.160.0/build/three.min.js"><\/script>
</head>
<body>
<div class="hud">
  <div>Placar:<span id="sc">0</span></div>
  <div class="sprint-tag">Sprint [Shift]: <b id="spState">PRONTO</b></div>
  <div>Fruta:<span id="fr">🍎</span></div>
</div>
<div class="wrap">
  <div id="scene3d"></div>
  <div class="ov" id="ov">
    <h2>Fim de Jogo — Modo Pac-Man!</h2>
    <div id="reason">Você colidiu!</div>
    <div class="fs" id="fs">Placar final: 0</div>
    <button id="rb" type="button">Reiniciar Jogo</button>
  </div>
</div>
<div class="hint">W A S D, setas ou mouse/touch • Shift dá sprint e diminui o tamanho • Ao morrer, vira Pac-Man</div>
<script>
const container=document.getElementById("scene3d");
const scEl=document.getElementById("sc"),spEl=document.getElementById("spState"),frEl=document.getElementById("fr");
const ovEl=document.getElementById("ov"),fsEl=document.getElementById("fs"),rbEl=document.getElementById("rb"),reasonEl=document.getElementById("reason");

const MAP=1200,BASE_SPD=125,SPRINT_MULT=1.9,TURN_SPD=7.5,FRUIT_R=18;
const MIN_LEN=36,START_LEN=85,SHRINK_RATE=26,ENEMY_COUNT=4,BASE_R=9,MAX_R=22;
const FR=[
  {emoji:"🍎",color:0xef4444},{emoji:"🍌",color:0xfacc15},{emoji:"🍇",color:0xa855f7},
  {emoji:"🍓",color:0xf43f5e},{emoji:"🍊",color:0xf97316},{emoji:"🍉",color:0x22c55e},
  {emoji:"🍍",color:0xeab308},{emoji:"🍒",color:0xdc2626}
];
const E_COLS=[0xef4444,0xa855f7,0xf97316,0xec4899];

const scene=new THREE.Scene();
scene.background=new THREE.Color(0x52821c);
const camera=new THREE.PerspectiveCamera(48,1,1,2200);
const renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setSize(540,540);
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
container.appendChild(renderer.domElement);

scene.add(new THREE.AmbientLight(0xffffff,0.72));
const dirLight=new THREE.DirectionalLight(0xfffbeb,0.95);
dirLight.position.set(240,420,260);
scene.add(dirLight);

const groundMat=new THREE.MeshLambertMaterial({color:0x7ab42b});
const groundMesh=new THREE.Mesh(new THREE.PlaneGeometry(MAP*2.2,MAP*2.2),groundMat);
groundMesh.rotation.x=-Math.PI/2;
groundMesh.position.set(MAP/2,-1,MAP/2);
scene.add(groundMesh);

const gridHelper=new THREE.GridHelper(MAP,30,0x5a8f1d,0x86c232);
gridHelper.position.set(MAP/2,0.1,MAP/2);
scene.add(gridHelper);

const borderBox=new THREE.LineSegments(
  new THREE.EdgesGeometry(new THREE.BoxGeometry(MAP,18,MAP)),
  new THREE.LineBasicMaterial({color:0xd9f99d})
);
borderBox.position.set(MAP/2,9,MAP/2);
scene.add(borderBox);

const playerGroup=new THREE.Group();
const pacmanGroup=new THREE.Group();
pacmanGroup.visible=false;
const pacJawTop=new THREE.Mesh(
  new THREE.SphereGeometry(16,24,16,0,Math.PI*2,0,Math.PI*0.42),
  new THREE.MeshStandardMaterial({color:0xfacc15,roughness:0.3,side:THREE.DoubleSide})
);
const pacJawBot=new THREE.Mesh(
  new THREE.SphereGeometry(16,24,16,0,Math.PI*2,Math.PI*0.58,Math.PI*0.42),
  new THREE.MeshStandardMaterial({color:0xfacc15,roughness:0.3,side:THREE.DoubleSide})
);
pacmanGroup.add(pacJawTop,pacJawBot);
scene.add(playerGroup,pacmanGroup);

const enemyGroups=Array.from({length:ENEMY_COUNT},()=>{
  const g=new THREE.Group();
  scene.add(g);
  return g;
});
const fruitGroup=new THREE.Group();
scene.add(fruitGroup);

let head,angle,targetPt=null,inputMode="mouse",keys={},trail=[],targetLen=START_LEN;
let fruits=[],enemies=[],score=0,bonusSpd=0,shiftHeld=false,over=false,pacTime=0,lastT=0,raf;

function normA(a){while(a>Math.PI)a-=Math.PI*2;while(a<-Math.PI)a+=Math.PI*2;return a;}
function wrap(v){return (v%MAP+MAP)%MAP;}
function wDist(ax,ay,bx,by){
  let dx=bx-ax,dy=by-ay;
  if(dx>MAP/2)dx-=MAP;if(dx<-MAP/2)dx+=MAP;
  if(dy>MAP/2)dy-=MAP;if(dy<-MAP/2)dy+=MAP;
  return {dx,dy,d:Math.hypot(dx,dy)};
}
function playerRadius(){return Math.min(MAX_R,BASE_R+Math.max(0,targetLen-START_LEN)*0.045);}
function enemyRadius(e){return Math.min(MAX_R,BASE_R+Math.max(0,e.len-75)*0.045);}

function randomFruit(x,y,excludeIdx){
  let i=Math.floor(Math.random()*FR.length);
  if(excludeIdx!==undefined&&i===excludeIdx)i=(i+1)%FR.length;
  return {x:x!==undefined?wrap(x):60+Math.random()*(MAP-120),y:y!==undefined?wrap(y):60+Math.random()*(MAP-120),i};
}
function ensureFruits(){
  while(fruits.length<16){
    fruits.push(randomFruit(undefined,undefined,fruits.length?fruits[fruits.length-1].i:0));
  }
}
function dropFruitsFromTrail(tr,maxCount){
  const step=Math.max(1,Math.floor(tr.length/maxCount));
  let dropped=0;
  for(let i=0;i<tr.length&&dropped<maxCount;i+=step){
    const p=tr[i];
    fruits.push(randomFruit(p.x+(Math.random()-.5)*22,p.y+(Math.random()-.5)*22));
    dropped++;
  }
}
function makeEnemy(idx){
  let x,y;
  do{x=Math.random()*MAP;y=Math.random()*MAP;}while(head&&wDist(head.x,head.y,x,y).d<280);
  const a=Math.random()*Math.PI*2,tr=[];
  for(let k=0;k<=75;k+=4)tr.push({x:wrap(x-Math.cos(a)*k),y:wrap(y-Math.sin(a)*k)});
  return {x,y,angle:a,trail:tr,len:75,spd:92+Math.random()*24,color:E_COLS[idx%E_COLS.length],wTimer:0,wAngle:a};
}
function hud(){
  scEl.textContent=score;
  frEl.textContent=FR[fruits.length?fruits[0].i:0].emoji;
}
function endGame(msg){
  if(over)return;
  dropFruitsFromTrail(trail,12);
  over=true;
  pacTime=0;
  playerGroup.visible=false;
  pacmanGroup.visible=true;
  pacmanGroup.position.set(head.x,14,head.y);
  reasonEl.textContent=msg;
  fsEl.textContent="Placar final: "+score;
  ovEl.classList.add("on");
}
function init(){
  head={x:MAP/2,y:MAP/2};angle=0;targetPt=null;inputMode="mouse";
  targetLen=START_LEN;bonusSpd=0;score=0;fruits=[];over=false;
  pacmanGroup.visible=false;playerGroup.visible=true;
  trail=[];for(let d=0;d<=targetLen;d+=3)trail.push({x:head.x-d,y:head.y});
  enemies=Array.from({length:ENEMY_COUNT},(_,i)=>makeEnemy(i));
  ensureFruits();hud();
  ovEl.classList.remove("on");
  lastT=performance.now();if(raf)cancelAnimationFrame(raf);raf=requestAnimationFrame(loop);
}

function setPt(cx,cy){
  if(over)return;
  const r=renderer.domElement.getBoundingClientRect();
  targetPt={x:(cx-r.left)*(540/r.width),y:(cy-r.top)*(540/r.height)};
  inputMode="mouse";
}
renderer.domElement.addEventListener("mousemove",e=>setPt(e.clientX,e.clientY));
renderer.domElement.addEventListener("mousedown",e=>setPt(e.clientX,e.clientY));
renderer.domElement.addEventListener("touchstart",e=>{e.preventDefault();setPt(e.touches[0].clientX,e.touches[0].clientY)},{passive:false});
renderer.domElement.addEventListener("touchmove",e=>{e.preventDefault();setPt(e.touches[0].clientX,e.touches[0].clientY)},{passive:false});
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
rbEl.onclick=init;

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
  if(over){
    pacTime+=dt*9;
    const chomp=Math.abs(Math.sin(pacTime))*0.36;
    pacJawTop.rotation.z=chomp;
    pacJawBot.rotation.z=-chomp;
    pacmanGroup.rotation.y=-angle;
    return;
  }
  const pR=playerRadius();
  const canSprint=targetLen>MIN_LEN,sprinting=shiftHeld&&canSprint;
  if(sprinting){
    targetLen=Math.max(MIN_LEN,targetLen-SHRINK_RATE*dt);
    spEl.textContent="ATIVO";spEl.style.color="#16a34a";
  }else{
    spEl.textContent=canSprint?"PRONTO":"CURTA";
    spEl.style.color=canSprint?"#2563eb":"#ef4444";
  }
  if(inputMode==="keys"){
    let kx=(keys["d"]||keys["arrowright"]?1:0)-(keys["a"]||keys["arrowleft"]?1:0);
    let ky=(keys["s"]||keys["arrowdown"]?1:0)-(keys["w"]||keys["arrowup"]?1:0);
    if(kx||ky){
      const diff=normA(Math.atan2(ky,kx)-angle);
      angle=normA(angle+Math.sign(diff)*Math.min(Math.abs(diff),TURN_SPD*1.2*dt));
    }
  }else if(targetPt){
    const dx=targetPt.x-270,dy=targetPt.y-270;
    if(Math.hypot(dx,dy)>8){
      const diff=normA(Math.atan2(dy,dx)-angle);
      angle=normA(angle+Math.sign(diff)*Math.min(Math.abs(diff),TURN_SPD*dt));
    }
  }
  const spd=(BASE_SPD+bonusSpd)*(sprinting?SPRINT_MULT:1);
  head.x=wrap(head.x+Math.cos(angle)*spd*dt);
  head.y=wrap(head.y+Math.sin(angle)*spd*dt);
  trail.unshift({x:head.x,y:head.y});
  trail=trimTrail(trail,targetLen);

  for(let fi=fruits.length-1;fi>=0;fi--){
    const f=fruits[fi];
    if(wDist(head.x,head.y,f.x,f.y).d<pR+FRUIT_R){
      score++;targetLen+=18;bonusSpd=Math.min(120,bonusSpd+4);
      fruits.splice(fi,1);ensureFruits();hud();
    }
  }
  const skipPts=Math.max(14,Math.round(pR*4.2/(spd*dt||1)));
  for(let i=skipPts;i<trail.length;i++){
    if(wDist(head.x,head.y,trail[i].x,trail[i].y).d<pR*1.15){
      return endGame("A cobrinha colidiu com ela mesma!");
    }
  }
  for(let ei=0;ei<enemies.length;ei++){
    const e=enemies[ei],eR=enemyRadius(e),wd=wDist(e.x,e.y,head.x,head.y);
    let desired=e.wAngle;
    if(wd.d<300){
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

    for(let fi=fruits.length-1;fi>=0;fi--){
      const f=fruits[fi];
      if(wDist(e.x,e.y,f.x,f.y).d<eR+FRUIT_R*.9){
        e.len+=14;fruits.splice(fi,1);ensureFruits();
      }
    }
    for(let i=0;i<e.trail.length;i++){
      if(wDist(head.x,head.y,e.trail[i].x,e.trail[i].y).d<pR+eR*.85){
        return endGame("Você bateu em uma cobrinha inimiga!");
      }
    }
    for(let i=skipPts;i<trail.length;i++){
      if(wDist(e.x,e.y,trail[i].x,trail[i].y).d<eR+pR*.85){
        dropFruitsFromTrail(e.trail,8);
        score+=3;targetLen+=24;hud();
        enemies[ei]=makeEnemy(ei);
        break;
      }
    }
  }
}

function clearGroup(g){
  while(g.children.length>0){
    const m=g.children[0];
    g.remove(m);
    if(m.geometry)m.geometry.dispose();
    if(m.material)m.material.dispose();
  }
}
function rebuildSnakeMesh(g,tr,hx,hy,r,colorHex){
  clearGroup(g);
  const mat=new THREE.MeshStandardMaterial({color:colorHex,roughness:0.4});
  const step=Math.max(1,Math.floor(tr.length/28));
  for(let i=0;i<tr.length;i+=step){
    const p=tr[i];
    const scale=1-(i/(tr.length+1))*0.35;
    const seg=new THREE.Mesh(new THREE.SphereGeometry(r*scale,12,10),mat);
    seg.position.set(p.x,r*scale,p.y);
    g.add(seg);
  }
  const hMesh=new THREE.Mesh(new THREE.SphereGeometry(r*1.12,16,12),mat);
  hMesh.position.set(hx,r*1.12,hy);
  g.add(hMesh);
}
function syncVisuals(now){
  clearGroup(fruitGroup);
  const pulse=1+Math.sin(now*.007)*.12;
  fruits.forEach(f=>{
    const mesh=new THREE.Mesh(
      new THREE.SphereGeometry(FRUIT_R*pulse,14,12),
      new THREE.MeshStandardMaterial({color:FR[f.i].color,roughness:0.35})
    );
    mesh.position.set(f.x,FRUIT_R*pulse,f.y);
    fruitGroup.add(mesh);
  });
  enemies.forEach((e,idx)=>rebuildSnakeMesh(enemyGroups[idx],e.trail,e.x,e.y,enemyRadius(e),e.color));
  if(!over){
    const sprinting=shiftHeld&&targetLen>MIN_LEN;
    rebuildSnakeMesh(playerGroup,trail,head.x,head.y,playerRadius(),sprinting?0x60a5fa:0x2563eb);
  }
  camera.position.set(head.x,290,head.y+250);
  camera.lookAt(head.x,0,head.y);
}
function loop(now){
  const dt=Math.min(.05,(now-lastT)/1000||0);
  lastT=now;
  update(dt);
  syncVisuals(now);
  renderer.render(scene,camera);
  raf=requestAnimationFrame(loop);
}
init();
<\/script>
</body>
</html>"""

components.html(GAME_HTML, height=650, scrolling=False)
