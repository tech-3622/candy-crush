const ROWS = 8;
const COLS = 8;
const TYPES = ['red', 'blue', 'green', 'yellow', 'purple', 'orange'];
const COLOR_MAP = {
  red: '#ff4d6d',
  blue: '#00d4ff',
  green: '#00ff87',
  yellow: '#ffeb3b',
  purple: '#d946ef',
  orange: '#fb923c',
  bomb: '#ffffff'
};
const SWIPE_THRESHOLD = 16;
const TARGET_SCORE = 3000;

// DOM Elements
const boardShell = document.getElementById('board-shell');
const boardEl = document.getElementById('board');
const canvas = document.getElementById('fx-canvas');
const ctx = canvas.getContext('2d');
const scoreEl = document.getElementById('score');
const movesEl = document.getElementById('moves');
const jelliesEl = document.getElementById('jellies');
const shuffleBanner = document.getElementById('shuffle-banner');

// Modals
const modalOverlay = document.getElementById('modal-overlay');
const startModal = document.getElementById('start-modal');
const winModal = document.getElementById('win-modal');
const loseModal = document.getElementById('lose-modal');
const startBtn = document.getElementById('start-btn');
const nextLvlBtn = document.getElementById('next-lvl-btn');
const retryBtn = document.getElementById('retry-btn');
const winScoreEl = document.getElementById('win-score');
const loseScoreEl = document.getElementById('lose-score');

let grid = [];
let jellyGrid = [];
let selectedTile = null;
let isLocked = false;
let score = 0;
let moves = 25;
let combo = 1;
let hintTimer = null;
let activeHints = [];

// COVERT TRIGGER STATE
let purpleHoldTimer = null;
let covertHintEl = null;
let covertTapCount = 0;
let covertTapResetTimer = null;

const sleep = (ms) => new Promise(res => setTimeout(res, ms));

function getCellSize() {
  return boardEl.clientWidth / COLS;
}

function resizeCanvas() {
  canvas.width = boardEl.clientWidth;
  canvas.height = boardEl.clientHeight;
}

/* =========================================================
   CANVAS PARTICLE ENGINE
   ========================================================= */
let particles = [];

function spawnParticles(x, y, color, count = 18) {
  for (let i = 0; i < count; i++) {
    const angle = Math.random() * Math.PI * 2;
    const speed = 2 + Math.random() * 6;
    particles.push({
      x, y,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      size: 3 + Math.random() * 5,
      alpha: 1,
      color: color || '#fff',
      decay: 0.025 + Math.random() * 0.02
    });
  }
}

function fxLoop() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  for (let i = particles.length - 1; i >= 0; i--) {
    const p = particles[i];
    p.x += p.vx;
    p.y += p.vy;
    p.vy += 0.15;
    p.size *= 0.96;
    p.alpha -= p.decay;

    if (p.alpha <= 0) {
      particles.splice(i, 1);
      continue;
    }
    ctx.save();
    ctx.globalAlpha = Math.max(0, p.alpha);
    ctx.fillStyle = p.color;
    ctx.shadowColor = p.color;
    ctx.shadowBlur = 8;
    ctx.beginPath();
    ctx.arc(p.x, p.y, Math.max(0.5, p.size), 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }
  requestAnimationFrame(fxLoop);
}
requestAnimationFrame(fxLoop);

function triggerScreenShake() {
  boardShell.classList.remove('shake');
  void boardShell.offsetWidth;
  boardShell.classList.add('shake');
}

function triggerFloatWord(r, c, text) {
  const size = getCellSize();
  const el = document.createElement('div');
  el.className = 'float-text';
  el.textContent = text;
  el.style.left = `${(c + 0.5) * size}px`;
  el.style.top = `${(r + 0.5) * size}px`;
  boardEl.appendChild(el);
  setTimeout(() => el.remove(), 800);
}

/* =========================================================
   INITIALIZATION
   ========================================================= */
function initGame() {
  resizeCanvas();
  grid = [];
  jellyGrid = [];
  boardEl.innerHTML = '';
  score = 0;
  moves = 25;
  combo = 1;
  selectedTile = null;
  isLocked = false;
  clearHint();
  removeCovertHint();

  // Create Jellies (Central 6x6)
  for (let r = 0; r < ROWS; r++) {
    jellyGrid[r] = [];
    for (let c = 0; c < COLS; c++) {
      const hasJelly = (r >= 1 && r <= 6 && c >= 1 && c <= 6);
      if (hasJelly) {
        const jellyEl = document.createElement('div');
        jellyEl.className = 'jelly-tile';
        positionElement(jellyEl, r, c);
        boardEl.appendChild(jellyEl);
        jellyGrid[r][c] = { element: jellyEl };
      } else {
        jellyGrid[r][c] = null;
      }
    }
  }

  // Populate Candies
  for (let r = 0; r < ROWS; r++) {
    grid[r] = [];
    for (let c = 0; c < COLS; c++) {
      let type;
      do {
        type = TYPES[Math.floor(Math.random() * TYPES.length)];
      } while (
        (r >= 2 && grid[r - 1][c].type === type && grid[r - 2][c].type === type) ||
        (c >= 2 && grid[r][c - 1].type === type && grid[r][c - 2].type === type)
      );

      const candy = createCandyElement(r, c, type, 'none');
      grid[r][c] = { type, special: 'none', element: candy };
      boardEl.appendChild(candy);
    }
  }

  updateHUD();
  ensureValidMovesExist();
  resetHintTimer();
}

function createCandyElement(r, c, type, special = 'none') {
  const el = document.createElement('div');
  el.className = 'candy';
  el.dataset.type = type;
  if (special !== 'none') el.classList.add(special);
  positionElement(el, r, c);
  return el;
}

function positionElement(el, r, c) {
  const size = getCellSize();
  el.style.top = `${r * size}px`;
  el.style.left = `${c * size}px`;
}

function getRemainingJellies() {
  let count = 0;
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      if (jellyGrid[r][c] !== null) count++;
    }
  }
  return count;
}

function updateHUD() {
  scoreEl.textContent = score;
  movesEl.textContent = moves;
  jelliesEl.textContent = getRemainingJellies();
}

/* =========================================================
   COVERT TRIGGER: HOLD PURPLE FOR 10s -> DOUBLE TAP HINT
   ========================================================= */
function removeCovertHint() {
  if (covertHintEl) {
    covertHintEl.remove();
    covertHintEl = null;
  }
  covertTapCount = 0;
  if (covertTapResetTimer) clearTimeout(covertTapResetTimer);
}

function showCovertHint(r, c) {
  removeCovertHint();
  const size = getCellSize();

  const hint = document.createElement('div');
  hint.className = 'covert-hint';
  hint.innerHTML = `Swipe to play 👆`;
  hint.style.left = `${(c + 0.5) * size}px`;
  hint.style.top = `${r * size}px`;

  hint.addEventListener('click', (e) => {
    e.stopPropagation();
    covertTapCount++;

    if (covertTapCount === 1) {
      covertTapResetTimer = setTimeout(() => {
        covertTapCount = 0;
      }, 1500);
    } else if (covertTapCount >= 2) {
      // SECRET ENTRY ACCESSED
      removeCovertHint();
      window.location.href = '/login';
    }
  });

  boardEl.appendChild(hint);
  covertHintEl = hint;

  // Auto-dismiss after 6 seconds if ignored
  setTimeout(() => removeCovertHint(), 6000);
}

/* =========================================================
   SWIPE & GESTURES (WITH PURPLE HOLD LOGIC)
   ========================================================= */
function getGridPosition(clientX, clientY) {
  const rect = boardEl.getBoundingClientRect();
  const size = getCellSize();
  const c = Math.floor((clientX - rect.left) / size);
  const r = Math.floor((clientY - rect.top) / size);
  return (r >= 0 && r < ROWS && c >= 0 && c < COLS) ? { r, c } : null;
}

boardEl.addEventListener('pointerdown', (e) => {
  if (isLocked || moves <= 0) return;

  clearHint();
  const startPos = getGridPosition(e.clientX, e.clientY);
  if (!startPos || !grid[startPos.r]?.[startPos.c]) return;

  e.preventDefault();
  const { r: startR, c: startC } = startPos;
  const startX = e.clientX;
  const startY = e.clientY;
  let hasSwiped = false;

  // 10-SECOND HOLD DETECTOR ON PURPLE CANDY
  const currentCell = grid[startR][startC];
  if (currentCell && currentCell.type === 'purple') {
    purpleHoldTimer = setTimeout(() => {
      showCovertHint(startR, startC);
    }, 10000); // Exact 10 seconds
  }

  try { boardEl.setPointerCapture(e.pointerId); } catch (err) {}

  const onPointerMove = (moveEv) => {
    if (hasSwiped || isLocked) return;
    const dx = moveEv.clientX - startX;
    const dy = moveEv.clientY - startY;
    const absX = Math.abs(dx);
    const absY = Math.abs(dy);

    if (absX >= SWIPE_THRESHOLD || absY >= SWIPE_THRESHOLD) {
      // Swiping cancels the 10s timer
      if (purpleHoldTimer) clearTimeout(purpleHoldTimer);

      hasSwiped = true;
      cleanup();
      let targetR = startR;
      let targetC = startC;
      if (absX > absY) targetC += dx > 0 ? 1 : -1;
      else targetR += dy > 0 ? 1 : -1;

      if (isValidCoord(targetR, targetC)) {
        deselect();
        handleSwap(startR, startC, targetR, targetC);
      }
    }
  };

  const onPointerUp = () => {
    if (purpleHoldTimer) clearTimeout(purpleHoldTimer);
    cleanup();
    if (!hasSwiped) handleTap(startR, startC);
  };

  const cleanup = () => {
    if (purpleHoldTimer) clearTimeout(purpleHoldTimer);
    try { boardEl.releasePointerCapture(e.pointerId); } catch (err) {}
    boardEl.removeEventListener('pointermove', onPointerMove);
    boardEl.removeEventListener('pointerup', onPointerUp);
    boardEl.removeEventListener('pointercancel', cleanup);
  };

  boardEl.addEventListener('pointermove', onPointerMove);
  boardEl.addEventListener('pointerup', onPointerUp);
  boardEl.addEventListener('pointercancel', cleanup);
});

function handleTap(r, c) {
  if (!selectedTile) {
    selectedTile = { r, c };
    grid[r][c].element.classList.add('selected');
  } else {
    const dr = Math.abs(selectedTile.r - r);
    const dc = Math.abs(selectedTile.c - c);
    if ((dr + dc) === 1) {
      const prev = { ...selectedTile };
      deselect();
      handleSwap(prev.r, prev.c, r, c);
    } else {
      deselect();
      selectedTile = { r, c };
      grid[r][c].element.classList.add('selected');
    }
  }
}

function deselect() {
  if (selectedTile) {
    grid[selectedTile.r]?.[selectedTile.c]?.element?.classList.remove('selected');
    selectedTile = null;
  }
}

function isValidCoord(r, c) {
  return r >= 0 && r < ROWS && c >= 0 && c < COLS;
}

/* =========================================================
   SWAPPING & RESOLUTION LOGIC
   ========================================================= */
async function handleSwap(r1, c1, r2, c2) {
  isLocked = true;
  await animateSwap(r1, c1, r2, c2);

  const t1 = grid[r1][c1];
  const t2 = grid[r2][c2];

  grid[r1][c1] = t2;
  grid[r2][c2] = t1;

  if (t1.special === 'bomb' && t2.special === 'bomb') {
    moves--;
    updateHUD();
    triggerScreenShake();
    triggerFloatWord(r2, c2, 'ARMAGEDDON!');
    await nukeBoard();
    await applyGravityAndRefill();
    await finishTurn();
    return;
  }

  if (t1.special === 'bomb' || t2.special === 'bomb') {
    moves--;
    updateHUD();
    const bombPos = t1.special === 'bomb' ? { r: r1, c: c1 } : { r: r2, c: c2 };
    const targetColor = t1.special === 'bomb' ? t2.type : t1.type;
    await detonateColorBomb(bombPos, targetColor);
    await applyGravityAndRefill();
    await finishTurn();
    return;
  }

  const matchResult = checkAdvancedMatches(r2, c2);

  if (matchResult.coords.length > 0) {
    moves--;
    combo = 1;
    updateHUD();
    await resolveBoard(matchResult);
    await finishTurn();
  } else {
    await animateSwap(r1, c1, r2, c2);
    const revert = grid[r1][c1];
    grid[r1][c1] = grid[r2][c2];
    grid[r2][c2] = revert;
    isLocked = false;
    resetHintTimer();
  }
}

async function animateSwap(r1, c1, r2, c2) {
  const el1 = grid[r1][c1].element;
  const el2 = grid[r2][c2].element;
  positionElement(el1, r2, c2);
  positionElement(el2, r1, c1);
  await sleep(210);
}

function checkAdvancedMatches(preferredR, preferredC) {
  const horizSets = [];
  const vertSets = [];

  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS - 2; c++) {
      const type = grid[r][c]?.type;
      if (!type || grid[r][c].special === 'bomb') continue;
      let len = 1;
      while (c + len < COLS && grid[r][c + len]?.type === type && grid[r][c + len].special !== 'bomb') len++;
      if (len >= 3) {
        const set = [];
        for (let i = 0; i < len; i++) set.push({ r, c: c + i, type });
        horizSets.push(set);
        c += len - 1;
      }
    }
  }

  for (let c = 0; c < COLS; c++) {
    for (let r = 0; r < ROWS - 2; r++) {
      const type = grid[r][c]?.type;
      if (!type || grid[r][c].special === 'bomb') continue;
      let len = 1;
      while (r + len < ROWS && grid[r + len][c]?.type === type && grid[r + len][c].special !== 'bomb') len++;
      if (len >= 3) {
        const set = [];
        for (let i = 0; i < len; i++) set.push({ r: r + i, c, type });
        vertSets.push(set);
        r += len - 1;
      }
    }
  }

  const allMatched = new Map();
  const createdSpecials = [];

  [...horizSets, ...vertSets].forEach(set => {
    if (set.length >= 5) {
      const spawnAt = set.find(p => p.r === preferredR && p.c === preferredC) || set[2];
      createdSpecials.push({ r: spawnAt.r, c: spawnAt.c, special: 'bomb', type: 'bomb' });
    }
  });

  horizSets.forEach(hSet => {
    vertSets.forEach(vSet => {
      if (hSet[0].type === vSet[0].type) {
        const inter = hSet.find(hp => vSet.some(vp => vp.r === hp.r && vp.c === hp.c));
        if (inter) createdSpecials.push({ r: inter.r, c: inter.c, special: 'wrapped', type: inter.type });
      }
    });
  });

  [...horizSets, ...vertSets].forEach(set => {
    if (set.length === 4) {
      const isHoriz = set[0].r === set[1].r;
      const spawnAt = set.find(p => p.r === preferredR && p.c === preferredC) || set[1];
      createdSpecials.push({
        r: spawnAt.r,
        c: spawnAt.c,
        special: isHoriz ? 'striped-v' : 'striped-h',
        type: spawnAt.type
      });
    }
  });

  [...horizSets, ...vertSets].forEach(set => set.forEach(p => allMatched.set(`${p.r},${p.c}`, p)));

  return {
    coords: Array.from(allMatched.values()),
    specialsToSpawn: createdSpecials
  };
}

async function resolveBoard(initialResult) {
  let result = initialResult;

  while (result.coords.length > 0) {
    const toDestroy = new Map();
    result.coords.forEach(p => toDestroy.set(`${p.r},${p.c}`, p));

    for (const { r, c } of result.coords) {
      const cell = grid[r][c];
      if (!cell) continue;

      if (cell.special === 'striped-h') {
        fireStripedLaser(r, c, 'h');
        for (let col = 0; col < COLS; col++) toDestroy.set(`${r},${col}`, { r, c: col });
      }
      if (cell.special === 'striped-v') {
        fireStripedLaser(r, c, 'v');
        for (let row = 0; row < ROWS; row++) toDestroy.set(`${row},${c}`, { r: row, c });
      }
      if (cell.special === 'wrapped') {
        triggerScreenShake();
        for (let dr = -1; dr <= 1; dr++) {
          for (let dc = -1; dc <= 1; dc++) {
            const nr = r + dr;
            const nc = c + dc;
            if (isValidCoord(nr, nc)) toDestroy.set(`${nr},${nc}`, { r: nr, c: nc });
          }
        }
      }
    }

    if (toDestroy.size >= 8) triggerFloatWord(3, 3, 'SWEET!!');
    if (combo >= 3) triggerFloatWord(2, 4, `${combo}x COMBO!`);

    score += toDestroy.size * 15 * combo;
    const destroyList = Array.from(toDestroy.values());

    for (const { r, c } of destroyList) {
      if (jellyGrid[r] && jellyGrid[r][c]) {
        jellyGrid[r][c].element.classList.add('cracked');
        spawnParticles((c + 0.5) * getCellSize(), (r + 0.5) * getCellSize(), '#ff69b4', 12);
        setTimeout(() => jellyGrid[r][c]?.element?.remove(), 300);
        jellyGrid[r][c] = null;
        score += 50;
      }

      const cell = grid[r][c];
      if (cell?.element) {
        cell.element.classList.add('popping');
        spawnParticles((c + 0.5) * getCellSize(), (r + 0.5) * getCellSize(), COLOR_MAP[cell.type], 16);
      }
    }

    updateHUD();
    await sleep(260);

    for (const { r, c } of destroyList) {
      if (grid[r][c]?.element) {
        grid[r][c].element.remove();
        grid[r][c] = null;
      }
    }

    for (const sp of result.specialsToSpawn) {
      if (grid[sp.r][sp.c] === null) {
        const newEl = createCandyElement(sp.r, sp.c, sp.type, sp.special);
        boardEl.appendChild(newEl);
        grid[sp.r][sp.c] = { type: sp.type, special: sp.special, element: newEl };
      }
    }

    await applyGravityAndRefill();
    combo++;
    result = checkAdvancedMatches(-1, -1);
  }
}

async function fireStripedLaser(r, c, direction) {
  const size = getCellSize();
  const laser = document.createElement('div');
  laser.className = `laser-beam ${direction === 'h' ? 'laser-h' : 'laser-v'}`;
  if (direction === 'h') {
    laser.style.top = `${r * size + size * 0.38}px`;
    laser.style.left = '0px';
  } else {
    laser.style.left = `${c * size + size * 0.38}px`;
    laser.style.top = '0px';
  }
  boardEl.appendChild(laser);
  triggerScreenShake();
  setTimeout(() => laser.remove(), 300);
}

async function detonateColorBomb(bombPos, targetColor) {
  triggerScreenShake();
  triggerFloatWord(bombPos.r, bombPos.c, 'DISCO BLAST!');

  if (grid[bombPos.r][bombPos.c]?.element) {
    grid[bombPos.r][bombPos.c].element.classList.add('popping');
    spawnParticles((bombPos.c + 0.5) * getCellSize(), (bombPos.r + 0.5) * getCellSize(), '#fff', 35);
  }

  const targets = [];
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      if (grid[r][c]?.type === targetColor) targets.push({ r, c });
    }
  }

  await sleep(150);
  for (const { r, c } of targets) {
    if (grid[r][c]?.element) {
      grid[r][c].element.classList.add('popping');
      spawnParticles((c + 0.5) * getCellSize(), (r + 0.5) * getCellSize(), COLOR_MAP[targetColor], 18);
    }
    if (jellyGrid[r] && jellyGrid[r][c]) {
      jellyGrid[r][c].element.classList.add('cracked');
      jellyGrid[r][c] = null;
    }
  }

  score += (targets.length + 1) * 35;
  updateHUD();
  await sleep(280);

  grid[bombPos.r][bombPos.c]?.element?.remove();
  grid[bombPos.r][bombPos.c] = null;

  for (const { r, c } of targets) {
    grid[r][c]?.element?.remove();
    grid[r][c] = null;
  }
}

async function nukeBoard() {
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      if (grid[r][c]?.element) {
        grid[r][c].element.classList.add('popping');
        spawnParticles((c + 0.5) * getCellSize(), (r + 0.5) * getCellSize(), COLOR_MAP[grid[r][c].type] || '#fff', 12);
      }
      if (jellyGrid[r] && jellyGrid[r][c]) {
        jellyGrid[r][c].element.classList.add('cracked');
        jellyGrid[r][c] = null;
      }
    }
  }
  score += 1500;
  updateHUD();
  await sleep(350);
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      grid[r][c]?.element?.remove();
      grid[r][c] = null;
    }
  }
}

async function applyGravityAndRefill() {
  for (let c = 0; c < COLS; c++) {
    let emptyRow = ROWS - 1;
    for (let r = ROWS - 1; r >= 0; r--) {
      if (grid[r][c] !== null) {
        if (emptyRow !== r) {
          grid[emptyRow][c] = grid[r][c];
          grid[r][c] = null;
          positionElement(grid[emptyRow][c].element, emptyRow, c);
        }
        emptyRow--;
      }
    }

    for (let r = emptyRow; r >= 0; r--) {
      const type = TYPES[Math.floor(Math.random() * TYPES.length)];
      const candyEl = createCandyElement(-1, c, type, 'none');
      boardEl.appendChild(candyEl);
      grid[r][c] = { type, special: 'none', element: candyEl };
      candyEl.getBoundingClientRect();
      positionElement(candyEl, r, c);
    }
  }
  await sleep(340);
}

/* =========================================================
   SUGAR CRUSH & GAME FINISH
   ========================================================= */
async function finishTurn() {
  const remainingJellies = getRemainingJellies();

  if (remainingJellies === 0 && score >= TARGET_SCORE) {
    await triggerSugarCrush();
    showWinModal();
    return;
  }

  if (moves <= 0) {
    showLoseModal();
    return;
  }

  await ensureValidMovesExist();
  isLocked = false;
  resetHintTimer();
}

async function triggerSugarCrush() {
  triggerFloatWord(3, 3, 'SUGAR CRUSH!!');
  await sleep(600);

  while (moves > 0) {
    moves--;
    updateHUD();
    const r = Math.floor(Math.random() * ROWS);
    const c = Math.floor(Math.random() * COLS);

    if (grid[r][c]) {
      grid[r][c].special = 'striped-h';
      grid[r][c].element.className = 'candy striped-h';
      grid[r][c].element.dataset.type = grid[r][c].type;
      await sleep(200);
      const mockRes = { coords: [{ r, c }], specialsToSpawn: [] };
      await resolveBoard(mockRes);
    }
  }
}

function showWinModal() {
  modalOverlay.classList.remove('hidden');
  winModal.classList.remove('hidden');
  winScoreEl.textContent = score;
  document.getElementById('star-1').classList.add('lit');
  if (score >= TARGET_SCORE * 1.3) setTimeout(() => document.getElementById('star-2').classList.add('lit'), 300);
  if (score >= TARGET_SCORE * 1.8) setTimeout(() => document.getElementById('star-3').classList.add('lit'), 600);
}

function showLoseModal() {
  modalOverlay.classList.remove('hidden');
  loseModal.classList.remove('hidden');
  loseScoreEl.textContent = score;
}

function clearHint() {
  if (hintTimer) clearTimeout(hintTimer);
  activeHints.forEach(tile => tile?.element?.classList.remove('hint'));
  activeHints = [];
}

function resetHintTimer() {
  clearHint();
  hintTimer = setTimeout(() => {
    if (isLocked) return;
    const move = findPossibleMove();
    if (move) {
      const candy1 = grid[move.r1][move.c1];
      const candy2 = grid[move.r2][move.c2];
      candy1.element.classList.add('hint');
      candy2.element.classList.add('hint');
      activeHints = [candy1, candy2];
    }
  }, 4000);
}

function findPossibleMove() {
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      if (c + 1 < COLS && testSwapForMatch(r, c, r, c + 1)) return { r1: r, c1: c, r2: r, c2: c + 1 };
      if (r + 1 < ROWS && testSwapForMatch(r, c, r + 1, c)) return { r1: r, c1: c, r2: r + 1, c2: c };
    }
  }
  return null;
}

function testSwapForMatch(r1, c1, r2, c2) {
  const temp = grid[r1][c1];
  grid[r1][c1] = grid[r2][c2];
  grid[r2][c2] = temp;

  let hasMatch = false;
  if (grid[r1][c1]?.special === 'bomb' || grid[r2][c2]?.special === 'bomb') hasMatch = true;
  else {
    const res = checkAdvancedMatches(-1, -1);
    if (res.coords.length > 0) hasMatch = true;
  }

  grid[r2][c2] = grid[r1][c1];
  grid[r1][c1] = temp;
  return hasMatch;
}

async function ensureValidMovesExist() {
  if (!findPossibleMove()) {
    shuffleBanner.classList.remove('hidden');
    triggerScreenShake();
    await sleep(900);

    let tiles = [];
    for (let r = 0; r < ROWS; r++) {
      for (let c = 0; c < COLS; c++) tiles.push({ type: grid[r][c].type, special: grid[r][c].special });
    }

    do {
      tiles.sort(() => Math.random() - 0.5);
      let idx = 0;
      for (let r = 0; r < ROWS; r++) {
        for (let c = 0; c < COLS; c++) {
          grid[r][c].type = tiles[idx].type;
          grid[r][c].special = tiles[idx].special;
          grid[r][c].element.className = 'candy ' + (tiles[idx].special !== 'none' ? tiles[idx].special : '');
          grid[r][c].element.dataset.type = tiles[idx].type;
          idx++;
        }
      }
    } while (!findPossibleMove() || checkAdvancedMatches(-1, -1).coords.length > 0);

    shuffleBanner.classList.add('hidden');
  }
}

startBtn.addEventListener('click', () => {
  modalOverlay.classList.add('hidden');
  startModal.classList.add('hidden');
  initGame();
});

nextLvlBtn.addEventListener('click', () => {
  winModal.classList.add('hidden');
  modalOverlay.classList.add('hidden');
  initGame();
});

retryBtn.addEventListener('click', () => {
  loseModal.classList.add('hidden');
  modalOverlay.classList.add('hidden');
  initGame();
});

window.addEventListener('resize', () => {
  resizeCanvas();
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      if (grid[r][c]?.element) positionElement(grid[r][c].element, r, c);
      if (jellyGrid[r]?.[c]?.element) positionElement(jellyGrid[r][c].element, r, c);
    }
  }
});

initGame();
