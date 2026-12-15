"""Builds the 2027 Outlook LinkedIn ads: ad markup (templates), ad CSS, and the review page ads.html.
PNG rendering is done by render_pngs.py from the same templates."""
import html, hashlib, json, os, re
from ad_copy import ADS, SRC, LP
import classic
from classic import ADS_P, CSS_P
import dataled

OUT = os.path.join(os.path.dirname(__file__), "site")
E = html.escape
LABEL = "2027 Healthcare Real Estate Outlook"

CSS = r""":host{all:initial;display:block;width:1200px;height:1200px;font-family:'Archivo',sans-serif}
:host{--navy:#033D51;--deep:#022B3A;--y:#EBBC4E;--ink:#000;--gray:#616266;--lgray:#DCDDE0;--bar:#C3C7CC;--slate:#57788F}
*{box-sizing:border-box;margin:0;padding:0}
.ad{position:relative;width:1200px;height:1200px;overflow:hidden;background:#fff;color:var(--navy)}
.hd{font-weight:800;font-stretch:75%;line-height:1.0;letter-spacing:-.012em}
.lab{position:absolute;top:70px;left:88px;font-size:23px;font-weight:600;letter-spacing:.01em;color:var(--slate)}
.lg{position:absolute;top:62px;right:76px;width:180px}
.edge{position:absolute;left:0;top:0;bottom:0;width:18px;background:var(--y)}
.foot{position:absolute;left:88px;right:76px;bottom:62px;display:flex;align-items:flex-end;justify-content:space-between;gap:40px}
.cta{font-size:31px;font-weight:800;font-stretch:85%;color:var(--navy);white-space:nowrap;border-top:6px solid var(--y);padding-top:14px}
.src{font-size:18.5px;color:var(--gray);text-align:right;max-width:600px;line-height:1.3}
/* headline box: fixed height so the headline sizes to fit */
.hb{position:absolute;left:88px;right:88px;display:flex;align-items:flex-start}
.hb h1{font-weight:800;font-stretch:75%;line-height:1.0;letter-spacing:-.012em;width:100%}
/* ---------- horizontal bars */
.hbars .hb{top:140px;height:300px}
.chart{position:absolute;left:88px;right:88px}
.hbars .chart{top:476px;bottom:190px;display:flex;flex-direction:column}
.capt{font-size:23px;font-weight:600;color:var(--gray);margin-bottom:22px}
.rws{flex:1;display:flex;flex-direction:column;justify-content:space-evenly}
.rw{display:grid;grid-template-columns:340px 1fr;align-items:center;gap:20px}
.rw .l{font-size:27px;font-weight:600;color:#1E2B31;line-height:1.1}
.rw .t{position:relative;height:var(--bh,58px)}
.rw .b{position:absolute;left:0;top:0;bottom:0;background:var(--bar)}
.rw.on .b{background:var(--navy)}
.rw .b i{position:absolute;top:0;bottom:0;right:0;background:repeating-linear-gradient(135deg,#E4E6E9 0 10px,#D2D5D9 10px 20px)}
.rw.on .b i{background:repeating-linear-gradient(135deg,#5E8193 0 10px,#033D51 10px 20px)}
.rw .v{position:absolute;top:50%;transform:translateY(-50%);font-size:var(--vf,30px);font-weight:800;font-stretch:85%;color:var(--gray);white-space:nowrap;padding-left:14px}
.rw.on .v{color:var(--navy)}
.rw.on .l{color:var(--navy);font-weight:800}
/* ---------- vertical bars */
.vbars .hb{top:140px;height:270px}
.vbars .chart{top:440px;bottom:190px;display:flex;flex-direction:column}
.cols{flex:1;display:grid;grid-template-columns:repeat(3,1fr);gap:46px;align-items:end;border-bottom:3px solid var(--lgray);padding:0 20px}
.cl{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%}
.cl .v{font-size:30px;font-weight:800;font-stretch:85%;color:var(--gray);margin-bottom:12px;text-align:center;line-height:1.05}
.cl.on .v{color:var(--navy)}
.cl .b{width:100%;background:var(--bar);position:relative}
.cl .b i{position:absolute;left:0;right:0;top:0;background:repeating-linear-gradient(135deg,#E4E6E9 0 10px,#D2D5D9 10px 20px)}
.cl.on .b{background:var(--navy)}
.cls{display:grid;grid-template-columns:repeat(3,1fr);gap:46px;padding:14px 20px 0}
.cls span{font-size:24px;font-weight:600;color:#1E2B31;text-align:center;line-height:1.15}
.cls span.on{color:var(--navy);font-weight:800}
/* ---------- versus */
.versus .hb{top:140px;height:330px}
.vs{position:absolute;left:88px;right:88px;top:520px;bottom:200px;display:grid;grid-template-columns:1fr 1.75fr;gap:0}
.vs>div{display:flex;flex-direction:column;justify-content:center;padding:0 40px}
.vs>div:first-child{border-right:3px solid var(--lgray);padding-left:0}
.vs b{display:block;font-weight:800;font-stretch:72%;line-height:.95;letter-spacing:-.02em}
.vs .p b{font-size:112px;color:var(--gray);white-space:nowrap}
.vs .q b{font-size:112px;color:var(--navy);white-space:nowrap}
.vs span{display:block;font-size:28px;font-weight:600;color:#1E2B31;margin-top:18px;line-height:1.2}
/* ---------- photo with navy band: photo fills whatever the band leaves */
.photo,.photo4{background:var(--navy);display:flex;flex-direction:column}
.ph{position:relative;flex:1 1 auto;min-height:330px;background-size:cover;background-repeat:no-repeat}
.ph::after{content:"";position:absolute;left:0;right:0;top:0;height:220px;background:linear-gradient(180deg,rgba(2,43,58,.55),rgba(2,43,58,0))}
.rule{flex:0 0 14px;background:var(--y)}
.band{flex:0 0 auto;padding:54px 88px 62px;display:flex;flex-direction:column}
.band .hb{position:relative;left:0;right:0}
.band h1{color:#fff}
.band p{font-size:32px;line-height:1.28;color:#D5E0E4;margin-top:22px}
.band .foot{position:relative;left:0;right:0;bottom:0;margin-top:44px}
.band .cta{color:#fff}
.band .src{color:#A9BCC5}
/* ---------- yellow field */
.yellow{background:var(--y)}
.yellow .lab{color:var(--deep)}
.yellow .bigwrap{position:absolute;left:88px;right:88px;top:200px}
.yellow .big{font-size:178px;font-weight:800;font-stretch:72%;line-height:.92;letter-spacing:-.02em;color:var(--deep);white-space:nowrap}
.yellow .bl{font-size:30px;font-weight:600;color:var(--deep);margin-top:22px}
.yellow .hb{top:560px;height:380px;border-top:4px solid var(--deep);padding-top:44px}
.yellow h1{color:var(--deep)}
.yellow .cta{color:var(--deep);border-top-color:var(--deep)}
.yellow .src{color:#3B3F42}
/* ---------- big stat */
.bigstat .bigwrap{position:absolute;left:88px;right:88px;top:150px}
.bigstat .big{font-size:300px;font-weight:800;font-stretch:72%;line-height:.86;letter-spacing:-.03em;color:var(--navy)}
.bigstat .bl{font-size:31px;font-weight:600;color:#1E2B31;margin-top:26px;max-width:860px;line-height:1.25}
.bigstat .hb{top:640px;height:300px;border-top:3px solid var(--lgray);padding-top:44px}
/* ---------- rows on navy */
.rows{background:var(--navy)}
.rows .lab{color:#9FB3BD}
.rows .hb{top:140px;height:300px}
.rows h1{color:#fff}
.rlist{position:absolute;left:88px;right:88px;top:480px;bottom:200px;display:flex;flex-direction:column;justify-content:space-between}
.rr{border-top:5px solid var(--y);padding-top:20px}
.rr b{display:block;font-size:42px;font-weight:800;font-stretch:80%;color:#fff;line-height:1.05}
.rr span{display:block;font-size:27px;color:#C9D6DC;margin-top:10px;line-height:1.25}
.rows .cta{color:#fff}
.rows .src{color:#9FB3BD}
/* ---------- photo with four priorities */
.pri{display:grid;grid-template-columns:1fr 1fr;gap:28px 44px;margin-top:36px;list-style:none}
.pri li{font-size:34px;font-weight:700;font-stretch:88%;color:#fff;line-height:1.15;border-top:3px solid var(--y);padding-top:16px}
/* ---------- contents (retargeting) */
.contents .hb{top:140px;height:230px}
.toc{position:absolute;left:88px;right:88px;top:420px;bottom:200px;display:flex;flex-direction:column;justify-content:space-between;list-style:none;counter-reset:s}
.toc li{display:grid;grid-template-columns:70px 1fr;align-items:baseline;border-top:2px solid var(--lgray);padding-top:16px;font-size:34px;font-weight:600;color:#1E2B31;line-height:1.15}
.toc li::before{counter-increment:s;content:counter(s);font-size:40px;font-weight:800;font-stretch:75%;color:var(--navy)}
.toc li:last-child{color:var(--navy);font-weight:800}
/* ---------- proof (retargeting) */
.proof{background:var(--navy)}
.proof .lab{color:#9FB3BD}
.proof .hb{top:150px;height:340px}
.proof h1{color:#fff}
.proof p{position:absolute;left:88px;right:88px;top:520px;font-size:34px;line-height:1.3;color:#D5E0E4}
.stats{position:absolute;left:88px;right:88px;bottom:220px;display:grid;grid-template-columns:repeat(3,1fr);gap:44px}
.stats div{border-top:6px solid var(--y);padding-top:26px}
.stats b{display:block;font-size:100px;font-weight:800;font-stretch:72%;line-height:.92;color:#fff}
.stats span{display:block;font-size:24px;color:#C9D6DC;margin-top:16px;line-height:1.2}
.proof .cta{color:#fff}
.proof .src{color:#9FB3BD}
.nw{white-space:nowrap}
"""


CSS = dataled.CSS_D  # refreshed look (Dec 15, 2026); the older white-and-yellow CSS above is kept for reference only


def foot(a, light=False):
    return f'<div class="foot"><span class="cta">{E(a["cta"])} &rarr;</span><span class="src mock">{E(SRC[a["src"]])}</span></div>'


def logo(white):
    return f'<img class="lg" src="live/img/logo_{"white" if white else "black"}.png" alt="Boldt">'


def hb(text, fit, mn, checkh=1):
    return f'<div class="hb"><h1 data-fit="{fit}" data-min="{mn}"{"" if checkh else ' data-fit-h="0"'}>{E(text)}</h1></div>'


def markup(a):
    if a["id"].startswith("P-"):
        return classic.markup_p(a)
    return dataled.markup_d(a)
    L = a["layout"]
    if L == "hbars":
        n = len(a["bars"]); bh = 110 if n <= 2 else (58 if n <= 3 else 40)
        rows = ""
        for bar in a["bars"]:
            lab, v, txt, on = bar[:4]; lo = bar[4] if len(bar) > 4 else None; w = v / a["vmax"] * 100
            hatch = f'<i style="left:{lo / v * 100:.2f}%"></i>' if lo else ""
            rows += (f'<div class="rw{" on" if on else ""}"><span class="l">{E(lab)}</span><div class="t" style="--bh:{bh}px;--vf:{60 if n <= 2 else 30}px"><div class="b" style="width:{w:.2f}%">{hatch}</div>'
                     f'<span class="v" style="left:{w:.2f}%">{E(txt)}</span></div></div>')
        body = (f'<div class="edge"></div><span class="lab">{LABEL}</span>{logo(0)}{hb(a["h1"], 92, 56)}'
                f'<div class="chart mock"><div class="capt">{E(a["cap"])}</div><div class="rws">{rows}</div></div>{foot(a)}')
    elif L == "vbars":
        mx = a["vmax"]
        cols = ""
        for lab, v, txt, on in a["cols"]:
            if lab.startswith("10-year"):
                bar = f'<div class="b" style="height:{v / mx * 100:.2f}%"><i style="height:{(1 / 3) * 100:.2f}%"></i></div>'
            else:
                bar = f'<div class="b" style="height:{v / mx * 100:.2f}%"></div>'
            cols += f'<div class="cl{" on" if on else ""}"><span class="v">{E(txt)}</span>{bar}</div>'
        labs = "".join(f'<span class="{"on" if on else ""}">{E(lab)}</span>' for lab, v, txt, on in a["cols"])
        body = (f'<div class="edge"></div><span class="lab">{LABEL}</span>{logo(0)}{hb(a["h1"], 92, 56)}'
                f'<div class="chart mock"><div class="capt">{E(a["cap"])}</div><div class="cols">{cols}</div><div class="cls">{labs}</div></div>{foot(a)}')
    elif L == "versus":
        (lb, ll), (rb, rl) = a["left"], a["right"]
        body = (f'<div class="edge"></div><span class="lab">{LABEL}</span>{logo(0)}{hb(a["h1"], 92, 56)}'
                f'<div class="vs mock"><div class="p"><b>{E(lb)}</b><span>{E(ll)}</span></div><div class="q"><b>{E(rb)}</b><span>{E(rl)}</span></div></div>{foot(a)}')
    elif L == "photo":
        body = (f'<div class="ph" style="background-image:url(live/img/{a["photo"]});background-position:{a["pos"]}"></div>{logo(1)}<div class="rule"></div>'
                f'<div class="band">{hb(a["h1"], 86, 60, 0)}<p>{E(a["sup"])}</p>{foot(a)}</div>')
    elif L == "yellow":
        body = (f'<span class="lab">{LABEL}</span>{logo(0)}<div class="bigwrap mock"><div class="big">{E(a["big"])}</div><div class="bl">{E(a["biglab"])}</div></div>'
                f'{hb(a["h1"], 104, 60)}{foot(a)}')
    elif L == "bigstat":
        body = (f'<div class="edge"></div><span class="lab">{LABEL}</span>{logo(0)}<div class="bigwrap mock"><div class="big">{E(a["big"])}</div><div class="bl">{E(a["biglab"])}</div></div>'
                f'{hb(a["h1"], 88, 56)}{foot(a)}')
    elif L == "rows":
        rows = "".join(f'<div class="rr"><b>{E(t)}</b><span>{E(d)}</span></div>' for t, d in a["rows"])
        body = (f'<span class="lab">{LABEL}</span>{logo(1)}{hb(a["h1"], 90, 56)}<div class="rlist">{rows}</div>{foot(a)}')
    elif L == "photo4":
        lis = "".join(f'<li>{E(t)}</li>' for t in a["items"])
        body = (f'<div class="ph" style="background-image:url(live/img/{a["photo"]});background-position:{a["pos"]}"></div>{logo(1)}<div class="rule"></div>'
                f'<div class="band">{hb(a["h1"], 72, 56, 0)}<ul class="pri">{lis}</ul>{foot(a)}</div>')
    elif L == "contents":
        lis = "".join(f'<li>{E(t)}</li>' for t in a["items"])
        body = (f'<div class="edge"></div><span class="lab">{LABEL}</span>{logo(0)}{hb(a["h1"], 96, 60)}<ol class="toc">{lis}</ol>{foot(a)}')
    elif L == "proof":
        st = "".join(f'<div><b>{E(b)}</b><span>{E(s)}</span></div>' for b, s in a["stats"])
        body = (f'<span class="lab">{LABEL}</span>{logo(1)}{hb(a["h1"], 88, 56)}<p>{E(a["sup"])}</p><div class="stats mock">{st}</div>{foot(a)}')
    else:
        raise ValueError(L)
    return f'<div class="ad {L}" id="ad-{a["id"]}">{body}</div>'


def fname(a):
    if a["id"].startswith("P-"):
        return f'Outlook-2027_LI-Classic-{a["id"].split("-")[1]}-{a["slug"]}_1200x1200'
    return f'Outlook-2027_LI-{"Ad" if a["kind"] == "awareness" else "Retarget"}-{a["id"].split("-")[1]}-{a["slug"]}_1200x1200'


def dirkey(a):
    return "P" if a["id"].startswith("P-") else "O"


def base(a):
    return hashlib.md5((markup(a) + (CSS_P if dirkey(a) == "P" else CSS)).encode()).hexdigest()[:10]


PAGE_CSS = open(os.path.join(os.path.dirname(__file__), "page.css")).read()


def card(a):
    fid = fname(a); kind = "Awareness" if a["kind"] == "awareness" else "Retargeting"
    alt = E(re.sub(r"<[^>]+>", "", a["h1"]))
    dest = "Landing page form" if a["kind"] == "awareness" else ("Landing page form" if a["id"] == "RT-1" else "Landing page, contact section")
    btn = "Download" if a["id"] != "RT-2" else "Learn more"
    return f'''<article class="ad" data-id="{a["id"]}" data-dir="{dirkey(a)}" data-ad="{a["id"].replace('-', '')}" data-dirname="{"2026 style" if dirkey(a) == "P" else "Data-led"}" data-kind="{a["kind"]}" data-label="{a["id"]} · {E(a["angle"])}" data-file="{fid}" data-png="ads/{fid}.png" data-base="{base(a)}">
  <div class="shot" title="Click to enlarge"><img src="ads/{fid}.png" alt="{alt}" loading="lazy"><div class="live" hidden></div></div>
  <div class="meta"><span class="tag">{a["id"]} · {E(a["angle"])} · {"2026 style" if dirkey(a) == "P" else kind}</span>
    <p class="why"><b>Why this ad:</b> {E(a["why"])}</p>
    <dl><dt>Intro text</dt><dd><span class="v">A</span><span data-c="intro_a">{E(a["intro_a"])}</span><span class="cc" hidden></span></dd><dd><span class="v">B</span><span data-c="intro_b">{E(a["intro_b"])}</span><span class="cc" hidden></span></dd>
    <dt>Headline</dt><dd><span class="v">A</span><span data-c="head_a">{E(a["head_a"])}</span><span class="cc" hidden></span></dd><dd><span class="v">B</span><span data-c="head_b">{E(a["head_b"])}</span><span class="cc" hidden></span></dd>
    <dt>Button and destination</dt><dd>{btn} &rarr; {dest}</dd></dl>
    <div class="ai"><label><span>Request an edit</span><textarea rows="2" maxlength="600" placeholder="Type the change. Example: make the headline shorter"></textarea></label>
      <div class="airow"><button type="button" class="go">Update with AI</button><button type="button" class="undo" hidden>Undo edit</button></div>
      <span class="aimsg" aria-live="polite"></span><span class="ewho"></span></div>
    <div class="rv" data-status="pending"><span class="chip">Not reviewed</span>
      <div class="btns"><button type="button" class="ap" aria-pressed="false">Approve</button><button type="button" class="ch" aria-pressed="false">Needs changes</button><button type="button" class="rm">Remove</button><button type="button" class="dl">Download</button></div>
      <label class="nt"><span>Note</span><textarea rows="2" placeholder="Notes for the team"></textarea></label><span class="who"></span></div>
  </div></article>'''


def page():
    aw = [a for a in ADS if a["kind"] == "awareness"]; rt = [a for a in ADS if a["kind"] == "retargeting"]
    tpls = "".join(f'<template id="t-{dirkey(a)}-{a["id"].replace("-", "")}">{markup(a)}</template>' for a in ADS_P + ADS)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>2027 Healthcare Real Estate Outlook: LinkedIn ads</title>
<link rel="stylesheet" href="live/fonts.css">
<style>{PAGE_CSS}</style></head>
<body data-review-key="outlook-2027" data-review-api="/api/campaigns" data-edit-api="/api/campaign-edit">
<header class="top"><div class="in"><a href="/index.html#campaigns">&larr; Campaigns</a><div><h1>2027 Healthcare Real Estate Outlook &middot; LinkedIn ads</h1><p>Two awareness sets (a 2026-style set and a data-led set) and two retargeting ads, all built to drive downloads of the outlook. Each card shows why the ad is in the set. Click any intro text or headline to edit it, or type a change under an ad and AI updates the wording. Changes save for everyone.</p></div></div></header>
<div class="rbar"><div class="in"><label>Your name <input id="rvName" type="text" autocomplete="name" placeholder="Reviewer name"></label>
<span class="cnt"><span><b id="cOk">0</b> approved</span><span><b id="cCh">0</b> need changes</span><span><b id="cP">0</b> not reviewed</span><span><b id="cRm">0</b> removed</span></span>
<span class="jump"><a href="#classic">2026 style</a><a href="#awareness">Data-led</a><a href="#retargeting">Retargeting</a><a href="#document">Document ad</a><a href="plan.html" target="_blank" rel="noopener">Campaign plan</a></span>
<button type="button" class="tbtn" id="dlAll">Download all ads (ZIP)</button><span class="sync" id="sync" aria-live="polite"></span></div></div>
<main><section class="group" id="classic"><div class="gh"><h2>2026-style ads</h2><p>The layouts and voice of the 2026 outlook ads, refreshed with Boldt's newer look: Archivo type, a bold key phrase in yellow, navy backgrounds, yellow rules and white pill buttons. 2027 numbers. Headline A is the 2026 headline updated: "View Our 2027 Healthcare Real Estate Outlook." Every ad asks for the download.</p>
  <div class="links"><a href="landing-page.html" target="_blank" rel="noopener">Landing page</a></div></div>
  <div class="grid">{"".join(card(a) for a in ADS_P)}</div></section>
<section class="group" id="awareness"><div class="gh"><h2>Data-led ads</h2><p>Single-image ads for cold healthcare audiences, in the same refreshed look as the 2026-style set: navy fields, one bold yellow key phrase, yellow seams and white pill buttons, with a chart, figure or photo layout per message. Headline A states a finding from the outlook. Headline B is the same on every ad and names the outlook, like the 2026 ads did, so the two campaigns test one thing.</p>
  <div class="links"><a href="landing-page.html" target="_blank" rel="noopener">Landing page</a></div></div>
  <div class="grid">{"".join(card(a) for a in aw)}</div></section>
<section class="group" id="retargeting"><div class="gh"><h2>Retargeting ads</h2><p>Shown only to people who engaged with the awareness ads or visited the landing page, and to the target account list. Direct asks run here only.</p></div>
  <div class="grid">{"".join(card(a) for a in rt)}</div></section>
<section class="group" id="document"><div class="gh"><h2>Document ad (the designed PDF)</h2><p>This ad is the final outlook PDF itself, so it has no image to review here. Its copy and lead form settings are below and in the campaign plan.</p></div>
  <div class="doc">{DOC_HTML}</div></section></main>
<div id="zoom" hidden><div class="zin"></div></div>
<script type="text/plain" data-adcss="O">{CSS}</script>
<script type="text/plain" data-adcss="P">{CSS_P}</script>
{tpls}
<script src="live/html-to-image.js"></script>
<script src="live/review.js"></script>
</body></html>'''


from doc_ad import DOC
DOC_HTML = "".join(f'<div class="drow"><b>{E(k)}</b><div>{v}</div></div>' for k, v in DOC)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "ads.html"), "w").write(page())
    json.dump({a["id"]: {"file": fname(a), "base": base(a), "tpl": markup(a), "css": dirkey(a)} for a in ADS_P + ADS}, open(os.path.join(os.path.dirname(__file__), "ads.json"), "w"))
    open(os.path.join(os.path.dirname(__file__), "ad.css"), "w").write(CSS)
    open(os.path.join(os.path.dirname(__file__), "ad_p.css"), "w").write(CSS_P)
    print("ok", len(ADS) + len(ADS_P))
