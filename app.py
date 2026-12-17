import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Jogo da Cobrinha",
    page_icon="🐍",
    layout="centered",
)

st.markdown(
    """
    <style>
        .main .block-container {
            padding-top: 1.5rem;
            padding-bottom: 1.5rem;
            max-width: 680px;
        }
        .game-header {
            text-align: center;
            margin-bottom: 0.5rem;
        }
        .game-header h1 {
            margin: 0;
            font-size: 2rem;
        }
        .game-header p {
            margin: 0.25rem 0 0 0;
            color: #6b7280;
            font-size: 0.95rem;
        }
    </style>
    <div class="game-header">
        <h1>🐍 Jogo da Cobrinha</h1>
        <p>Mova o mouse ou arraste/toque na tela para guiar a cobrinha</p>
    </div>
    """,
    unsafe_allow_html=True,
)

GAME_HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<style>
  * {
    box-sizing: border-box;
    -webkit-tap-highlight-color: transparent;
  }
  body {
    margin: 0;
    padding: 8px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: transparent;
    color: #111827;
    display: flex;
    flex-direction: column;
    align-items: center;
    user-select: none;
  }
  .hud {
    width: 100%;
    max-width: 520px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #f3f4f6;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    padding: 10px 16px;
    margin-bottom: 10px;
    font-weight: 600;
    font-size: 1rem;
  }
  .hud-item span {
    color: #16a34a;
    font-size: 1.2rem;
    margin-left: 4px;
  }
  .stage-wrapper {
    position: relative;
    width: 100%;
    max-width: 520px;
    aspect-ratio: 1 / 1;
    border-radius: 16px;
    overflow: hidden;
    border: 3px solid #1f2937;
    background: #0f172a;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.14);
    touch-action: none;
  }
  canvas {
    width: 100%;
    height: 100%;
    display: block;
    cursor: crosshair;
  }
  .overlay {
    position: absolute;
    inset: 0;
    background: rgba(15, 23, 42, 0.84);
    backdrop-filter: blur(3px);
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    color: #ffffff;
    padding: 24px;
    z-index: 10;
  }
  .overlay.active {
    display: flex;
  }
  .overlay h2 {
    margin: 0 0 8px 0;
    font-size: 2rem;
    color: #f87171;
  }
  .overlay p {
    margin: 0 0 20px 0;
    font-size: 1.15rem;
    color: #e5e7eb;
  }
  .overlay .final-score {
    font-size: 1.4rem;
    font-weight: 700;
    color: #4ade80;
    margin-bottom: 22px;
  }
  .btn-restart {
    background: #22c55e;
    color: #052e16;
    border: none;
    border-radius: 10px;
    padding: 12px 24px;
    font-size: 1.05rem;
    font-weight: 700;
    cursor: pointer;
    transition: transform 0.12s ease, background 0.15s ease;
  }
  .btn-restart:hover {
    background: #4ade80;
    transform: scale(1.03);
  }
  .btn-restart:active {
    transform: scale(0.98);
  }
  .hint {
    margin-top: 8px;
    font-size: 0.82rem;
    color: #6b7280;
    text-align: center;
  }
</style>
</head>
<body>
  <div class="hud">
    <div class="hud-item">Placar:<span id="scoreValue">0</span></div>
    <div class="hud-item">Velocidade:<span id="speedValue">1.0x</span></div>
    <div class="hud-item">Fruta:<span id="fruitBadge">🍎</span></div>
  </div>

  <div class="stage-wrapper" id="stageWrapper">
    <canvas id="gameCanvas" width="520" height="520"></canvas>

    <div class="overlay" id="gameOverOverlay">
      <h2>Fim de Jogo</h2>
      <p>A cobrinha colidiu com o próprio corpo!</p>
      <div class="final-score" id="finalScoreText">Placar final: 0</div>
      <button class="btn-restart" id="restartBtn" type="button">Reiniciar Jogo</button>
    </div>
  </div>

  <div class="hint">
    Sem obstáculos • A cada fruta: +1 ponto, maior velocidade e troca de fruta
  </div>

<script>
(() => {
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");
  const scoreEl = document.getElementById("scoreValue");
  const speedEl = document.getElementById("speedValue");
  const fruitBadgeEl = document.getElementById("fruitBadge");
  const overlayEl = document.getElementById("gameOverOverlay");
  const finalScoreEl = document.getElementById("finalScoreText");
  const restartBtn = document.getElementById("restartBtn");

  // Grade sem obstáculos: 26x26 células de 20px = 520x520
  const GRID_SIZE = 26;
  const CELL_SIZE = canvas.width / GRID_SIZE;

  // Velocidade inicial baixa (ms entre passos) e aceleração progressiva
  const INITIAL_STEP_MS = 190;
  const MIN_STEP_MS = 65;
  const SPEEDUP_PER_FRUIT_MS = 6;

  const FRUITS = [
    { emoji: "🍎", color: "#ef4444" },
    { emoji: "🍌", color: "#eab308" },
    { emoji: "🍇", color: "#a855f7" },
    { emoji: "🍓", color: "#f43f5e" },
    { emoji: "🍊", color: "#f97316" },
    { emoji: "🍉", color: "#10b981" },
    { emoji: "🍍", color: "#facc15" },
    { emoji: "🍒", color: "#dc2626" },
  ];

  let snake = [];
  let dir = { x: 1, y: 0 };
  let nextDir = { x: 1, y: 0 };
  let fruit = { x: 15, y: 13, index: 0 };
  let pointerTarget = null; // Coordenadas em pixels do canvas
  let score = 0;
  let stepIntervalMs = INITIAL_STEP_MS;
  let lastStepTime = 0;
  let gameOver = false;
  let animFrameId = null;

  function pickNextFruitIndex(excludeIdx) {
    if (FRUITS.length <= 1) return 0;
    let idx = Math.floor(Math.random() * FRUITS.length);
    if (idx === excludeIdx) {
      idx = (idx + 1) % FRUITS.length;
    }
    return idx;
  }

  function spawnFruit() {
    const occupied = new Set(snake.map(seg => `${seg.x},${seg.y}`));
    const freeCells = [];
    for (let x = 0; x < GRID_SIZE; x++) {
      for (let y = 0; y < GRID_SIZE; y++) {
        const key = `${x},${y}`;
        if (!occupied.has(key)) {
          freeCells.push({ x, y });
        }
      }
    }
    if (freeCells.length === 0) return;
    const spot = freeCells[Math.floor(Math.random() * freeCells.length)];
    const nextIdx = pickNextFruitIndex(fruit.index);
    fruit = { x: spot.x, y: spot.y, index: nextIdx };
    fruitBadgeEl.textContent = FRUITS[fruit.index].emoji;
  }

  function updateHud() {
    scoreEl.textContent = String(score);
    const mult = (INITIAL_STEP_MS / stepIntervalMs).toFixed(1);
    speedEl.textContent = `${mult}x`;
    fruitBadgeEl.textContent = FRUITS[fruit.index].emoji;
  }

  function initGame() {
    const startX = Math.floor(GRID_SIZE / 2) - 2;
    const startY = Math.floor(GRID_SIZE / 2);
    snake = [
      { x: startX, y: startY },
      { x: startX - 1, y: startY },
      { x: startX - 2, y: startY },
    ];
    dir = { x: 1, y: 0 };
    nextDir = { x: 1, y: 0 };
    pointerTarget = null;
    score = 0;
    stepIntervalMs = INITIAL_STEP_MS;
    gameOver = false;
    fruit = { x: startX + 6, y: startY, index: 0 };
    spawnFruit();
    updateHud();
    overlayEl.classList.remove("active");
    lastStepTime = performance.now();
    if (animFrameId) cancelAnimationFrame(animFrameId);
    animFrameId = requestAnimationFrame(loop);
  }

  // Converte coordenadas de cliente (mouse ou touch) para coordenadas internas do canvas
  function updatePointerPosition(clientX, clientY) {
    if (gameOver) return;
    const rect = canvas.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) return;
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    const px = (clientX - rect.left) * scaleX;
    const py = (clientY - rect.top) * scaleY;
    pointerTarget = { x: px, y: py };
    steerTowardPointer();
  }

  function steerTowardPointer() {
    if (!pointerTarget || snake.length === 0) return;
    const head = snake[0];
    const headCenterX = (head.x + 0.5) * CELL_SIZE;
    const headCenterY = (head.y + 0.5) * CELL_SIZE;

    const dx = pointerTarget.x - headCenterX;
    const dy = pointerTarget.y - headCenterY;

    // Evita inversão imediata de 180 graus sobre o próprio pescoço
    const candidates = [];
    if (Math.abs(dx) >= Math.abs(dy)) {
      if (Math.abs(dx) > CELL_SIZE * 0.25) {
        candidates.push({ x: dx > 0 ? 1 : -1, y: 0 });
      }
      if (Math.abs(dy) > CELL_SIZE * 0.25) {
        candidates.push({ x: 0, y: dy > 0 ? 1 : -1 });
      }
    } else {
      if (Math.abs(dy) > CELL_SIZE * 0.25) {
        candidates.push({ x: 0, y: dy > 0 ? 1 : -1 });
      }
      if (Math.abs(dx) > CELL_SIZE * 0.25) {
        candidates.push({ x: dx > 0 ? 1 : -1, y: 0 });
      }
    }

    for (const cand of candidates) {
      const isOpposite = (cand.x === -dir.x && cand.y === -dir.y);
      if (!isOpposite) {
        nextDir = cand;
        break;
      }
    }
  }

  // Eventos de mouse
  canvas.addEventListener("mousemove", (e) => {
    updatePointerPosition(e.clientX, e.clientY);
  });
  canvas.addEventListener("mousedown", (e) => {
    updatePointerPosition(e.clientX, e.clientY);
  });

  // Eventos de touch (mobile)
  canvas.addEventListener("touchstart", (e) => {
    if (e.touches.length > 0) {
      e.preventDefault();
      updatePointerPosition(e.touches[0].clientX, e.touches[0].clientY);
    }
  }, { passive: false });

  canvas.addEventListener("touchmove", (e) => {
    if (e.touches.length > 0) {
      e.preventDefault();
      updatePointerPosition(e.touches[0].clientX, e.touches[0].clientY);
    }
  }, { passive: false });

  restartBtn.addEventListener("click", () => {
    initGame();
  });

  function step() {
    steerTowardPointer();
    dir = { ...nextDir };

    const head = snake[0];
    // Bordas abertas (wrap-around) sem obstáculos
    const newHead = {
      x: (head.x + dir.x + GRID_SIZE) % GRID_SIZE,
      y: (head.y + dir.y + GRID_SIZE) % GRID_SIZE,
    };

    const willEat = (newHead.x === fruit.x && newHead.y === fruit.y);

    // Se não vai comer, a cauda avança e libera a última célula
    const bodyToCheck = willEat ? snake : snake.slice(0, snake.length - 1);
    const hitSelf = bodyToCheck.some(seg => seg.x === newHead.x && seg.y === newHead.y);

    if (hitSelf) {
      gameOver = true;
      finalScoreEl.textContent = `Placar final: ${score}`;
      overlayEl.classList.add("active");
      return;
    }

    snake.unshift(newHead);

    if (willEat) {
      score += 1;
      stepIntervalMs = Math.max(MIN_STEP_MS, stepIntervalMs - SPEEDUP_PER_FRUIT_MS);
      spawnFruit();
      updateHud();
    } else {
      snake.pop();
    }
  }

  function draw() {
    // Fundo da arena
    ctx.fillStyle = "#0f172a";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Grade sutil
    ctx.strokeStyle = "rgba(148, 163, 184, 0.08)";
    ctx.lineWidth = 1;
    for (let i = 1; i < GRID_SIZE; i++) {
      const pos = i * CELL_SIZE;
      ctx.beginPath();
      ctx.moveTo(pos, 0);
      ctx.lineTo(pos, canvas.height);
      ctx.stroke();

      ctx.beginPath();
      ctx.moveTo(0, pos);
      ctx.lineTo(canvas.width, pos);
      ctx.stroke();
    }

    // Indicador sutil do alvo do ponteiro/touch
    if (pointerTarget && !gameOver) {
      ctx.save();
      ctx.strokeStyle = "rgba(74, 222, 128, 0.35)";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.arc(pointerTarget.x, pointerTarget.y, 10, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }

    // Fruta atual
    const currentFruit = FRUITS[fruit.index];
    ctx.font = `${Math.floor(CELL_SIZE * 0.85)}px "Apple Color Emoji", "Segoe UI Emoji", "Noto Color Emoji", sans-serif`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(
      currentFruit.emoji,
      (fruit.x + 0.5) * CELL_SIZE,
      (fruit.y + 0.54) * CELL_SIZE
    );

    // Cobrinha
    for (let i = snake.length - 1; i >= 0; i--) {
      const seg = snake[i];
      const isHead = i === 0;
      const pad = isHead ? 1.5 : 2.5;
      const radius = isHead ? 6 : 5;

      ctx.fillStyle = isHead ? "#4ade80" : (i % 2 === 0 ? "#22c55e" : "#16a34a");
      roundRect(
        ctx,
        seg.x * CELL_SIZE + pad,
        seg.y * CELL_SIZE + pad,
        CELL_SIZE - pad * 2,
        CELL_SIZE - pad * 2,
        radius
      );
      ctx.fill();

      // Olhos na cabeça indicando sentido
      if (isHead) {
        ctx.fillStyle = "#052e16";
        const cx = (seg.x + 0.5) * CELL_SIZE;
        const cy = (seg.y + 0.5) * CELL_SIZE;
        const offsetForward = CELL_SIZE * 0.18;
        const offsetSide = CELL_SIZE * 0.18;

        let eye1 = { x: cx, y: cy };
        let eye2 = { x: cx, y: cy };

        if (dir.x === 1) {
          eye1 = { x: cx + offsetForward, y: cy - offsetSide };
          eye2 = { x: cx + offsetForward, y: cy + offsetSide };
        } else if (dir.x === -1) {
          eye1 = { x: cx - offsetForward, y: cy - offsetSide };
          eye2 = { x: cx - offsetForward, y: cy + offsetSide };
        } else if (dir.y === 1) {
          eye1 = { x: cx - offsetSide, y: cy + offsetForward };
          eye2 = { x: cx + offsetSide, y: cy + offsetForward };
        } else if (dir.y === -1) {
          eye1 = { x: cx - offsetSide, y: cy - offsetForward };
          eye2 = { x: cx + offsetSide, y: cy - offsetForward };
        }

        ctx.beginPath();
        ctx.arc(eye1.x, eye1.y, 2.3, 0, Math.PI * 2);
        ctx.arc(eye2.x, eye2.y, 2.3, 0, Math.PI * 2);
        ctx.fill();
      }
    }
  }

  function roundRect(c, x, y, w, h, r) {
    c.beginPath();
    c.moveTo(x + r, y);
    c.arcTo(x + w, y, x + w, y + h, r);
    c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r);
    c.arcTo(x, y, x + w, y, r);
    c.closePath();
  }

  function loop(timestamp) {
    if (!gameOver && timestamp - lastStepTime >= stepIntervalMs) {
      step();
      lastStepTime = timestamp;
    }
    draw();
    if (!gameOver) {
      animFrameId = requestAnimationFrame(loop);
    }
  }

  initGame();
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=640, scrolling=False)
