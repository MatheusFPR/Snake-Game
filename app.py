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
    border: 4px solid #3f6212;
    background: #4d7c0f;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.18);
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
    background: rgba(15, 23, 42, 0.82);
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
    { emoji: "🍎" },
    { emoji: "🍌" },
    { emoji: "🍇" },
    { emoji: "🍓" },
    { emoji: "🍊" },
    { emoji: "🍉" },
    { emoji: "🍍" },
    { emoji: "🍒" },
  ];

  let snake = [];
  let dir = { x: 1, y: 0 };
  let nextDir = { x: 1, y: 0 };
  let fruit = { x: 15, y: 13, index: 0 };
  let pointerTarget = null;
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
    
