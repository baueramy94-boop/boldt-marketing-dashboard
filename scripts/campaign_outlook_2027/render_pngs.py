"""Render each ad to a 1200x1200 PNG with the same markup, CSS and fitting code the review page uses."""
import asyncio, json, os, sys, http.server, threading, functools
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(HERE, "site")
rv = open(os.path.join(SITE, "live/review.js")).read()
FIT = rv[rv.index("var SKIP="):rv.index("  /* ---------------------------------------------------------------- wording */")]
ADS = json.load(open(os.path.join(HERE, "ads.json"))); CSSM = {"O": open(os.path.join(HERE, "ad.css")).read(), "P": open(os.path.join(HERE, "ad_p.css")).read()}
only = sys.argv[1:]

HARNESS = """<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="live/fonts.css">
<style>html,body{margin:0;background:#fff}#host{width:1200px;height:1200px}</style></head><body><div id="host"></div>
<script>""" + FIT + """
window.draw=async function(css,tpl){const host=document.getElementById('host');const root=host.shadowRoot||host.attachShadow({mode:'open'});
 root.innerHTML='';const st=document.createElement('style');st.textContent=css;root.appendChild(st);const w=document.createElement('div');w.innerHTML=tpl;root.appendChild(w.firstChild);
 await Promise.all([document.fonts.load("800 40px Archivo"),document.fonts.load("600 40px Archivo"),document.fonts.load("400 40px Archivo"),document.fonts.load("300 40px Montserrat"),document.fonts.load("700 40px Montserrat"),document.fonts.load("italic 500 40px Montserrat"),document.fonts.load("italic 400 40px 'Playfair Display'"),document.fonts.load("300 40px Archivo")]);await document.fonts.ready;
 const ad=root.querySelector('.ad');await Promise.all([...ad.querySelectorAll('img')].map(i=>i.complete?0:new Promise(r=>{i.onload=r;i.onerror=r})));
 const bg=[...ad.querySelectorAll('.ph')].map(p=>{const u=(p.style.backgroundImage.match(/url\\("?(.*?)"?\\)/)||[])[1];return u?new Promise(r=>{const i=new Image();i.onload=r;i.onerror=r;i.src=u}):0});await Promise.all(bg);
 fit(ad);
 const issues=[];blocksIn(ad).forEach(b=>{singles(b).forEach(s=>issues.push(s));});
 const over=[...ad.querySelectorAll('h1,p,li,.rr,.bl,.big,.cta,.src,.rw .l,.cls span')].filter(e=>e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+2&&getComputedStyle(e).overflow!=='visible').map(e=>e.className+':'+e.textContent.slice(0,40));
 const hb=[...ad.querySelectorAll('[data-fit]')].map(h=>{const b=h.parentElement;return {size:h.style.fontSize,fits:h.scrollHeight<=b.clientHeight+1,text:h.textContent.slice(0,50)}});
 return {issues,over,hb};}
</script></body></html>"""


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=SITE)
    h.log_message = lambda *a: None
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 8791), h); threading.Thread(target=s.serve_forever, daemon=True).start(); return s


async def main():
    open(os.path.join(SITE, "_harness.html"), "w").write(HARNESS)
    os.makedirs(os.path.join(SITE, "ads"), exist_ok=True)
    srv = serve()
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1200, "height": 1200})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("http://127.0.0.1:8791/_harness.html")
        for k, a in ADS.items():
            if only and k not in only: continue
            r = await pg.evaluate("([c,t])=>draw(c,t)", [CSSM[a.get("css", "O")], a["tpl"]])
            await pg.locator("#host").screenshot(path=os.path.join(SITE, "ads", a["file"] + ".png"))
            print(k, [h["size"] + ("" if h["fits"] else " OVERFLOW") for h in r["hb"]], "singles:", r["issues"] or "-", "over:", r["over"] or "-")
        print("errors", errs); await b.close()
    srv.shutdown(); os.remove(os.path.join(SITE, "_harness.html"))

asyncio.run(main())
