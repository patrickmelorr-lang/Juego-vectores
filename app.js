/* ============================================================
   VECTOR GAME DEMO — app.js
   Interactive educational demo: enemy detection with vectors
   ============================================================ */

// ─── HERO PARTICLES ─────────────────────────────────────────
(function initParticles() {
  const container = document.getElementById('heroParticles');
  if (!container) return;
  const count = 60;
  for (let i = 0; i < count; i++) {
    const p = document.createElement('span');
    const size = Math.random() * 2.5 + 0.5;
    const x    = Math.random() * 100;
    const y    = Math.random() * 100;
    const dur  = 4 + Math.random() * 10;
    const del  = Math.random() * 6;
    const op   = 0.15 + Math.random() * 0.45;
    Object.assign(p.style, {
      position: 'absolute',
      left: x + '%', top: y + '%',
      width: size + 'px', height: size + 'px',
      borderRadius: '50%',
      background: Math.random() > 0.5 ? '#818cf8' : '#22d3ee',
      opacity: op,
      animation: `particleDrift ${dur}s ${del}s ease-in-out infinite alternate`,
    });
    container.appendChild(p);
  }
  // inject keyframes
  const style = document.createElement('style');
  style.textContent = `
    @keyframes particleDrift {
      from { transform: translate(0,0) scale(1); }
      to   { transform: translate(${Math.random()*30-15}px, ${Math.random()*30-15}px) scale(1.4); }
    }
  `;
  document.head.appendChild(style);
})();

// ─── VECTOR EXPLAINER CANVAS ────────────────────────────────
(function initVectorCanvas() {
  const canvas = document.getElementById('vectorCanvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const W = canvas.width, H = canvas.height;

  const player = { x: W * 0.28, y: H * 0.62 };
  const enemy  = { x: W * 0.75, y: H * 0.28 };
  let animT = 0;

  function drawArrow(ctx, x1, y1, x2, y2, color, width = 2) {
    const angle = Math.atan2(y2 - y1, x2 - x1);
    const len   = Math.hypot(x2 - x1, y2 - y1);
    const tip   = 12;
    ctx.save();
    ctx.strokeStyle = color;
    ctx.fillStyle   = color;
    ctx.lineWidth   = width;
    ctx.setLineDash([]);
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2 - Math.cos(angle) * tip, y2 - Math.sin(angle) * tip);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - Math.cos(angle - 0.4) * tip, y2 - Math.sin(angle - 0.4) * tip);
    ctx.lineTo(x2 - Math.cos(angle + 0.4) * tip, y2 - Math.sin(angle + 0.4) * tip);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  function drawGrid(ctx, W, H) {
    ctx.save();
    ctx.strokeStyle = 'rgba(129,140,248,0.06)';
    ctx.lineWidth = 1;
    const step = 30;
    for (let x = 0; x < W; x += step) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
    for (let y = 0; y < H; y += step) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
    ctx.restore();
  }

  function drawLabel(ctx, text, x, y, color = '#94a3b8', align = 'left') {
    ctx.save();
    ctx.fillStyle = color;
    ctx.font = '600 13px Outfit, sans-serif';
    ctx.textAlign = align;
    ctx.fillText(text, x, y);
    ctx.restore();
  }

  function render(t) {
    animT = t * 0.001;
    ctx.clearRect(0, 0, W, H);

    // background
    ctx.fillStyle = '#0f0f1e';
    ctx.fillRect(0, 0, W, H);
    drawGrid(ctx, W, H);

    // Δx dashed line
    ctx.save();
    ctx.setLineDash([5, 5]);
    ctx.strokeStyle = 'rgba(251,146,60,0.5)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(player.x, player.y);
    ctx.lineTo(enemy.x, player.y);
    ctx.stroke();
    // Δy dashed line
    ctx.beginPath();
    ctx.moveTo(enemy.x, player.y);
    ctx.lineTo(enemy.x, enemy.y);
    ctx.stroke();
    ctx.restore();

    drawLabel(ctx, 'Δx', (player.x + enemy.x) / 2, player.y - 7, '#fb923c', 'center');
    drawLabel(ctx, 'Δy', enemy.x + 8, (player.y + enemy.y) / 2, '#fb923c', 'left');

    // vector arrow
    const pulse = 1 + Math.sin(animT * 2) * 0.05;
    drawArrow(ctx, player.x, player.y, enemy.x, enemy.y, '#818cf8', 2.5);

    // distance label on arrow
    const dist = Math.hypot(enemy.x - player.x, enemy.y - player.y);
    const mx = (player.x + enemy.x) / 2;
    const my = (player.y + enemy.y) / 2;
    ctx.save();
    ctx.fillStyle = 'rgba(15,15,30,0.8)';
    ctx.beginPath();
    ctx.roundRect(mx - 36, my - 18, 72, 22, 5);
    ctx.fill();
    ctx.fillStyle = '#818cf8';
    ctx.font = '600 12px JetBrains Mono, monospace';
    ctx.textAlign = 'center';
    ctx.fillText(`|v| = ${dist.toFixed(0)}`, mx, my - 3);
    ctx.restore();

    // player dot
    ctx.save();
    const glow = ctx.createRadialGradient(player.x, player.y, 0, player.x, player.y, 20 * pulse);
    glow.addColorStop(0, 'rgba(74,222,128,0.35)');
    glow.addColorStop(1, 'transparent');
    ctx.fillStyle = glow;
    ctx.beginPath(); ctx.arc(player.x, player.y, 20 * pulse, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#4ade80';
    ctx.beginPath(); ctx.arc(player.x, player.y, 8, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
    drawLabel(ctx, 'Jugador', player.x - 10, player.y + 22, '#4ade80');

    // enemy dot
    ctx.save();
    const eglow = ctx.createRadialGradient(enemy.x, enemy.y, 0, enemy.x, enemy.y, 18);
    eglow.addColorStop(0, 'rgba(248,113,113,0.35)');
    eglow.addColorStop(1, 'transparent');
    ctx.fillStyle = eglow;
    ctx.beginPath(); ctx.arc(enemy.x, enemy.y, 18, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#f87171';
    ctx.beginPath(); ctx.arc(enemy.x, enemy.y, 7, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
    drawLabel(ctx, 'Enemigo', enemy.x - 30, enemy.y - 16, '#f87171');

    // axes origin
    const ox = 20, oy = H - 20;
    drawArrow(ctx, ox, oy, ox + 40, oy, '#334155', 1.5);
    drawArrow(ctx, ox, oy, ox, oy - 40, '#334155', 1.5);
    drawLabel(ctx, 'x', ox + 44, oy + 4, '#334155');
    drawLabel(ctx, 'y', ox - 8, oy - 42, '#334155');

    requestAnimationFrame(render);
  }

  requestAnimationFrame(render);
})();

// ─── MAIN GAME DEMO ─────────────────────────────────────────
(function initGameDemo() {
  const canvas  = document.getElementById('gameCanvas');
  if (!canvas) return;
  const ctx     = canvas.getContext('2d');
  const overlay = document.getElementById('gameOverlay');
  const W = canvas.width, H = canvas.height;

  let range        = 120;
  let playerPlaced = false;
  let player       = { x: W / 2, y: H / 2 };
  let selectedEnemy = null;
  let animT = 0;

  const NAMES = ['Orc', 'Goblin', 'Troll', 'Wraith', 'Bandit', 'Skeleton', 'Mage', 'Archer', 'Beast', 'Golem'];
  let enemies = generateEnemies(6);

  function generateEnemies(n) {
    return Array.from({ length: n }, (_, i) => ({
      x: 60 + Math.random() * (W - 120),
      y: 60 + Math.random() * (H - 120),
      name: NAMES[i % NAMES.length],
      id: i,
    }));
  }

  // Controls
  document.getElementById('rangeSlider').addEventListener('input', function () {
    range = parseInt(this.value);
    document.getElementById('rangeVal').textContent = range;
    updateSidePanel();
  });

  document.getElementById('addEnemyBtn').addEventListener('click', function () {
    const idx = enemies.length;
    enemies.push({
      x: 60 + Math.random() * (W - 120),
      y: 60 + Math.random() * (H - 120),
      name: NAMES[idx % NAMES.length],
      id: idx,
    });
    updateSidePanel();
  });

  document.getElementById('resetBtn').addEventListener('click', function () {
    enemies = generateEnemies(6);
    playerPlaced = false;
    player = { x: W / 2, y: H / 2 };
    selectedEnemy = null;
    overlay.classList.remove('hidden');
    updateSidePanel();
  });

  canvas.addEventListener('click', function (e) {
    const rect   = canvas.getBoundingClientRect();
    const scaleX = W / rect.width;
    const scaleY = H / rect.height;
    const mx = (e.clientX - rect.left) * scaleX;
    const my = (e.clientY - rect.top)  * scaleY;

    // Check if clicking an enemy
    let clickedEnemy = null;
    for (const en of enemies) {
      if (Math.hypot(mx - en.x, my - en.y) < 18) {
        clickedEnemy = en;
        break;
      }
    }

    if (clickedEnemy) {
      selectedEnemy = clickedEnemy;
      showCalc(clickedEnemy);
    } else {
      player = { x: mx, y: my };
      playerPlaced = true;
      overlay.classList.add('hidden');
      selectedEnemy = null;
    }
    updateSidePanel();
  });

  function dist(a, b) { return Math.hypot(a.x - b.x, a.y - b.y); }

  function inRange(en) { return dist(player, en) <= range; }

  function updateSidePanel() {
    // Enemy list
    const list = document.getElementById('enemyList');
    list.innerHTML = '';
    let inRangeCount = 0, outCount = 0;
    for (const en of enemies) {
      const d  = dist(player, en).toFixed(1);
      const ok = inRange(en);
      if (ok) inRangeCount++; else outCount++;
      const item = document.createElement('div');
      item.className = `enemy-item ${ok ? 'in-range' : 'out-range'}`;
      item.innerHTML = `
        <span class="enemy-dot"></span>
        <span class="enemy-name">${en.name}</span>
        <span class="enemy-dist">${playerPlaced ? d + 'u' : '–'}</span>
      `;
      item.addEventListener('click', () => {
        selectedEnemy = en;
        showCalc(en);
      });
      list.appendChild(item);
    }
    document.getElementById('statInRange').textContent  = playerPlaced ? inRangeCount : '–';
    document.getElementById('statOutRange').textContent = playerPlaced ? outCount : '–';
  }

  function showCalc(en) {
    if (!playerPlaced) return;
    const dx = (en.x - player.x).toFixed(1);
    const dy = (en.y - player.y).toFixed(1);
    const d  = dist(player, en).toFixed(2);
    const ok = inRange(en);
    const calcBox = document.getElementById('calcBox');
    calcBox.innerHTML = `
      <div class="calc-line">v = (${en.x.toFixed(0)}, ${en.y.toFixed(0)}) - (${player.x.toFixed(0)}, ${player.y.toFixed(0)})</div>
      <div class="calc-line">v = (${dx}, ${dy})</div>
      <div class="calc-line">|v| = √(${dx}² + ${dy}²)</div>
      <div class="calc-line">|v| = ${d} unidades</div>
      <div class="calc-line">Rango = ${range} unidades</div>
      <div class="calc-result--${ok ? 'green' : 'red'}">${ok ? '✅ En rango → ¡Puedes atacar!' : '❌ Fuera de rango → Sin ataque'}</div>
    `;
  }

  // ─── DRAW LOOP ───────────────────────────────────────────────
  function drawGrid() {
    ctx.save();
    ctx.strokeStyle = 'rgba(129,140,248,0.05)';
    ctx.lineWidth = 1;
    const step = 40;
    for (let x = 0; x < W; x += step) { ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x,H); ctx.stroke(); }
    for (let y = 0; y < H; y += step) { ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(W,y); ctx.stroke(); }
    ctx.restore();
  }

  function drawArrow(x1, y1, x2, y2, color, width = 1.5, dash = []) {
    const angle = Math.atan2(y2-y1, x2-x1);
    const tip   = 9;
    ctx.save();
    ctx.setLineDash(dash);
    ctx.strokeStyle = color;
    ctx.fillStyle   = color;
    ctx.lineWidth   = width;
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2 - Math.cos(angle)*tip, y2 - Math.sin(angle)*tip);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - Math.cos(angle-0.4)*tip, y2 - Math.sin(angle-0.4)*tip);
    ctx.lineTo(x2 - Math.cos(angle+0.4)*tip, y2 - Math.sin(angle+0.4)*tip);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  function renderGame(t) {
    animT = t * 0.001;
    ctx.clearRect(0, 0, W, H);

    // BG
    ctx.fillStyle = '#08080f';
    ctx.fillRect(0, 0, W, H);
    drawGrid();

    // Range circle (pulsing)
    if (playerPlaced) {
      const pulse = 1 + Math.sin(animT * 1.5) * 0.008;
      ctx.save();
      // outer glow
      const rg = ctx.createRadialGradient(player.x, player.y, range * 0.8, player.x, player.y, range * pulse);
      rg.addColorStop(0, 'rgba(129,140,248,0.0)');
      rg.addColorStop(1, 'rgba(129,140,248,0.08)');
      ctx.fillStyle = rg;
      ctx.beginPath();
      ctx.arc(player.x, player.y, range * pulse, 0, Math.PI * 2);
      ctx.fill();
      // border
      ctx.strokeStyle = 'rgba(129,140,248,0.5)';
      ctx.lineWidth   = 1.5;
      ctx.setLineDash([8, 4]);
      ctx.beginPath();
      ctx.arc(player.x, player.y, range * pulse, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }

    // Vector lines to enemies
    if (playerPlaced) {
      for (const en of enemies) {
        const ok = inRange(en);
        const color = ok ? 'rgba(74,222,128,0.25)' : 'rgba(248,113,113,0.15)';
        if (selectedEnemy && selectedEnemy.id === en.id) {
          // highlighted vector
          drawArrow(player.x, player.y, en.x, en.y,
            ok ? '#4ade80' : '#f87171', 2, []);
          // distance label
          const mx = (player.x + en.x) / 2;
          const my = (player.y + en.y) / 2;
          ctx.save();
          ctx.fillStyle = 'rgba(8,8,15,0.85)';
          ctx.beginPath();
          ctx.roundRect(mx - 30, my - 15, 60, 20, 5);
          ctx.fill();
          ctx.fillStyle = ok ? '#4ade80' : '#f87171';
          ctx.font = '600 11px JetBrains Mono, monospace';
          ctx.textAlign = 'center';
          ctx.fillText(dist(player, en).toFixed(0) + 'u', mx, my - 1);
          ctx.restore();
        } else {
          ctx.save();
          ctx.setLineDash([4,4]);
          ctx.strokeStyle = color;
          ctx.lineWidth   = 1;
          ctx.beginPath();
          ctx.moveTo(player.x, player.y);
          ctx.lineTo(en.x, en.y);
          ctx.stroke();
          ctx.restore();
        }
      }
    }

    // Enemies
    for (const en of enemies) {
      const ok = inRange(en) && playerPlaced;
      const isSel = selectedEnemy && selectedEnemy.id === en.id;
      const blink = ok ? Math.abs(Math.sin(animT * 3)) : 0;

      ctx.save();
      // glow
      const gr = ctx.createRadialGradient(en.x, en.y, 0, en.x, en.y, isSel ? 28 : 18);
      gr.addColorStop(0, ok ? 'rgba(248,113,113,0.4)' : 'rgba(100,116,139,0.25)');
      gr.addColorStop(1, 'transparent');
      ctx.fillStyle = gr;
      ctx.beginPath();
      ctx.arc(en.x, en.y, isSel ? 28 : 18, 0, Math.PI * 2);
      ctx.fill();

      // body
      ctx.fillStyle  = ok ? '#f87171' : '#475569';
      ctx.strokeStyle = isSel ? '#fff' : 'transparent';
      ctx.lineWidth   = 2;
      ctx.beginPath();
      ctx.arc(en.x, en.y, 9, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      // skull icon for enemy
      ctx.fillStyle = 'rgba(0,0,0,0.6)';
      ctx.font = '10px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('💀', en.x, en.y + 4);

      // name label
      ctx.fillStyle = ok ? '#f87171' : '#64748b';
      ctx.font = '500 10px Outfit, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(en.name, en.x, en.y + 22);
      ctx.restore();
    }

    // Player
    if (playerPlaced) {
      const p = player;
      const pulse = 1 + Math.sin(animT * 2) * 0.1;
      ctx.save();
      const pg = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, 26 * pulse);
      pg.addColorStop(0, 'rgba(74,222,128,0.4)');
      pg.addColorStop(1, 'transparent');
      ctx.fillStyle = pg;
      ctx.beginPath();
      ctx.arc(p.x, p.y, 26 * pulse, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = '#4ade80';
      ctx.beginPath();
      ctx.arc(p.x, p.y, 11, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = 'rgba(0,0,0,0.7)';
      ctx.font = '12px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('🧑', p.x, p.y + 4);

      ctx.fillStyle = '#4ade80';
      ctx.font = '600 10px Outfit, sans-serif';
      ctx.fillText('Tú', p.x, p.y + 24);
      ctx.restore();
    }

    // Range label
    if (playerPlaced) {
      ctx.save();
      ctx.fillStyle = 'rgba(129,140,248,0.7)';
      ctx.font = '500 11px Outfit, sans-serif';
      ctx.textAlign = 'right';
      ctx.fillText(`Rango: ${range}u`, W - 12, H - 12);
      ctx.restore();
    }

    requestAnimationFrame(renderGame);
  }

  requestAnimationFrame(renderGame);
  updateSidePanel();
})();

// ─── FORCE FIELD CANVAS ─────────────────────────────────────
(function initForceCanvas() {
  const canvas = document.getElementById('forceCanvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const W = canvas.width, H = canvas.height;

  let alpha = 1, beta = 0.5, gamma = 0.8;
  let animT = 0;

  // Base vectors (fixed)
  const origin = { x: W / 2, y: H / 2 + 30 };
  const v1_base = { x: 80,  y: -60  }; // movement
  const v2_base = { x: -50, y: -80  }; // wind
  const v3_base = { x: 60,  y: 40   }; // magnetic

  document.getElementById('alphaSlider').addEventListener('input', function () {
    alpha = parseFloat(this.value);
    document.getElementById('alphaVal').textContent = alpha.toFixed(1);
  });
  document.getElementById('betaSlider').addEventListener('input', function () {
    beta = parseFloat(this.value);
    document.getElementById('betaVal').textContent = beta.toFixed(1);
  });
  document.getElementById('gammaSlider').addEventListener('input', function () {
    gamma = parseFloat(this.value);
    document.getElementById('gammaVal').textContent = gamma.toFixed(1);
  });

  function drawArrow(x1, y1, x2, y2, color, width = 2) {
    const angle = Math.atan2(y2-y1, x2-x1);
    const tip   = 11;
    ctx.save();
    ctx.strokeStyle = color;
    ctx.fillStyle   = color;
    ctx.lineWidth   = width;
    ctx.setLineDash([]);
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2 - Math.cos(angle)*tip, y2 - Math.sin(angle)*tip);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - Math.cos(angle-0.4)*tip, y2 - Math.sin(angle-0.4)*tip);
    ctx.lineTo(x2 - Math.cos(angle+0.4)*tip, y2 - Math.sin(angle+0.4)*tip);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  function renderForce(t) {
    animT = t * 0.001;
    ctx.clearRect(0, 0, W, H);

    ctx.fillStyle = '#0f0f1e';
    ctx.fillRect(0, 0, W, H);

    // grid
    ctx.save();
    ctx.strokeStyle = 'rgba(129,140,248,0.05)';
    ctx.lineWidth = 1;
    const step = 30;
    for (let x = 0; x < W; x += step) { ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x,H); ctx.stroke(); }
    for (let y = 0; y < H; y += step) { ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(W,y); ctx.stroke(); }
    ctx.restore();

    const ox = origin.x, oy = origin.y;

    // Compute vectors
    const v1 = { x: v1_base.x * alpha, y: v1_base.y * alpha };
    const v2 = { x: v2_base.x * beta,  y: v2_base.y * beta  };
    const v3 = { x: v3_base.x * gamma, y: v3_base.y * gamma };
    const result = { x: v1.x + v2.x + v3.x, y: v1.y + v2.y + v3.y };

    // Draw component vectors (dashed)
    ctx.save(); ctx.setLineDash([5,4]);
    ctx.strokeStyle = 'rgba(129,140,248,0.4)'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(ox, oy); ctx.lineTo(ox+v1.x, oy+v1.y); ctx.stroke();
    ctx.strokeStyle = 'rgba(52,211,153,0.4)';
    ctx.beginPath(); ctx.moveTo(ox, oy); ctx.lineTo(ox+v2.x, oy+v2.y); ctx.stroke();
    ctx.strokeStyle = 'rgba(251,146,60,0.4)';
    ctx.beginPath(); ctx.moveTo(ox, oy); ctx.lineTo(ox+v3.x, oy+v3.y); ctx.stroke();
    ctx.restore();

    // Draw arrows
    drawArrow(ox, oy, ox + v1.x, oy + v1.y, '#818cf8', 2.5);
    drawArrow(ox, oy, ox + v2.x, oy + v2.y, '#34d399', 2.5);
    drawArrow(ox, oy, ox + v3.x, oy + v3.y, '#fb923c', 2.5);

    // Result vector (bright, thick, pulsing)
    const pulse = 1 + Math.sin(animT * 2) * 0.04;
    ctx.save();
    ctx.shadowColor = '#22d3ee';
    ctx.shadowBlur  = 18 * pulse;
    drawArrow(ox, oy, ox + result.x, oy + result.y, '#22d3ee', 3.5);
    ctx.restore();

    // Labels
    function label(text, tx, ty, color) {
      ctx.save();
      ctx.fillStyle = color;
      ctx.font = '600 11px Outfit, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(text, tx, ty);
      ctx.restore();
    }

    if (Math.abs(v1.x) > 5 || Math.abs(v1.y) > 5)
      label('α·v₁', ox + v1.x * 0.55 + 8, oy + v1.y * 0.55 - 6, '#818cf8');
    if (Math.abs(v2.x) > 5 || Math.abs(v2.y) > 5)
      label('β·v₂', ox + v2.x * 0.55 - 8, oy + v2.y * 0.55 - 6, '#34d399');
    if (Math.abs(v3.x) > 5 || Math.abs(v3.y) > 5)
      label('γ·v₃', ox + v3.x * 0.55 + 8, oy + v3.y * 0.55 + 12, '#fb923c');

    label('F (resultado)', ox + result.x * 0.6, oy + result.y * 0.6 - 12, '#22d3ee');

    // Origin dot
    ctx.save();
    const og = ctx.createRadialGradient(ox, oy, 0, ox, oy, 14);
    og.addColorStop(0, 'rgba(255,255,255,0.4)');
    og.addColorStop(1, 'transparent');
    ctx.fillStyle = og;
    ctx.beginPath(); ctx.arc(ox, oy, 14, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#fff';
    ctx.beginPath(); ctx.arc(ox, oy, 5, 0, Math.PI * 2); ctx.fill();
    ctx.restore();

    // Magnitude display
    const mag = Math.hypot(result.x, result.y).toFixed(1);
    ctx.save();
    ctx.fillStyle = 'rgba(15,15,30,0.85)';
    ctx.beginPath();
    ctx.roundRect(8, H - 36, 160, 26, 7);
    ctx.fill();
    ctx.fillStyle = '#22d3ee';
    ctx.font = '600 11px JetBrains Mono, monospace';
    ctx.textAlign = 'left';
    ctx.fillText(`|F| = ${mag} unidades`, 14, H - 18);
    ctx.restore();

    requestAnimationFrame(renderForce);
  }

  requestAnimationFrame(renderForce);
})();

// ─── INTERSECTION OBSERVER ANIMATIONS ───────────────────────
(function initScrollAnimations() {
  const sections = document.querySelectorAll('.section');
  const obs = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.style.opacity = '1';
        e.target.style.transform = 'translateY(0)';
      }
    });
  }, { threshold: 0.1 });

  sections.forEach(s => {
    s.style.opacity = '0';
    s.style.transform = 'translateY(24px)';
    s.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
    obs.observe(s);
  });
})();
