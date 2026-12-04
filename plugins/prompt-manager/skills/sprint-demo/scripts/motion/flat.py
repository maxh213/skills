"""Flat motion kit: dark navy stage, Roboto, teal accents (matches the deck's design-system colours).

Import it from a generator script next to your scene code:
    import sys; sys.path.insert(0, '<skill>/scripts/motion'); from flat import *
Every animated element takes --at (start, seconds) and often --len (duration) as CSS variables.
window.seek(t) pauses every CSS animation at time t, so cap.mjs can capture any frame exactly.
Building blocks: cap() captions, stars() background, server() cloud box, .tile .card .pill .stamp
.avatar .tick .ring .grow .cover classes, .fly/.out for flying items (set --dx/--dy), .pop/.win entrances.
"""
import random
FONT = '<link href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=swap" rel="stylesheet">'
SEEK = "<script>window.seek=t=>{document.getAnimations().forEach(a=>{a.pause();a.currentTime=t*1000});if(window.onSeek)window.onSeek(t);return new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))};</script>"
BASE = r"""
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden;background:#001127}
.stage{position:relative;width:1920px;height:1080px;overflow:hidden;font-family:'Roboto',Arial,sans-serif;color:#faf9fd;background:radial-gradient(ellipse 75% 65% at 50% 38%,#11488c 0%,#062a57 48%,#001127 100%)}
.a{position:absolute}
.title{left:96px;top:70px;opacity:0;animation:fadein .6s ease .1s both}
.title .t1{font-size:38px;font-weight:700;color:#52bbb5}
.title .t2{font-size:28px;color:#a9c7ff;margin-top:8px}
.cap{left:120px;right:120px;bottom:78px;text-align:center;font-size:54px;font-weight:500;line-height:1.25;color:#faf9fd;text-shadow:0 3px 30px rgba(0,0,0,.6);opacity:0;animation:cap var(--len) cubic-bezier(.2,.7,.2,1) var(--at) both}
@keyframes cap{0%{opacity:0;transform:translateY(26px)}12%{opacity:1;transform:none}88%{opacity:1;transform:none}100%{opacity:0;transform:translateY(-14px)}}
.star{width:4px;height:4px;border-radius:50%;background:#dfe8ff;animation:tw var(--d) ease-in-out 0s infinite alternate}
@keyframes tw{from{opacity:.12}to{opacity:.85}}
@keyframes fadein{from{opacity:0}to{opacity:1}}
.server{left:680px;top:250px;width:560px;height:330px;opacity:0;animation:srvIn 1s cubic-bezier(.2,.9,.3,1.2) var(--at) both}
@keyframes srvIn{0%{opacity:0;transform:scale(.7)}100%{opacity:1;transform:scale(1)}}
.server .glow{position:absolute;left:-60px;top:-40px;width:680px;height:420px;border-radius:50%;background:radial-gradient(closest-side,rgba(82,187,181,.55),rgba(82,187,181,0));animation:glow 1.6s ease-in-out 0s infinite alternate}
@keyframes glow{from{opacity:.3;transform:scale(.92)}to{opacity:1;transform:scale(1.06)}}
.server svg{position:absolute;left:0;top:0}
.slabel{position:absolute;left:0;right:0;top:226px;text-align:center;font-size:30px;font-weight:700;color:#faf9fd}
.slabel small{display:block;font-size:22px;font-weight:400;color:#d6e3ff;margin-top:2px}
.led{animation:blink .9s steps(2,jump-none) 0s infinite}
@keyframes blink{from{opacity:1}to{opacity:.25}}
.tile{height:96px;display:flex;align-items:center;gap:18px;padding:0 22px;background:rgba(255,255,255,.08);border:2px solid rgba(169,199,255,.4);border-radius:22px;font-size:32px;font-weight:700;opacity:0;animation:tileIn .6s cubic-bezier(.2,.8,.2,1) var(--at) both}
@keyframes tileIn{from{opacity:0;transform:translateX(-60px)}to{opacity:1;transform:none}}
.ico{width:56px;height:56px;border-radius:14px;display:flex;align-items:center;justify-content:center;flex:none}
.card{height:64px;display:flex;align-items:center;gap:14px;padding:0 20px;background:#faf9fd;color:#1a1c20;border-radius:14px;font-size:24px;font-weight:500;box-shadow:0 16px 36px rgba(0,0,0,.45);white-space:nowrap}
.card i{width:10px;height:36px;border-radius:5px;flex:none}
.fly{opacity:0;animation:fly 1.5s cubic-bezier(.55,0,.25,1) var(--at) both}
@keyframes fly{0%{opacity:0;transform:translate(0,0) scale(.85)}12%{opacity:1;transform:translate(0,0) scale(1)}78%{opacity:1;transform:translate(var(--dx),var(--dy)) scale(.5)}100%{opacity:0;transform:translate(var(--dx),var(--dy)) scale(.25)}}
.pill{height:60px;padding:0 26px;display:flex;align-items:center;gap:12px;border-radius:30px;background:#52bbb5;color:#00201e;font-size:26px;font-weight:700;white-space:nowrap;box-shadow:0 10px 28px rgba(0,0,0,.35)}
.pop{opacity:0;animation:pop .55s cubic-bezier(.3,1.7,.5,1) var(--at) both}
@keyframes pop{0%{opacity:0;transform:scale(.3)}100%{opacity:1;transform:scale(1)}}
.win{opacity:0;animation:win var(--len) cubic-bezier(.3,1.2,.5,1) var(--at) both}
@keyframes win{0%{opacity:0;transform:scale(.6)}10%{opacity:1;transform:scale(1.03)}16%{transform:scale(1)}90%{opacity:1;transform:scale(1)}100%{opacity:0;transform:scale(.97)}}
.out{opacity:0;animation:out 1.1s cubic-bezier(.5,0,.2,1) var(--at) both}
@keyframes out{0%{opacity:0;transform:translate(0,0) scale(.45)}25%{opacity:1}100%{opacity:1;transform:translate(var(--dx),var(--dy)) scale(1)}}
.stamp{border:5px solid #2f9e98;color:#1f7f7a;font-size:34px;font-weight:700;padding:4px 20px;border-radius:12px;background:#f2fbfa;white-space:nowrap;opacity:0;animation:slam .45s cubic-bezier(.3,1.5,.5,1) var(--at) both}
@keyframes slam{0%{opacity:0;transform:rotate(-8deg) scale(2.4)}100%{opacity:1;transform:rotate(-8deg) scale(1)}}
.avatar{width:104px;height:104px;border-radius:50%;background:#2a4f85;border:3px solid #a9c7ff;overflow:hidden}
.tick{width:46px;height:46px;border-radius:50%;background:#52bbb5;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 5px #062a57}
.ring{border-radius:50%;border:6px solid #a9c7ff;opacity:0;animation:ring 1.4s ease-out var(--at) var(--n,infinite) none}
@keyframes ring{0%{opacity:.8;transform:scale(1)}100%{opacity:0;transform:scale(1.7)}}
.grow{transform-origin:left center;animation:grow var(--len) ease-in-out var(--at) both}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.cover{left:0;top:0;width:1920px;height:1080px;opacity:0;animation:fadein var(--len,.5s) ease var(--at) both}
"""
TICK = '<svg viewBox="0 0 24 24" width="28" height="28"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="#00201e" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
PERSON = '<svg viewBox="0 0 104 104" width="104" height="104"><circle cx="52" cy="40" r="20" fill="#a9c7ff"/><path d="M12 108 C16 72 88 72 92 108 Z" fill="#a9c7ff"/></svg>'
I_LIST = '<svg viewBox="0 0 24 24" width="34" height="34"><path d="M4 6h1.5M4 12h1.5M4 18h1.5M9 6h11M9 12h11M9 18h11" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/></svg>'
I_CHAT = '<svg viewBox="0 0 24 24" width="34" height="34"><path d="M4 5h16v11H10l-6 4z" fill="none" stroke="#fff" stroke-width="2.2" stroke-linejoin="round"/></svg>'
I_BRANCH = '<svg viewBox="0 0 24 24" width="34" height="34" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round"><circle cx="6" cy="5" r="2.2"/><circle cx="6" cy="19" r="2.2"/><circle cx="18" cy="8" r="2.2"/><path d="M6 7.2v9.6M18 10.2c0 4.5-7 3.5-11.2 7"/></svg>'
CLOUD = '<path d="M118 305 C52 305 18 262 18 210 C18 154 62 114 120 112 C136 50 196 14 262 14 C334 14 388 58 404 118 C476 116 542 160 542 222 C542 272 498 305 442 305 Z" fill="url(#cg)" stroke="#a9c7ff" stroke-width="3"/>'
def server(at, name, sub='in Google’s cloud'):
    rack = ''.join(f'<rect x="210" y="{88+i*32}" width="140" height="24" rx="6" fill="#0b2a52"/><circle class="led" style="animation-delay:-{i*0.3}s" cx="332" cy="{100+i*32}" r="5" fill="#52bbb5"/><rect x="222" y="{97+i*32}" width="60" height="6" rx="3" fill="#2a4f85"/>' for i in range(3))
    return (f'<div class="a server" style="--at:{at}s"><div class="glow"></div><svg viewBox="0 0 560 330" width="560" height="330"><defs><linearGradient id="cg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3f7fd0"/><stop offset="1" stop-color="#1d4b8a"/></linearGradient></defs>{CLOUD}{rack}</svg>'
            f'<div class="slabel">{name}<small>{sub}</small></div></div>')
def stars(n, seed, ymax=760):
    random.seed(seed); s=''
    for _ in range(n):
        x=random.randint(20,1900); y=random.randint(20,ymax)
        if 560<x<1360 and 200<y<640: continue
        s+=f'<div class="a star" style="left:{x}px;top:{y}px;--d:{random.uniform(1.1,2.8):.2f}s;animation-delay:-{random.uniform(0,2):.2f}s"></div>'
    return s
def cap(at, ln, text): return f'<div class="a cap" style="--at:{at}s;--len:{ln}s">{text}</div>'
def page(css, body, js=''):
    """js: optional <script> defining window.onSeek=t=>{...} for counters and other text that changes with time."""
    return f'<!doctype html><html><head><meta charset="utf-8">{FONT}<style>{BASE}{css}</style></head><body><div class="stage">{body}</div>{js}{SEEK}</body></html>'



def write(path, html):
    open(path, 'w').write(html)
    return path
