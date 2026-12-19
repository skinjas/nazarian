#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from flask import Flask, request, jsonify, Response
import os
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nazarian.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            name TEXT PRIMARY KEY,
            clicks INTEGER DEFAULT 0,
            updated_at TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS meta (
            key TEXT PRIMARY KEY,
            value INTEGER DEFAULT 0
        )
    """)
    conn.execute("INSERT OR IGNORE INTO meta (key, value) VALUES ('total', 0)")
    conn.commit()
    conn.close()

init_db()

HTML = r"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>سایت نظریان</title>
<link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;600;800;900&display=swap" rel="stylesheet">
<style>
  :root {
    --bg: #05040c;
    --card: rgba(18, 14, 32, 0.85);
    --border: rgba(255,255,255,0.08);
    --text: #f5f3ff;
    --muted: #a39bbf;
    --pink: #ff2d6a;
    --orange: #ff8c32;
    --purple: #9b5de5;
    --cyan: #00f5d4;
  }

  * { margin:0; padding:0; box-sizing:border-box; }

  body {
    font-family: 'Vazirmatn', system-ui, sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
    overflow-x: hidden;
    position: relative;
  }

  /* Animated background canvas */
  #bgCanvas {
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
  }

  .overlay {
    position: fixed;
    inset: 0;
    z-index: 1;
    background:
      radial-gradient(ellipse 90% 70% at 50% -10%, rgba(255,45,106,0.18), transparent 60%),
      radial-gradient(ellipse 70% 50% at 100% 100%, rgba(155,93,229,0.12), transparent),
      radial-gradient(ellipse 60% 40% at 0% 80%, rgba(255,140,50,0.08), transparent);
    pointer-events: none;
  }

  .page {
    position: relative;
    z-index: 2;
    max-width: 560px;
    margin: 0 auto;
    padding: 1.5rem 1.1rem 3rem;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }

  /* Name Modal */
  .modal {
    position: fixed;
    inset: 0;
    z-index: 1000;
    background: rgba(5,4,12,0.92);
    backdrop-filter: blur(12px);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 1.5rem;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.35s;
  }
  .modal.show {
    opacity: 1;
    pointer-events: auto;
  }
  .modal-box {
    background: linear-gradient(160deg, #1a1529, #0f0c1a);
    border: 1px solid var(--border);
    border-radius: 24px;
    padding: 2.2rem 1.6rem;
    width: 100%;
    max-width: 380px;
    text-align: center;
    box-shadow: 0 30px 60px rgba(0,0,0,0.5);
    transform: scale(0.92);
    transition: transform 0.35s cubic-bezier(0.34,1.4,0.64,1);
  }
  .modal.show .modal-box { transform: scale(1); }
  .modal h2 {
    font-size: 1.45rem;
    font-weight: 900;
    margin-bottom: 0.5rem;
    background: linear-gradient(135deg, #fff, var(--orange));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .modal p {
    color: var(--muted);
    font-size: 0.9rem;
    margin-bottom: 1.5rem;
    line-height: 1.6;
  }
  .modal input {
    width: 100%;
    padding: 0.95rem 1.1rem;
    border-radius: 14px;
    border: 1px solid var(--border);
    background: rgba(255,255,255,0.05);
    color: var(--text);
    font-family: inherit;
    font-size: 1.05rem;
    text-align: center;
    outline: none;
    transition: border 0.2s;
    margin-bottom: 1.1rem;
  }
  .modal input:focus { border-color: var(--pink); }
  .modal input::placeholder { color: #666; }
  .modal-btn {
    width: 100%;
    padding: 0.95rem;
    border: none;
    border-radius: 14px;
    background: linear-gradient(135deg, var(--pink), var(--orange));
    color: #fff;
    font-family: inherit;
    font-size: 1.1rem;
    font-weight: 800;
    cursor: pointer;
    transition: transform 0.15s, box-shadow 0.15s;
  }
  .modal-btn:hover { transform: translateY(-2px); box-shadow: 0 10px 25px rgba(255,45,106,0.4); }
  .modal-btn:active { transform: scale(0.98); }

  /* Header */
  .header {
    text-align: center;
    margin-bottom: 1.6rem;
  }
  .badge {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background: rgba(255,45,106,0.12);
    border: 1px solid rgba(255,45,106,0.3);
    color: var(--pink);
    font-size: 0.78rem;
    font-weight: 700;
    padding: 5px 12px;
    border-radius: 999px;
    margin-bottom: 1.1rem;
  }
  .badge i {
    width: 6px; height: 6px;
    background: var(--pink);
    border-radius: 50%;
    box-shadow: 0 0 8px var(--pink);
    animation: blink 1.4s infinite;
  }
  @keyframes blink {
    0%,100% { opacity:1; }
    50% { opacity:0.35; }
  }
  h1 {
    font-size: clamp(1.4rem, 5vw, 1.95rem);
    font-weight: 900;
    line-height: 1.45;
    background: linear-gradient(135deg, #fff 10%, var(--orange) 50%, var(--pink) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }

  /* Stats row */
  .stats {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.75rem;
    margin-bottom: 1.25rem;
  }
  .stat {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 1rem 0.8rem;
    text-align: center;
    backdrop-filter: blur(10px);
  }
  .stat-label {
    font-size: 0.75rem;
    color: var(--muted);
    margin-bottom: 0.35rem;
  }
  .stat-val {
    font-size: 1.6rem;
    font-weight: 900;
    background: linear-gradient(180deg, #fff, var(--orange));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .stat-val.big {
    font-size: clamp(3.8rem, 16vw, 5.5rem);
    line-height: 1;
  }

  /* Main counter card */
  .main-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 26px;
    padding: 1.8rem 1.2rem 1.5rem;
    text-align: center;
    margin-bottom: 1.3rem;
    position: relative;
    overflow: hidden;
    backdrop-filter: blur(12px);
    box-shadow: 0 20px 50px rgba(0,0,0,0.35);
  }
  .main-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--pink), var(--orange), var(--purple), transparent);
  }
  .main-label {
    font-size: 0.85rem;
    color: var(--muted);
    margin-bottom: 0.4rem;
  }
  .global-count {
    font-size: clamp(4rem, 18vw, 6rem);
    font-weight: 900;
    line-height: 1;
    background: linear-gradient(180deg, #fff 0%, var(--orange) 45%, var(--pink) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    display: inline-block;
  }
  .global-count.bump {
    animation: bump 0.4s cubic-bezier(0.34,1.56,0.64,1);
  }
  @keyframes bump {
    0% { transform: scale(1); }
    40% { transform: scale(1.18); }
    70% { transform: scale(0.94); }
    100% { transform: scale(1); }
  }
  .user-line {
    margin-top: 0.7rem;
    font-size: 0.88rem;
    color: var(--muted);
  }
  .user-line b { color: var(--cyan); }

  /* Big button */
  .btn {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    width: 100%;
    padding: 1.15rem;
    border: none;
    border-radius: 999px;
    font-family: inherit;
    font-size: 1.25rem;
    font-weight: 800;
    color: #fff;
    cursor: pointer;
    background: linear-gradient(135deg, #ff2d6a 0%, #ff5e3a 45%, #ff8c32 100%);
    box-shadow: 0 12px 35px rgba(255,45,106,0.4);
    transition: transform 0.18s, box-shadow 0.18s;
    position: relative;
    overflow: hidden;
    margin-bottom: 1.5rem;
    -webkit-tap-highlight-color: transparent;
    user-select: none;
  }
  .btn::after {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(105deg, transparent 40%, rgba(255,255,255,0.2) 50%, transparent 60%);
    transform: translateX(-120%);
    transition: transform 0.5s;
  }
  .btn:hover {
    transform: translateY(-3px) scale(1.02);
    box-shadow: 0 18px 45px rgba(255,45,106,0.5);
  }
  .btn:hover::after { transform: translateX(120%); }
  .btn:active { transform: scale(0.97); }
  .btn.flash { animation: flash 0.45s ease; }
  @keyframes flash {
    0% { box-shadow: 0 12px 35px rgba(255,45,106,0.4), 0 0 0 0 rgba(255,45,106,0.5); }
    50% { box-shadow: 0 12px 35px rgba(255,45,106,0.4), 0 0 0 20px rgba(255,45,106,0); }
    100% { box-shadow: 0 12px 35px rgba(255,45,106,0.4), 0 0 0 0 rgba(255,45,106,0); }
  }
  .btn-icon { font-size: 1.4em; }

  /* Leaderboard */
  .lb {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 22px;
    padding: 1.3rem 1rem;
    backdrop-filter: blur(10px);
  }
  .lb-title {
    font-size: 1rem;
    font-weight: 800;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
  }
  .lb-list {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }
  .lb-row {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding: 0.65rem 0.8rem;
    border-radius: 14px;
    background: rgba(255,255,255,0.03);
    transition: background 0.2s;
  }
  .lb-row:hover { background: rgba(255,255,255,0.06); }
  .lb-row.me {
    background: rgba(255,45,106,0.12);
    border: 1px solid rgba(255,45,106,0.25);
  }
  .lb-rank {
    width: 26px;
    height: 26px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.8rem;
    font-weight: 800;
    flex-shrink: 0;
  }
  .lb-rank.gold { background: linear-gradient(135deg,#fbbf24,#f59e0b); color:#000; }
  .lb-rank.silver { background: linear-gradient(135deg,#e2e8f0,#94a3b8); color:#000; }
  .lb-rank.bronze { background: linear-gradient(135deg,#f97316,#c2410c); color:#fff; }
  .lb-rank.normal { background: rgba(255,255,255,0.08); color: var(--muted); }
  .lb-name {
    flex: 1;
    font-weight: 600;
    font-size: 0.92rem;
    text-align: right;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .lb-score {
    font-weight: 800;
    font-size: 0.95rem;
    color: var(--orange);
  }

  /* Particles & toast */
  .particle {
    position: fixed;
    pointer-events: none;
    z-index: 500;
    font-size: 1.4rem;
    animation: fly 0.95s ease-out forwards;
  }
  @keyframes fly {
    0% { opacity:1; transform: translate(0,0) scale(1) rotate(0); }
    100% { opacity:0; transform: translate(var(--x),var(--y)) scale(0.2) rotate(var(--r)); }
  }
  .toast {
    position: fixed;
    bottom: 1.8rem;
    left: 50%;
    transform: translateX(-50%) translateY(150%);
    background: linear-gradient(135deg, #7c3aed, var(--pink));
    color: #fff;
    font-weight: 700;
    font-size: 0.92rem;
    padding: 0.75rem 1.4rem;
    border-radius: 999px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.4);
    z-index: 600;
    transition: transform 0.4s cubic-bezier(0.34,1.4,0.64,1);
    white-space: nowrap;
  }
  .toast.show { transform: translateX(-50%) translateY(0); }

  .change-name {
    margin-top: 1.2rem;
    text-align: center;
    font-size: 0.78rem;
    color: var(--muted);
    cursor: pointer;
    opacity: 0.7;
  }
  .change-name:hover { opacity: 1; text-decoration: underline; }

  @media (max-width: 480px) {
    .page { padding: 1.2rem 0.9rem 2.5rem; }
    .stats { gap: 0.55rem; }
    .stat-val { font-size: 1.35rem; }
  }
</style>
</head>
<body>
  <canvas id="bgCanvas"></canvas>
  <div class="overlay"></div>

  <!-- Name Modal -->
  <div class="modal" id="nameModal">
    <div class="modal-box">
      <h2>اسمت چیه جنده‌کیر؟</h2>
      <p>بگو کی هستی تا بدونیم کی بیشتر کیر کرده دهن ممد نظریان</p>
      <input type="text" id="nameInput" placeholder="اسم مستعارت رو بنویس..." maxlength="20" autocomplete="off">
      <button class="modal-btn" id="nameBtn">بزن بریم کیر کنیم</button>
    </div>
  </div>

  <div class="page">
    <div class="header">
      <div class="badge"><i></i> دهن ممد نظریان</div>
      <h1>تعداد کیرهای رفته تو دهن ممد نظریان</h1>
    </div>

    <div class="stats">
      <div class="stat">
        <div class="stat-label">کیرهای تو</div>
        <div class="stat-val" id="myCount">۰</div>
      </div>
      <div class="stat">
        <div class="stat-label">رتبه‌ات</div>
        <div class="stat-val" id="myRank">—</div>
      </div>
    </div>

    <div class="main-card">
      <div class="main-label">کل کیرهای رفته تو دهنش</div>
      <div class="global-count" id="globalCount">۰</div>
      <div class="user-line">داری به اسم <b id="displayName">...</b> کیر می‌کنی</div>
    </div>

    <button class="btn" id="clickBtn">
      <span class="btn-icon">🍆</span>
      <span>بکن تو دهن نظریان</span>
    </button>

    <div class="lb">
      <div class="lb-title">🏆 کی بیشتر کیر کرده دهنش</div>
      <div class="lb-list" id="lbList">
        <div style="text-align:center;color:var(--muted);padding:1rem;font-size:0.9rem;">داره لود می‌شه...</div>
      </div>
    </div>

    <div class="change-name" id="changeName">تغییر اسم</div>
  </div>

  <div class="toast" id="toast"></div>

<script>
const NAME_KEY = 'nazarian_name';
const nameModal = document.getElementById('nameModal');
const nameInput = document.getElementById('nameInput');
const nameBtn = document.getElementById('nameBtn');
const displayName = document.getElementById('displayName');
const myCountEl = document.getElementById('myCount');
const myRankEl = document.getElementById('myRank');
const globalCountEl = document.getElementById('globalCount');
const clickBtn = document.getElementById('clickBtn');
const lbList = document.getElementById('lbList');
const toastEl = document.getElementById('toast');
const changeNameBtn = document.getElementById('changeName');

let myName = localStorage.getItem(NAME_KEY) || '';
let myClicks = 0;
let globalTotal = 0;

function fa(n) {
  return Number(n).toLocaleString('fa-IR');
}

function showToast(msg) {
  toastEl.textContent = msg;
  toastEl.classList.add('show');
  setTimeout(() => toastEl.classList.remove('show'), 2200);
}

/* ---------- Name handling ---------- */
function openModal() {
  nameModal.classList.add('show');
  setTimeout(() => nameInput.focus(), 300);
}
function closeModal() {
  nameModal.classList.remove('show');
}

if (!myName) {
  openModal();
} else {
  displayName.textContent = myName;
  loadData();
}

nameBtn.addEventListener('click', submitName);
nameInput.addEventListener('keydown', e => { if (e.key === 'Enter') submitName(); });

function submitName() {
  const n = nameInput.value.trim().slice(0, 20);
  if (!n || n.length < 2) {
    nameInput.style.borderColor = '#ff2d6a';
    return;
  }
  myName = n;
  localStorage.setItem(NAME_KEY, myName);
  displayName.textContent = myName;
  closeModal();
  loadData();
}

changeNameBtn.addEventListener('click', () => {
  nameInput.value = myName;
  openModal();
});

/* ---------- API ---------- */
async function loadData() {
  try {
    const res = await fetch('/api/leaderboard?name=' + encodeURIComponent(myName));
    const data = await res.json();
    globalTotal = data.total;
    myClicks = data.my_clicks || 0;
    globalCountEl.textContent = fa(globalTotal);
    myCountEl.textContent = fa(myClicks);
    myRankEl.textContent = data.my_rank ? fa(data.my_rank) : '—';
    renderLeaderboard(data.leaderboard || []);
  } catch (e) {
    console.error(e);
  }
}

function renderLeaderboard(list) {
  if (!list.length) {
    lbList.innerHTML = '<div style="text-align:center;color:var(--muted);padding:1rem;">هنوز کسی کیر نکرده 😂</div>';
    return;
  }
  lbList.innerHTML = list.map((u, i) => {
    let rankClass = 'normal';
    if (i === 0) rankClass = 'gold';
    else if (i === 1) rankClass = 'silver';
    else if (i === 2) rankClass = 'bronze';
    const isMe = u.name === myName ? ' me' : '';
    return `
      <div class="lb-row${isMe}">
        <div class="lb-rank ${rankClass}">${i + 1}</div>
        <div class="lb-name">${escapeHtml(u.name)}${isMe ? ' (تو)' : ''}</div>
        <div class="lb-score">${fa(u.clicks)}</div>
      </div>`;
  }).join('');
}

function escapeHtml(t) {
  const d = document.createElement('div');
  d.textContent = t;
  return d.innerHTML;
}

/* ---------- Click ---------- */
const toasts = [
  'رفت تو دهنش 🍆',
  'نظریان داره خفه می‌شه',
  'یکی دیگه کیر خورد',
  'ممد جون صدات کرد؟',
  'دهنش پر شد',
  'بیشتر بکن جنده',
  'نظریان عاشق کیره',
  'این یکی حسابی رفت'
];

clickBtn.addEventListener('click', async () => {
  if (!myName) { openModal(); return; }

  // optimistic UI
  myClicks++;
  globalTotal++;
  myCountEl.textContent = fa(myClicks);
  globalCountEl.textContent = fa(globalTotal);
  globalCountEl.classList.remove('bump');
  void globalCountEl.offsetWidth;
  globalCountEl.classList.add('bump');
  clickBtn.classList.remove('flash');
  void clickBtn.offsetWidth;
  clickBtn.classList.add('flash');

  // effects
  const r = clickBtn.getBoundingClientRect();
  spawnParticles(r.left + r.width/2, r.top + r.height/2);

  if (myClicks % 10 === 0) {
    showToast(toasts[Math.floor(Math.random() * toasts.length)] + ' · ' + fa(myClicks));
  }

  // send to server
  try {
    const res = await fetch('/api/click', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: myName })
    });
    const data = await res.json();
    if (data.ok) {
      globalTotal = data.total;
      myClicks = data.my_clicks;
      globalCountEl.textContent = fa(globalTotal);
      myCountEl.textContent = fa(myClicks);
      myRankEl.textContent = data.my_rank ? fa(data.my_rank) : '—';
      renderLeaderboard(data.leaderboard || []);
    }
  } catch (e) {
    console.error(e);
  }
});

/* ---------- Particles ---------- */
function spawnParticles(x, y) {
  const emos = ['🍆','💦','🔥','💀','🥵','💥','🤮','😂'];
  for (let i = 0; i < 10; i++) {
    const el = document.createElement('div');
    el.className = 'particle';
    el.textContent = emos[Math.floor(Math.random() * emos.length)];
    const dx = (Math.random() - 0.5) * 220;
    const dy = -100 - Math.random() * 150;
    const rot = (Math.random() - 0.5) * 400;
    el.style.left = x + 'px';
    el.style.top = y + 'px';
    el.style.setProperty('--x', dx + 'px');
    el.style.setProperty('--y', dy + 'px');
    el.style.setProperty('--r', rot + 'deg');
    document.body.appendChild(el);
    setTimeout(() => el.remove(), 950);
  }
}

/* ---------- Animated Background ---------- */
const canvas = document.getElementById('bgCanvas');
const ctx = canvas.getContext('2d');
let w, h, particles = [];

function resize() {
  w = canvas.width = innerWidth;
  h = canvas.height = innerHeight;
}
resize();
addEventListener('resize', resize);

class Particle {
  constructor() { this.reset(true); }
  reset(init) {
    this.x = Math.random() * w;
    this.y = init ? Math.random() * h : h + 10;
    this.size = Math.random() * 2.2 + 0.6;
    this.speed = Math.random() * 0.6 + 0.2;
    this.opacity = Math.random() * 0.4 + 0.1;
    this.color = Math.random() > 0.6 ? '255,45,106' : (Math.random() > 0.5 ? '155,93,229' : '255,140,50');
  }
  update() {
    this.y -= this.speed;
    if (this.y < -10) this.reset(false);
  }
  draw() {
    ctx.beginPath();
    ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
    ctx.fillStyle = `rgba(${this.color},${this.opacity})`;
    ctx.fill();
  }
}

for (let i = 0; i < 70; i++) particles.push(new Particle());

function animateBg() {
  ctx.clearRect(0, 0, w, h);
  particles.forEach(p => { p.update(); p.draw(); });
  requestAnimationFrame(animateBg);
}
animateBg();

// auto refresh leaderboard every 15s
setInterval(() => { if (myName) loadData(); }, 15000);
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return Response(HTML, mimetype="text/html; charset=utf-8")

@app.route("/api/leaderboard")
def leaderboard():
    name = request.args.get("name", "").strip()[:20]
    conn = get_db()
    total = conn.execute("SELECT value FROM meta WHERE key='total'").fetchone()["value"]
    rows = conn.execute(
        "SELECT name, clicks FROM users ORDER BY clicks DESC, updated_at ASC LIMIT 15"
    ).fetchall()
    board = [{"name": r["name"], "clicks": r["clicks"]} for r in rows]

    my_clicks = 0
    my_rank = None
    if name:
        row = conn.execute("SELECT clicks FROM users WHERE name=?", (name,)).fetchone()
        if row:
            my_clicks = row["clicks"]
            # rank
            rank_row = conn.execute(
                "SELECT COUNT(*)+1 as rank FROM users WHERE clicks > ?", (my_clicks,)
            ).fetchone()
            my_rank = rank_row["rank"]
    conn.close()
    return jsonify({
        "total": total,
        "leaderboard": board,
        "my_clicks": my_clicks,
        "my_rank": my_rank
    })

@app.route("/api/click", methods=["POST"])
def click():
    data = request.get_json(force=True, silent=True) or {}
    name = str(data.get("name", "")).strip()[:20]
    if not name or len(name) < 2:
        return jsonify({"ok": False, "error": "invalid name"}), 400

    conn = get_db()
    now = datetime.utcnow().isoformat()

    # upsert user
    conn.execute("""
        INSERT INTO users (name, clicks, updated_at) VALUES (?, 1, ?)
        ON CONFLICT(name) DO UPDATE SET
            clicks = clicks + 1,
            updated_at = excluded.updated_at
    """, (name, now))

    # increment total
    conn.execute("UPDATE meta SET value = value + 1 WHERE key='total'")
    conn.commit()

    total = conn.execute("SELECT value FROM meta WHERE key='total'").fetchone()["value"]
    my_row = conn.execute("SELECT clicks FROM users WHERE name=?", (name,)).fetchone()
    my_clicks = my_row["clicks"]

    rank_row = conn.execute(
        "SELECT COUNT(*)+1 as rank FROM users WHERE clicks > ?", (my_clicks,)
    ).fetchone()
    my_rank = rank_row["rank"]

    rows = conn.execute(
        "SELECT name, clicks FROM users ORDER BY clicks DESC, updated_at ASC LIMIT 15"
    ).fetchall()
    board = [{"name": r["name"], "clicks": r["clicks"]} for r in rows]
    conn.close()

    return jsonify({
        "ok": True,
        "total": total,
        "my_clicks": my_clicks,
        "my_rank": my_rank,
        "leaderboard": board
    })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
