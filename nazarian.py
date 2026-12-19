#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
سایت نظریان - تک فایل پایتون
اجرا: python nazarian.py
آدرس: http://localhost:8080
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json

HTML = r"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0">
<title>سایت نظریان</title>
<link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;600;800;900&display=swap" rel="stylesheet">
<style>
  :root {
    --bg: #07060f;
    --surface: #12101c;
    --surface2: #1a1729;
    --border: rgba(255,255,255,0.07);
    --text: #f4f2ff;
    --muted: #9b95b8;
    --pink: #ff2d6a;
    --orange: #ff8c32;
    --purple: #8b5cf6;
    --cyan: #22d3ee;
    --glow-pink: 0 0 60px rgba(255,45,106,0.35);
  }

  * { margin:0; padding:0; box-sizing:border-box; }

  body {
    font-family: 'Vazirmatn', system-ui, sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    overflow-x: hidden;
    position: relative;
  }

  /* Background grid + orbs */
  .bg {
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    background:
      radial-gradient(ellipse 80% 60% at 70% 10%, rgba(255,45,106,0.12), transparent),
      radial-gradient(ellipse 60% 50% at 10% 90%, rgba(139,92,246,0.12), transparent),
      radial-gradient(ellipse 50% 40% at 90% 80%, rgba(255,140,50,0.08), transparent);
  }

  .grid {
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    background-image:
      linear-gradient(rgba(255,255,255,0.015) 1px, transparent 1px),
      linear-gradient(90deg, rgba(255,255,255,0.015) 1px, transparent 1px);
    background-size: 48px 48px;
    mask-image: radial-gradient(ellipse 70% 60% at 50% 50%, black, transparent);
  }

  .wrap {
    position: relative;
    z-index: 2;
    width: 100%;
    max-width: 520px;
    padding: 2rem 1.25rem 3rem;
    text-align: center;
  }

  /* Header */
  .badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(255,45,106,0.1);
    border: 1px solid rgba(255,45,106,0.25);
    color: var(--pink);
    font-size: 0.8rem;
    font-weight: 600;
    padding: 6px 14px;
    border-radius: 999px;
    margin-bottom: 1.75rem;
    letter-spacing: 0.02em;
  }

  .badge span {
    width: 7px;
    height: 7px;
    background: var(--pink);
    border-radius: 50%;
    box-shadow: 0 0 8px var(--pink);
    animation: pulse-dot 1.6s ease infinite;
  }

  @keyframes pulse-dot {
    0%,100% { opacity:1; transform:scale(1); }
    50% { opacity:0.5; transform:scale(0.75); }
  }

  h1 {
    font-size: clamp(1.55rem, 5.2vw, 2.15rem);
    font-weight: 900;
    line-height: 1.5;
    margin-bottom: 2.25rem;
    background: linear-gradient(135deg, #fff 20%, #ff8c32 55%, #ff2d6a 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }

  /* Counter card */
  .card {
    background: linear-gradient(160deg, rgba(26,23,41,0.95), rgba(18,16,28,0.98));
    border: 1px solid var(--border);
    border-radius: 28px;
    padding: 2.4rem 1.5rem 2rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
    box-shadow:
      0 25px 50px rgba(0,0,0,0.45),
      inset 0 1px 0 rgba(255,255,255,0.04);
  }

  .card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--pink), var(--orange), var(--purple), transparent);
  }

  .card-label {
    font-size: 0.9rem;
    color: var(--muted);
    font-weight: 400;
    margin-bottom: 0.6rem;
  }

  .count {
    font-size: clamp(4.8rem, 20vw, 7.2rem);
    font-weight: 900;
    line-height: 1;
    letter-spacing: -0.02em;
    background: linear-gradient(180deg, #ffffff 0%, #ff8c32 45%, #ff2d6a 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    display: inline-block;
    transition: transform 0.15s;
  }

  .count.bump {
    animation: bump 0.4s cubic-bezier(0.34,1.56,0.64,1);
  }

  @keyframes bump {
    0%   { transform: scale(1); }
    35%  { transform: scale(1.22); }
    65%  { transform: scale(0.94); }
    100% { transform: scale(1); }
  }

  .sub {
    margin-top: 0.85rem;
    font-size: 0.85rem;
    color: var(--muted);
  }

  /* Main button */
  .btn {
    position: relative;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    width: 100%;
    max-width: 340px;
    padding: 1.2rem 2rem;
    border: none;
    border-radius: 999px;
    font-family: inherit;
    font-size: 1.3rem;
    font-weight: 800;
    color: #fff;
    cursor: pointer;
    background: linear-gradient(135deg, #ff2d6a 0%, #ff5e3a 50%, #ff8c32 100%);
    box-shadow:
      0 12px 32px rgba(255,45,106,0.4),
      0 0 0 0 rgba(255,45,106,0.3);
    transition: transform 0.18s, box-shadow 0.18s;
    overflow: hidden;
    -webkit-tap-highlight-color: transparent;
    user-select: none;
  }

  .btn::after {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(105deg, transparent 40%, rgba(255,255,255,0.22) 50%, transparent 60%);
    transform: translateX(-120%);
    transition: transform 0.55s;
  }

  .btn:hover {
    transform: translateY(-3px) scale(1.02);
    box-shadow:
      0 18px 40px rgba(255,45,106,0.5),
      0 0 0 5px rgba(255,45,106,0.12);
  }

  .btn:hover::after { transform: translateX(120%); }

  .btn:active {
    transform: translateY(1px) scale(0.98);
  }

  .btn.flash {
    animation: flash 0.45s ease;
  }

  @keyframes flash {
    0%   { box-shadow: 0 12px 32px rgba(255,45,106,0.4), 0 0 0 0 rgba(255,45,106,0.5); }
    40%  { box-shadow: 0 12px 32px rgba(255,45,106,0.4), 0 0 0 18px rgba(255,45,106,0); }
    100% { box-shadow: 0 12px 32px rgba(255,45,106,0.4), 0 0 0 0 rgba(255,45,106,0); }
  }

  .btn-icon {
    font-size: 1.45em;
    line-height: 1;
    filter: drop-shadow(0 2px 4px rgba(0,0,0,0.25));
  }

  /* Floating cocks decoration */
  .deco {
    position: fixed;
    font-size: 1.8rem;
    opacity: 0.07;
    pointer-events: none;
    z-index: 1;
    user-select: none;
  }

  /* Particles */
  .p {
    position: fixed;
    pointer-events: none;
    z-index: 100;
    font-size: 1.5rem;
    animation: fly 1s ease-out forwards;
    opacity: 0;
  }

  @keyframes fly {
    0%   { opacity:1; transform: translate(0,0) scale(1) rotate(0); }
    100% { opacity:0; transform: translate(var(--x), var(--y)) scale(0.25) rotate(var(--r)); }
  }

  /* Toast */
  .toast {
    position: fixed;
    bottom: 2.2rem;
    left: 50%;
    transform: translateX(-50%) translateY(140%);
    background: linear-gradient(135deg, #7c3aed, #ff2d6a);
    color: #fff;
    font-weight: 700;
    font-size: 0.95rem;
    padding: 0.8rem 1.5rem;
    border-radius: 999px;
    box-shadow: 0 12px 30px rgba(0,0,0,0.4);
    z-index: 200;
    transition: transform 0.4s cubic-bezier(0.34,1.56,0.64,1);
    white-space: nowrap;
  }

  .toast.on { transform: translateX(-50%) translateY(0); }

  /* Confetti canvas */
  #c {
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 50;
  }

  .foot {
    margin-top: 2.5rem;
    font-size: 0.78rem;
    color: var(--muted);
    opacity: 0.65;
  }

  @media (max-width: 480px) {
    .wrap { padding: 1.5rem 1rem 2.5rem; }
    .card { padding: 2rem 1rem 1.6rem; border-radius: 22px; }
    .btn { max-width: 100%; padding: 1.1rem 1.4rem; font-size: 1.2rem; }
  }
</style>
</head>
<body>
  <div class="bg"></div>
  <div class="grid"></div>
  <canvas id="c"></canvas>

  <!-- subtle background decorations -->
  <div class="deco" style="top:8%;right:6%;transform:rotate(25deg)">🍆</div>
  <div class="deco" style="top:18%;left:7%;transform:rotate(-20deg);font-size:1.4rem">🍆</div>
  <div class="deco" style="bottom:14%;right:10%;transform:rotate(15deg);font-size:1.5rem">🍆</div>
  <div class="deco" style="bottom:22%;left:5%;transform:rotate(-30deg)">🍆</div>
  <div class="deco" style="top:45%;right:3%;transform:rotate(40deg);font-size:1.2rem">🍆</div>
  <div class="deco" style="top:55%;left:4%;transform:rotate(-15deg);font-size:1.3rem">🍆</div>

  <div class="wrap">
    <div class="badge"><span></span> سایت نظریان</div>

    <h1>«تعداد کیر های رفته دهن نظریان»</h1>

    <div class="card">
      <div class="card-label">تا این لحظه رفته</div>
      <div class="count" id="n">۰</div>
      <div class="sub" id="sub">هنوز چیزی نرفته...</div>
    </div>

    <button class="btn" id="b" type="button">
      <span class="btn-icon">🍆</span>
      <span>یکی دیگه بفرست تو دهنش</span>
    </button>

    <div class="foot">هر کلیک ذخیره می‌شه · با رفرش از بین نمی‌ره</div>
  </div>

  <div class="toast" id="t"></div>

<script>
const KEY = 'nazarian_v2';
const nEl = document.getElementById('n');
const sub = document.getElementById('sub');
const btn = document.getElementById('b');
const toast = document.getElementById('t');
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');

let count = parseInt(localStorage.getItem(KEY) || '0', 10);

function fa(n) {
  return n.toLocaleString('fa-IR');
}

function updateSub() {
  if (count === 0) sub.textContent = 'هنوز چیزی نرفته...';
  else if (count < 10) sub.textContent = 'داره شروع می‌شه 👀';
  else if (count < 50) sub.textContent = 'نظریان داره عرق می‌کنه';
  else if (count < 100) sub.textContent = 'این دیگه زیاده‌رویـه 😂';
  else if (count < 500) sub.textContent = 'نظریان نفس نداره';
  else sub.textContent = 'اسطوره شدی 🏆';
}

nEl.textContent = fa(count);
updateSub();

function resize() {
  canvas.width = innerWidth;
  canvas.height = innerHeight;
}
resize();
addEventListener('resize', resize);

/* confetti */
let parts = [];
const colors = ['#ff2d6a','#ff8c32','#8b5cf6','#22d3ee','#facc15','#fff'];

function burst(x, y) {
  for (let i = 0; i < 32; i++) {
    parts.push({
      x, y,
      vx: (Math.random()-0.5)*16,
      vy: (Math.random()-0.85)*14 - 3,
      s: Math.random()*7+3,
      c: colors[Math.floor(Math.random()*colors.length)],
      life: 1,
      d: Math.random()*0.018+0.012,
      rot: Math.random()*360,
      rs: (Math.random()-0.5)*14
    });
  }
  if (parts.length <= 32) requestAnimationFrame(tick);
}

function tick() {
  ctx.clearRect(0,0,canvas.width,canvas.height);
  parts = parts.filter(p => {
    p.x += p.vx; p.y += p.vy; p.vy += 0.28;
    p.life -= p.d; p.rot += p.rs;
    if (p.life <= 0) return false;
    ctx.save();
    ctx.translate(p.x,p.y);
    ctx.rotate(p.rot*Math.PI/180);
    ctx.globalAlpha = p.life;
    ctx.fillStyle = p.c;
    ctx.fillRect(-p.s/2,-p.s/2,p.s,p.s*0.55);
    ctx.restore();
    return true;
  });
  if (parts.length) requestAnimationFrame(tick);
}

/* emoji fly */
const emos = ['🍆','💥','🔥','🚀','😂','🥵','⚡','💀','🎉'];

function flyEmojis(x, y) {
  for (let i = 0; i < 9; i++) {
    const el = document.createElement('div');
    el.className = 'p';
    el.textContent = emos[Math.floor(Math.random()*emos.length)];
    const dx = (Math.random()-0.5)*200;
    const dy = -90 - Math.random()*160;
    const r = (Math.random()-0.5)*420;
    el.style.setProperty('--x', dx+'px');
    el.style.setProperty('--y', dy+'px');
    el.style.setProperty('--r', r+'deg');
    el.style.left = x+'px';
    el.style.top = y+'px';
    document.body.appendChild(el);
    setTimeout(() => el.remove(), 1000);
  }
}

/* milestones */
const ms = {
  5: '۵ تا رفت 🍆',
  10: 'ده‌تایی شد!',
  25: '۲۵ تا... جدی؟',
  50: '۵۰ تا 😂 نظریان داره له می‌شه',
  100: 'صد تا! مبارکه',
  200: '۲۰۰ تا دیگه تمومه',
  500: '۵۰۰ 🏆 اسطوره',
  1000: 'هزار تا... افسانه شدی'
};

function showToast(msg) {
  toast.textContent = msg;
  toast.classList.add('on');
  setTimeout(() => toast.classList.remove('on'), 2300);
}

btn.addEventListener('click', e => {
  count++;
  localStorage.setItem(KEY, String(count));
  nEl.textContent = fa(count);
  updateSub();

  nEl.classList.remove('bump');
  void nEl.offsetWidth;
  nEl.classList.add('bump');

  btn.classList.remove('flash');
  void btn.offsetWidth;
  btn.classList.add('flash');

  const r = btn.getBoundingClientRect();
  const cx = r.left + r.width/2;
  const cy = r.top + r.height/2;

  flyEmojis(cx, cy);
  burst(cx, cy);

  if (ms[count]) showToast(ms[count]);
  else if (count % 20 === 0) showToast(fa(count) + ' تا رفت 🍆');
});
</script>
</body>
</html>
"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(HTML.encode("utf-8"))))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(HTML.encode("utf-8"))

    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {args[0]}")


if __name__ == "__main__":
    port = 8080
    server = HTTPServer(("", port), Handler)
    print("=" * 42)
    print("  سایت نظریان آماده است")
    print(f"  http://localhost:{port}")
    print("  برای توقف: Ctrl+C")
    print("=" * 42)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nسرور بسته شد.")
        server.server_close()
