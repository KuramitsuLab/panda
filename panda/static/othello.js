// Panda Othello UI. Python (Game) がイベント列を返し、ここで描画・アニメーションする。
function PandaOthello(cfg) {
  const root = document.getElementById(cfg.id);
  const N = cfg.size, W = cfg.width, M = 22, CELL = (W - 2 * M) / N;
  const replay = cfg.replay !== null && cfg.replay !== undefined;
  const NAME = { 1: '黒', 2: '白' };
  const ABORT = { abort: true };

  root.innerHTML =
    '<div class="p-head">' +
    [1, 2].map(s => `<div class="p-player" data-s="${s}"><span class="p-disc ${s === 1 ? 'b' : 'w'}"></span>` +
      `<span>${NAME[s]} ${cfg.faces[s]}</span><b class="p-cnt">0</b></div>`).join('') +
    '</div><canvas></canvas><div class="p-status"></div><div class="p-ctrl"></div>';
  const canvas = root.querySelector('canvas');
  const statusEl = root.querySelector('.p-status');
  const ctrl = root.querySelector('.p-ctrl');
  const players = root.querySelectorAll('.p-player');
  statusEl.style.maxWidth = W + 'px';

  const dpr = window.devicePixelRatio || 1;
  canvas.width = W * dpr; canvas.height = W * dpr;
  canvas.style.width = W + 'px'; canvas.style.height = W + 'px';
  const ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);

  // ---- 状態 ----
  let board, legal = [], turn = 1, humanTurn = false, busy = false, over = false;
  let last = null, hover = null, anims = {}, counts = { black: 0, white: 0 };
  let token = 0, paused = false, fast = false, fouled = false;

  const copy = b => b.map(r => r.slice());
  const count = () => {
    let b = 0, w = 0;
    board.forEach(r => r.forEach(v => { if (v === 1) b++; else if (v === 2) w++; }));
    counts = { black: b, white: w };
  };
  // 非表示タブなどで rAF が止まっても進むよう、setTimeout でも待つ
  const frame = () => new Promise(r => {
    let done = false;
    const fin = () => { if (!done) { done = true; r(); } };
    requestAnimationFrame(fin);
    setTimeout(fin, 50);
  });
  const setStatus = (t, warn) => { statusEl.textContent = t; statusEl.className = 'p-status' + (warn ? ' warn' : ''); };

  // ---- 描画 ----
  function drawStone(cx, cy, r, color, sx) {
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(Math.max(sx, 0.02), 1);
    const g = ctx.createRadialGradient(-r * 0.35, -r * 0.35, r * 0.1, 0, 0, r);
    if (color === 1) { g.addColorStop(0, '#666'); g.addColorStop(1, '#0a0a0a'); }
    else { g.addColorStop(0, '#fff'); g.addColorStop(1, '#d4d4d4'); }
    ctx.beginPath(); ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.fillStyle = g; ctx.fill();
    ctx.lineWidth = 1; ctx.strokeStyle = 'rgba(0,0,0,.45)'; ctx.stroke();
    ctx.restore();
  }

  function draw() {
    const now = performance.now();
    ctx.fillStyle = '#1f7a3a';
    ctx.fillRect(0, 0, W, W);
    // 座標ラベル
    ctx.fillStyle = '#cfe8d3'; ctx.font = '11px sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    for (let i = 0; i < N; i++) {
      const p = M + CELL * (i + 0.5);
      ctx.fillText(i, p, M / 2); ctx.fillText(i, M / 2, p);
    }
    // 罫線
    ctx.strokeStyle = 'rgba(0,0,0,.55)'; ctx.lineWidth = 1;
    ctx.beginPath();
    for (let i = 0; i <= N; i++) {
      const p = M + CELL * i;
      ctx.moveTo(M, p); ctx.lineTo(M + CELL * N, p);
      ctx.moveTo(p, M); ctx.lineTo(p, M + CELL * N);
    }
    ctx.stroke();
    // ヒント
    const showHint = humanTurn && !busy && !over;
    if (showHint) {
      legal.forEach(([x, y]) => {
        const cx = M + CELL * (x + 0.5), cy = M + CELL * (y + 0.5);
        const hot = hover && hover[0] === x && hover[1] === y;
        ctx.beginPath(); ctx.arc(cx, cy, hot ? CELL * 0.32 : CELL * 0.12, 0, Math.PI * 2);
        ctx.fillStyle = hot ? 'rgba(255,255,255,.35)' : 'rgba(255,255,255,.55)'; ctx.fill();
      });
    }
    // 石
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const v = board[y][x];
      const a = anims[x + ',' + y];
      const cx = M + CELL * (x + 0.5), cy = M + CELL * (y + 0.5), r = CELL * 0.42;
      if (a) {
        const p = (now - a.t0) / a.dur;
        if (p >= 1) { delete anims[x + ',' + y]; }
        else if (a.type === 'pop') {
          if (p > 0) { const e = 1 - Math.pow(1 - p, 3); drawStone(cx, cy, r * e, v, 1); }
          continue;
        } else {
          if (p <= 0) { drawStone(cx, cy, r, a.from, 1); }
          else { drawStone(cx, cy, r, p < 0.5 ? a.from : v, Math.abs(Math.cos(Math.PI * p))); }
          continue;
        }
      }
      if (v) drawStone(cx, cy, r, v, 1);
    }
    // 最後の手
    if (last) {
      ctx.strokeStyle = '#ffd34d'; ctx.lineWidth = 2;
      ctx.strokeRect(M + CELL * last[0] + 2, M + CELL * last[1] + 2, CELL - 4, CELL - 4);
    }
    // スコア・手番
    players[0].querySelector('.p-cnt').textContent = counts.black;
    players[1].querySelector('.p-cnt').textContent = counts.white;
    players.forEach(p => p.classList.toggle('active', !over && Number(p.dataset.s) === turn));
  }

  async function animate(ms) {
    if (fast) return;
    const t0 = performance.now();
    while (performance.now() - t0 < ms) {
      const tk = token;
      draw(); await frame();
      if (tk !== token) throw ABORT;
    }
    draw();
  }

  async function pause(ms) {
    if (fast) return;
    const tk = token, t0 = performance.now();
    while (performance.now() - t0 < ms || paused) {
      await frame();
      if (tk !== token) throw ABORT;
      if (paused) { draw(); }
    }
  }

  // ---- イベントの適用 ----
  function resultText(ev) {
    const c = `黒 ${ev.black} - 白 ${ev.white}`;
    if (ev.result === 'draw') return `引き分け (${c})`;
    const s = ev.result === 'black' ? 1 : 2;
    return `${NAME[s]} ${cfg.faces[s]} の勝ち！ (${c})`;
  }

  async function applyEvent(ev) {
    if (ev.type === 'move') {
      const now = performance.now();
      const stone = ev.stone;
      board[ev.y][ev.x] = stone;
      last = [ev.x, ev.y];
      anims[ev.x + ',' + ev.y] = { type: 'pop', t0: now, dur: 180 };
      ev.flips.forEach(([fx, fy], i) => {
        board[fy][fx] = stone;
        anims[fx + ',' + fy] = { type: 'flip', from: 3 - stone, t0: now + 180 + i * 50, dur: 300 };
      });
      turn = 3 - stone;
      const total = 180 + ev.flips.length * 50 + 300;
      if (fast) { anims = {}; } else { await animate(total); }
      count();
      setStatus(`${cfg.faces[stone]} ${NAME[stone]}が (${ev.x}, ${ev.y}) に置きました`);
      draw();
      await pause(replay ? 350 : 250);
    } else if (ev.type === 'pass') {
      setStatus(`${cfg.faces[ev.stone]} ${NAME[ev.stone]}は置ける場所がないのでパスします`);
      turn = 3 - ev.stone;
      draw();
      await pause(900);
    } else if (ev.type === 'foul') {
      fouled = true;
      setStatus(`${cfg.faces[ev.stone]} ${NAME[ev.stone]}: ${ev.reason}` + (ev.hint ? '\n' + ev.hint : ''), true);
      draw();
      await pause(700);
    } else if (ev.type === 'illegal') {
      setStatus(`(${ev.x}, ${ev.y}) には置けません`, true);
    } else if (ev.type === 'end') {
      over = true;
      count();
      const foul = fouled ? statusEl.textContent + '\n→ ' : '';
      setStatus(foul + resultText(ev), fouled);
      draw();
    }
  }

  async function applyEvents(events) {
    for (const ev of events) await applyEvent(ev);
  }

  // ---- 対話モード ----
  function applyState(st) {
    legal = st.legal; humanTurn = st.human; turn = st.turn; over = st.over;
  }

  function turnMessage() {
    if (over) return;
    if (humanTurn) setStatus(`あなたの番です（${NAME[turn]}）`);
  }

  async function send(cmd, x, y) {
    busy = true; draw();
    try {
      const r = await google.colab.kernel.invokeFunction(cfg.callback, [cmd, x, y], {});
      const data = r.data['application/json'];
      if (data.init) {
        board = copy(data.init); last = null; anims = {}; count(); over = false; fouled = false;
      }
      await applyEvents(data.events);
      applyState(data.state);
      turnMessage();
    } catch (e) {
      if (e === ABORT) return;
      console.error(e);
      setStatus('Python と通信できません。セルをもう一度実行してください。', true);
    }
    busy = false; draw();
  }

  function cellAt(e) {
    const rect = canvas.getBoundingClientRect();
    const px = (e.clientX - rect.left) * (W / rect.width);
    const py = (e.clientY - rect.top) * (W / rect.height);
    const x = Math.floor((px - M) / CELL), y = Math.floor((py - M) / CELL);
    return (x >= 0 && y >= 0 && x < N && y < N) ? [x, y] : null;
  }

  function button(label, fn) {
    const b = document.createElement('button');
    b.textContent = label; b.onclick = fn; ctrl.appendChild(b);
    return b;
  }

  // ---- 再生モード ----
  async function playReplay() {
    const tk = ++token;
    board = copy(cfg.board); last = null; anims = {}; over = false; turn = 1; fouled = false;
    paused = false; fast = false; count(); draw();
    setStatus('対局開始');
    await pause(500);
    try { await applyEvents(cfg.replay); } catch (e) { if (e !== ABORT) throw e; }
    if (tk === token) { fast = false; draw(); }
  }

  if (replay) {
    canvas.style.cursor = 'default';
    const pb = button('⏸ 一時停止', () => { paused = !paused; pb.textContent = paused ? '▶ 再生' : '⏸ 一時停止'; });
    button('⏮ 最初から', () => { pb.textContent = '⏸ 一時停止'; playReplay(); });
    button('⏭ 最後まで', () => { fast = true; paused = false; });
    playReplay();
  } else {
    board = copy(cfg.board); count();
    applyState(cfg.state);
    button('🔄 はじめから', () => { if (!busy) send('reset'); });
    canvas.addEventListener('mousemove', e => { hover = cellAt(e); if (!busy) draw(); });
    canvas.addEventListener('mouseleave', () => { hover = null; if (!busy) draw(); });
    canvas.addEventListener('click', e => {
      const c = cellAt(e);
      if (!c || busy || !humanTurn || over) return;
      send('click', c[0], c[1]);
    });
    draw();
    if (humanTurn) turnMessage(); else send('start');
  }
}
