"""Cinematic motion kit: sky-to-horizon gradient, perspective floor, drifting clouds, film grain,
a white monolith "server", 3D paper cards, a blue selection box with a label chip, and Newsreader
headlines that rise word by word (Geist for body text, Geist Mono for HUD labels).

    import sys; sys.path.insert(0, '<skill>/scripts/motion'); from cinematic import *
    body = base(dur, seed, 'HUD LEFT', at_mono, 'HUD RIGHT') + headline('Text.', at, end, 'sub', subat) + ...
    write('scene.html', page(body, dur))   # needs noise.png next to the html: run make_noise(dir)
Keep headlines short: at 88px they wrap past two lines and run into the monolith; pass cls or
override .hlw{width:..} .hl{font-size:..} for long ones. Encode with crf ~29: the grain bloats files.
"""
import os, random
FONT='<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&display=swap" rel="stylesheet">'
SEEK="<script>window.seek=t=>{document.getAnimations().forEach(a=>{a.pause();a.currentTime=t*1000});if(window.onSeek)window.onSeek(t);return new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))};</script>"
CSS=r"""
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden;background:#c9d6e6}
.stage{position:relative;width:1920px;height:1080px;overflow:hidden;font-family:'Geist',Arial,sans-serif;color:#10182a;background:linear-gradient(180deg,#4f7cc2 0%,#86a9dc 28%,#c4d6ee 50%,#eedccb 61%,#e8d3c0 62.8%,#aab0bb 63%,#949ba7 100%)}
.a{position:absolute}
.world{position:absolute;inset:0;transform-origin:50% 62%;animation:cam var(--dur) ease-in-out 0s both}
@keyframes cam{from{transform:scale(1.05) translateX(24px)}to{transform:scale(1) translateX(-24px)}}
.floorwrap{position:absolute;left:0;top:680px;width:1920px;height:400px;perspective:700px;perspective-origin:50% 0;overflow:hidden}
.floor{position:absolute;left:-1600px;top:0;width:5120px;height:1600px;transform-origin:50% 0;transform:rotateX(80deg);background-image:linear-gradient(90deg,rgba(255,255,255,.35) 2px,transparent 2px),linear-gradient(0deg,rgba(255,255,255,.35) 2px,transparent 2px);background-size:160px 160px;animation:floorrun 30s linear 0s infinite;-webkit-mask-image:linear-gradient(180deg,transparent 0%,#000 18%)}
@keyframes floorrun{from{background-position:0 0}to{background-position:0 1600px}}
.haze{left:0;top:600px;width:1920px;height:170px;background:linear-gradient(180deg,rgba(238,220,203,0),rgba(238,220,203,.85) 50%,rgba(238,220,203,0))}
.cloud{border-radius:50%;background:#fff;filter:blur(28px);opacity:.75;animation:drift var(--d) linear 0s infinite}
@keyframes drift{from{transform:translateX(0)}to{transform:translateX(var(--dx))}}
.grain{inset:0;background:url(noise.png);opacity:.07;mix-blend-mode:overlay;animation:grain .5s steps(5) 0s infinite;pointer-events:none}
@keyframes grain{0%{background-position:0 0}20%{background-position:-60px 40px}40%{background-position:80px -30px}60%{background-position:-20px -90px}80%{background-position:50px 70px}100%{background-position:0 0}}
.vig{inset:0;background:radial-gradient(ellipse 75% 70% at 50% 46%,rgba(0,0,0,0) 60%,rgba(10,20,40,.32) 100%);pointer-events:none}
.hud{font-family:'Geist Mono',monospace;font-size:21px;letter-spacing:1.5px;color:#2e3a52;text-transform:uppercase;opacity:0;animation:fadein .6s ease .2s both}
@keyframes fadein{from{opacity:0}to{opacity:1}}
.hlw{left:118px;top:108px;width:1200px;animation:hout .55s ease var(--end) both}
.hl{font-family:'Newsreader',Georgia,serif;font-size:88px;line-height:1.04;letter-spacing:-1.2px;color:#10182a;font-weight:400}
.hl .w{display:inline-block;opacity:0;margin-right:.21em;animation:wrise .8s cubic-bezier(.2,.75,.2,1) var(--at) both}
@keyframes wrise{from{opacity:0;transform:translateY(46px);filter:blur(12px)}to{opacity:1;transform:none;filter:blur(0)}}
@keyframes hout{from{opacity:1;filter:blur(0);transform:none}to{opacity:0;filter:blur(10px);transform:translateY(-14px)}}
.sub{font-size:32px;line-height:1.35;color:#2b3446;margin-top:22px;width:620px;opacity:0;animation:blurin .9s ease var(--at) both}
@keyframes blurin{from{opacity:0;filter:blur(10px)}to{opacity:1;filter:blur(0)}}
.mono{position:absolute;left:820px;top:300px;width:280px;height:380px;opacity:0;animation:monoin 1.2s cubic-bezier(.2,.8,.2,1) var(--at) both}
@keyframes monoin{from{opacity:0;transform:translateY(160px)}to{opacity:1;transform:none}}
.mf{position:absolute;left:0;top:0;width:280px;height:380px;border-radius:4px;background:linear-gradient(100deg,#fbfbfa,#e9ecf0 70%,#dde1e7);box-shadow:inset 0 0 0 1px rgba(255,255,255,.6)}
.ms{position:absolute;left:280px;top:-26px;width:64px;height:380px;background:linear-gradient(180deg,#cdd3dc,#b6bdc8);transform:skewY(-22deg);transform-origin:0 100%}
.mt{position:absolute;left:0;top:-26px;width:280px;height:26px;background:#fdfdfd;transform:skewX(-68deg);transform-origin:0 100%}
.led{position:absolute;left:40px;width:200px;height:6px;border-radius:3px;background:#52bbb5;box-shadow:0 0 18px 4px rgba(82,187,181,.7);animation:ledp 1.8s ease-in-out 0s infinite alternate}
@keyframes ledp{from{opacity:.35}to{opacity:1}}
.mshadow{position:absolute;left:760px;top:664px;width:440px;height:46px;border-radius:50%;background:rgba(30,40,60,.35);filter:blur(14px);opacity:0;animation:fadein 1.2s ease var(--at) both}
.mrefl{position:absolute;left:820px;top:684px;width:280px;height:200px;background:linear-gradient(180deg,rgba(255,255,255,.35),rgba(255,255,255,0));opacity:0;animation:fadein 1.2s ease var(--at) both}
.selw{animation:hout .45s ease var(--end) both}
.sel{position:absolute;border:2px solid #2b5cff;opacity:0;animation:selin .5s cubic-bezier(.2,.8,.2,1) var(--at) both}
@keyframes selin{from{opacity:0;transform:scale(1.07)}to{opacity:1;transform:none}}
.sel i{position:absolute;width:13px;height:13px;background:#fff;border:2px solid #2b5cff}
.sel i:nth-child(1){left:-8px;top:-8px}.sel i:nth-child(2){right:-8px;top:-8px}.sel i:nth-child(3){left:-8px;bottom:-8px}.sel i:nth-child(4){right:-8px;bottom:-8px}
.sel b{position:absolute;left:-2px;top:-40px;background:#2b5cff;color:#fff;font-family:'Geist Mono',monospace;font-weight:500;font-size:20px;letter-spacing:.5px;padding:5px 12px;white-space:nowrap}
.space{position:absolute;inset:0;perspective:1300px;perspective-origin:960px 470px}
.paper{position:absolute;left:770px;top:442px;width:380px;height:96px;background:#fbfbfa;border-radius:6px;box-shadow:0 18px 40px rgba(20,30,50,.28);padding:16px 22px;opacity:0}
.paper .k{font-family:'Geist Mono',monospace;font-size:17px;letter-spacing:1.2px;color:#5a6478;text-transform:uppercase}
.paper .t{font-family:'Newsreader',Georgia,serif;font-size:30px;color:#10182a;margin-top:2px;white-space:nowrap}
.paper .dot{position:absolute;right:18px;top:18px;width:14px;height:14px;border-radius:50%}
.fly{animation:fly3d 2.6s cubic-bezier(.45,0,.25,1) var(--at) both}
@keyframes fly3d{0%{opacity:0;transform:translate3d(var(--sx),var(--sy),-1700px) rotateY(32deg)}18%{opacity:1}52%{transform:translate3d(var(--mx),var(--my),0) rotateY(10deg)}70%{transform:translate3d(var(--mx),var(--my),0) rotateY(0)}100%{opacity:0;transform:translate3d(0,0,-600px) scale(.5)}}
.fall{animation:fall3d 3s cubic-bezier(.45,0,.3,1) var(--at) both}
@keyframes fall3d{0%{opacity:0;transform:translate3d(var(--sx),var(--sy),-1700px) rotateY(32deg)}18%{opacity:1}45%{transform:translate3d(var(--mx),var(--my),0) rotateY(0)}62%{transform:translate3d(var(--mx),var(--my),0) rotateZ(0)}100%{opacity:0;transform:translate3d(calc(var(--mx) - 60px),calc(var(--my) + 560px),0) rotateZ(-40deg)}}
.sheetw{animation:hout .5s ease var(--end) both}
.sheet{position:absolute;background:#fbfbfa;border-radius:8px;box-shadow:0 30px 70px rgba(20,30,50,.35);padding:38px 46px;opacity:0;animation:sheetin 1s cubic-bezier(.2,.8,.2,1) var(--at) both}
@keyframes sheetin{from{opacity:0;transform:perspective(1300px) translate3d(0,40px,-700px) rotateX(10deg)}to{opacity:1;transform:none}}
.sheet .k{font-family:'Geist Mono',monospace;font-size:19px;letter-spacing:1.4px;color:#5a6478;text-transform:uppercase}
.sheet h3{font-family:'Newsreader',Georgia,serif;font-weight:400;font-size:52px;line-height:1.1;margin:6px 0 20px}
.row{display:flex;align-items:center;height:62px;border-top:1px solid #e3e5ea;position:relative}
.row .l{width:330px;font-size:32px}
.row .st{position:absolute;left:340px;font-family:'Geist Mono',monospace;font-size:20px;letter-spacing:1px}
.row .wk{color:#8a93a6;animation:hout .3s ease var(--end) both}
.row .ok{color:#2b5cff;opacity:0;animation:pop .45s cubic-bezier(.3,1.6,.5,1) var(--at) both}
.row .bar{position:absolute;left:0;bottom:-1px;height:2px;background:#2b5cff;width:100%;transform-origin:left;transform:scaleX(0);animation:grow var(--len) linear var(--at) both}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes pop{0%{opacity:0;transform:scale(.4)}100%{opacity:1;transform:scale(1)}}
.pop{opacity:0;animation:pop .55s cubic-bezier(.3,1.6,.5,1) var(--at) both}
.ph{border-radius:50%;object-fit:cover;border:5px solid #fbfbfa;box-shadow:0 16px 40px rgba(20,30,50,.35)}
.pname{font-size:28px;font-weight:500;color:#10182a;white-space:nowrap}
.tk{width:40px;height:40px;border-radius:50%;background:#2b5cff;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 4px #fbfbfa}
.chip{background:#2b5cff;color:#fff;font-family:'Geist Mono',monospace;font-weight:500;font-size:26px;letter-spacing:1px;padding:8px 18px;white-space:nowrap;opacity:0;animation:slam .5s cubic-bezier(.3,1.5,.5,1) var(--at) both}
@keyframes slam{0%{opacity:0;transform:scale(2.2) rotate(-4deg)}100%{opacity:1;transform:rotate(-4deg)}}
.cover{inset:0;opacity:0;animation:fadein .7s ease var(--at) both}
.endhl{left:0;right:0;top:330px;text-align:center}
.endhl .hl{color:#faf9fd;font-size:96px}
.runp{left:820px;top:600px;width:280px;height:96px;border-radius:48px;background:#2b5cff;color:#fff;font-size:40px;font-weight:600;display:flex;align-items:center;justify-content:center;gap:14px;box-shadow:0 0 60px rgba(43,92,255,.6)}
.ring{border-radius:60px;border:4px solid #a9c7ff;opacity:0;animation:ring 1.6s ease-out var(--at) var(--n,infinite) none}
@keyframes ring{0%{opacity:.8;transform:scale(1)}100%{opacity:0;transform:scale(1.35,1.6)}}
.pill{background:#fbfbfa;border-radius:40px;padding:14px 26px 14px 16px;display:flex;align-items:center;gap:14px;font-size:30px;box-shadow:0 14px 34px rgba(20,30,50,.28);white-space:nowrap}
.scan{position:absolute;top:0;width:4px;height:100%;background:#2b5cff;box-shadow:0 0 24px 6px rgba(43,92,255,.5);opacity:0;animation:scan 1.2s ease-in-out var(--at) both}
@keyframes scan{0%{opacity:0;left:0}10%{opacity:1}90%{opacity:1}100%{opacity:0;left:100%}}
.note{position:absolute;background:#fbfbfa;border-radius:8px;box-shadow:0 18px 44px rgba(20,30,50,.3);padding:20px 26px;opacity:0}
.note h5{font-family:'Newsreader',Georgia,serif;font-weight:400;font-size:32px;margin-bottom:10px}
.note u{display:block;height:10px;border-radius:5px;background:#c7d3f5;margin-top:10px;transform-origin:left;transform:scaleX(0);animation:grow .45s ease var(--at) both;text-decoration:none}
"""
TICK='<svg viewBox="0 0 24 24" width="24" height="24"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
TICKB='<svg viewBox="0 0 24 24" width="22" height="22"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="#2b5cff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
LOCK='<svg viewBox="0 0 24 24" width="34" height="34"><rect x="5" y="11" width="14" height="10" rx="2" fill="#fff"/><path d="M8 11V8a4 4 0 0 1 8 0v3" fill="none" stroke="#fff" stroke-width="2.4"/></svg>'
def words(text, at, st=0.09):
    return ''.join(f'<span class="w" style="--at:{at+i*st:.2f}s">{w}</span>' for i,w in enumerate(text.split()))
def headline(text, at, end, sub=None, subat=None, cls='hlw'):
    s=f'<div class="a {cls}" style="--end:{end}s"><div class="hl">{words(text,at)}</div>'
    if sub: s+=f'<div class="sub" style="--at:{subat}s">{sub}</div>'
    return s+'</div>'
def sky(seed):
    import random; random.seed(seed); c=''
    for i in range(7):
        x=random.randint(-200,1700); y=random.randint(60,460); w=random.randint(280,560); h=random.randint(60,120); d=random.randint(40,80)
        c+=f'<div class="a cloud" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;--d:{d}s;--dx:{random.choice([-1,1])*random.randint(140,260)}px;animation-delay:-{random.randint(0,30)}s"></div>'
    return c
def base(dur, seed, hud_l, at_mono, hud_r=''):
    return (f'<div class="world" style="--dur:{dur}s">'+sky(seed)+'<div class="a haze"></div><div class="floorwrap"><div class="floor"></div></div>'
            f'<div class="mshadow" style="--at:{at_mono}s"></div><div class="mrefl" style="--at:{at_mono}s"></div>'
            f'<div class="mono" style="--at:{at_mono}s"><div class="mt"></div><div class="ms"></div><div class="mf"><div class="led" style="top:70px"></div><div class="led" style="top:100px;animation-delay:-.6s"></div><div class="led" style="top:130px;animation-delay:-1.2s"></div></div></div>'
            '</div>'
            f'<div class="a hud" style="left:120px;top:56px">{hud_l}</div><div class="a hud" style="right:120px;top:56px;text-align:right">{hud_r}</div>')
def sel(l,t,w,h,at,end,label):
    return f'<div class="a selw" style="--end:{end}s"><div class="sel" style="left:{l}px;top:{t}px;width:{w}px;height:{h}px;--at:{at}s"><i></i><i></i><i></i><i></i><b>{label}</b></div></div>'
def paper(cls,at,sx,sy,mx,my,k,t,col):
    return f'<div class="paper {cls}" style="--at:{at}s;--sx:{sx}px;--sy:{sy}px;--mx:{mx}px;--my:{my}px"><div class="k">{k}</div><div class="t">{t}</div><span class="dot" style="background:{col}"></span></div>'
def page(body, dur):
    return f'<!doctype html><html><head><meta charset="utf-8">{FONT}<style>{CSS}</style></head><body><div class="stage">{body}<div class="a grain"></div><div class="a vig"></div></div>{SEEK}</body></html>'



def make_noise(directory):
    """Write the 256x256 grain texture the .grain layer expects (noise.png)."""
    from PIL import Image
    random.seed(3); im = Image.new('L', (256, 256))
    im.putdata([random.randint(0, 255) for _ in range(256 * 256)])
    p = os.path.join(directory, 'noise.png'); im.save(p); return p

def write(path, html):
    open(path, 'w').write(html)
    return path
