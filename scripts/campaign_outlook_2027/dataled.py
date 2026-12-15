"""Data-led and retargeting ads (O-01 to O-08, RT-1, RT-2) in the refreshed 2026-style look:
navy fields, Archivo regular headlines with one bold yellow key phrase, white logo top left,
yellow seams and rules, white pill buttons. Same messages and figures as before."""
import html, re
from ad_copy import SRC
from classic import CSS_P, cover

E = html.escape
SHOW_SRC = {"vizient", "cbre", "jll", "cms", "cms_jll", "fed", "service", "boldtfig"}

CSS_D = r""":host{all:initial;display:block;width:1200px;height:1200px;font-family:'Archivo',sans-serif}
:host{--navy:#033D51;--deep:#022B3A;--y:#EBBC4E;--slate:#57788F;--mist:#C9D6DC}
*{box-sizing:border-box;margin:0;padding:0}
.ad{position:relative;width:1200px;height:1200px;overflow:hidden;color:#fff;background:var(--deep)}
.ad em{font-style:normal;font-weight:700;color:var(--y)}
.lg{position:absolute;top:110px;left:92px;width:280px;z-index:3}
h1{font-weight:400;line-height:1.14;letter-spacing:-.005em}
.ph{position:absolute;background-size:cover;background-repeat:no-repeat}
.tx{position:absolute;left:92px;right:92px;display:flex;flex-direction:column;z-index:2}
.sub{font-size:36px;font-weight:300;line-height:1.3;color:#fff}
.btn{align-self:flex-start;background:#fff;color:var(--navy);border-radius:999px;font-weight:700;font-size:34px;line-height:1;padding:30px 56px;white-space:nowrap}
.vline{display:flex;align-items:stretch;gap:28px}
.vline i{width:6px;background:var(--y);flex:0 0 auto}
.vline span{font-size:34px;font-weight:600;line-height:1.3;padding:4px 0;white-space:nowrap}
.src{position:absolute;right:92px;bottom:54px;font-size:19px;line-height:1.3;color:#9FB3BD;text-align:right;max-width:560px;z-index:2}
.seam-t::before{content:"";position:absolute;left:0;right:0;top:0;height:12px;background:var(--y);z-index:1}
.seam-r::after{content:"";position:absolute;right:0;top:0;bottom:0;width:12px;background:var(--y)}
.nw{white-space:nowrap}
.big{font-weight:800;font-stretch:80%;line-height:.95;letter-spacing:-.01em;color:var(--y);white-space:nowrap}
.bl{font-size:28px;font-weight:500;color:var(--mist);line-height:1.3;margin-top:14px}

/* chart: horizontal bars on a navy gradient */
.hbars{background:linear-gradient(160deg,#022B3A 0%,#033D51 100%)}
.hbars .tx{top:236px;bottom:100px}
.hbars h1{font-size:76px}
.hbars .chart{margin-top:64px}
.capt{font-size:24px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--mist);padding-bottom:18px;border-bottom:1px solid rgba(255,255,255,.22)}
.rw{margin-top:40px}
.rw .l{display:block;font-size:30px;font-weight:500;color:#fff;margin-bottom:12px}
.rw .t{position:relative;height:140px}
.rw .b{position:absolute;left:0;top:0;bottom:0;background:var(--slate)}
.rw.on .b{background:var(--y)}
.rw .v{position:absolute;top:50%;transform:translateY(-50%);margin-left:24px;font-size:84px;font-weight:800;font-stretch:80%;color:#fff}
.rw.on .v{color:var(--y)}
.hbars .vline{margin-top:auto}

/* chart: columns in a navy band under a yellow seam */
.vbars .hd{position:absolute;left:92px;right:92px;top:236px;height:200px}
.vbars h1{font-size:66px}
.vbars .vline{position:absolute;left:92px;top:478px}
.vbars .band{position:absolute;left:0;right:0;top:620px;bottom:0;background:var(--navy)}
.vbars .chart{position:absolute;left:92px;right:92px;top:648px}
.cols{display:grid;grid-template-columns:repeat(3,1fr);gap:56px;height:300px;align-items:end;margin-top:20px}
.cl{display:flex;flex-direction:column;justify-content:flex-end;height:100%}
.cl .v{font-size:27px;font-weight:700;color:#fff;margin-bottom:12px;line-height:1.15}
.cl.on .v{color:var(--y);font-size:34px}
.cl .b{background:var(--slate);position:relative}
.cl.on .b{background:var(--y)}
.cl .b i{position:absolute;left:0;right:0;top:0;background:repeating-linear-gradient(135deg,rgba(255,255,255,.28) 0 8px,rgba(255,255,255,0) 8px 18px)}
.cls{display:grid;grid-template-columns:repeat(3,1fr);gap:56px;margin-top:16px;border-top:2px solid rgba(255,255,255,.35);padding-top:14px}
.cls span{font-size:24px;font-weight:500;color:var(--mist);line-height:1.25}
.cls span.on{color:#fff;font-weight:700}

/* full photo with a navy panel on the left */
.panel .ph{inset:0}
.panel .shade{position:absolute;left:0;top:0;bottom:0;width:820px;background:linear-gradient(180deg,rgba(2,43,58,.9),rgba(2,43,58,.95))}
.panel .tx{top:236px;bottom:110px;right:auto;width:650px;justify-content:center}
.panel h1{font-size:68px}
.panel .sub{margin-top:30px;font-size:34px}
.panel .btn{margin-top:54px}
.panel .src{left:92px;right:auto;text-align:left;max-width:640px}

/* big figure, headline and button over a photo band */
.figband{display:flex;flex-direction:column}
.figband .tx{position:relative;left:auto;right:auto;flex:0 0 auto;padding:236px 92px 0}
.figband .big{font-size:176px}
.figband h1{font-size:64px;margin-top:44px}
.figband .btn{margin-top:48px;padding:28px 54px;font-size:32px}
.figband .src{position:static;align-self:flex-end;margin:30px 92px 26px}
.figband .ph{position:relative;flex:1 1 auto}

/* photo strip left, figure right */
.strip{background:linear-gradient(160deg,#022B3A 0%,#033D51 100%)}
.strip .ph{left:0;top:0;bottom:0;width:372px}
.strip .lg{left:452px}
.strip .tx{left:452px;right:92px;top:236px;bottom:110px;justify-content:center}
.strip .big{font-size:210px}
.strip .bl{max-width:600px}
.strip .rule{width:96px;height:6px;background:var(--y);margin:48px 0 40px}
.strip h1{font-size:58px}
.strip .btn{margin-top:50px;font-size:32px;padding:28px 52px}
.strip .src{left:452px;right:92px;text-align:left}

/* three options as rows with yellow bars */
.opts{background:radial-gradient(120% 90% at 30% 10%,#0B5470 0%,#033D51 45%,#022B3A 100%)}
.opts .tx{top:236px;bottom:96px;justify-content:space-between}
.opts h1{font-size:72px}
.opts .list{display:flex;flex-direction:column;gap:50px}
.opt{display:flex;gap:30px;align-items:stretch}
.opt i{width:6px;background:var(--y);flex:0 0 auto}
.opt b{display:block;font-size:42px;font-weight:700;line-height:1.2}
.opt span{display:block;font-size:31px;font-weight:300;color:var(--mist);line-height:1.3;margin-top:6px}
.opts .btn{font-size:32px;padding:28px 54px}

/* deep top with headline, photo band below */
.topband{display:flex;flex-direction:column}
.topband .tx{position:relative;left:auto;right:auto;flex:0 0 auto;padding:236px 92px 80px}
.topband h1{font-size:74px}
.topband .sub{margin-top:30px;font-size:34px;color:var(--mist)}
.topband .vline{margin-top:48px}
.topband .ph{position:relative;flex:1 1 auto}

/* full photo under a navy wash, text at the foot */
.wash .ph{inset:0}
.wash .g{position:absolute;inset:0;background:linear-gradient(180deg,rgba(2,43,58,.55) 0%,rgba(2,43,58,0) 18%,rgba(2,43,58,0) 28%,rgba(2,43,58,.9) 48%,rgba(2,43,58,.97) 100%)}
.wash .tx{bottom:86px}
.wash h1{font-size:64px;text-shadow:0 2px 24px rgba(2,43,58,.6)}
.pri{list-style:none;display:grid;grid-template-columns:1fr 1fr;gap:26px 40px;margin-top:40px}
.pri li{border-top:4px solid var(--y);padding-top:16px;font-size:31px;font-weight:600;line-height:1.25}
.wash .btn{margin-top:46px;font-size:32px;padding:28px 54px}

/* light page with the outlook cover */
.light{background:linear-gradient(180deg,#F7F8F9 0%,#F2F4F5 45%,#DCDDE0 100%);color:var(--navy)}
.light em{color:var(--navy)}
.light .tx{top:236px;right:auto;width:640px}
.light h1{font-size:72px}
.toc{list-style:none;margin-top:40px;border-top:2px solid rgba(3,61,81,.25)}
.toc li{font-size:28px;font-weight:500;line-height:1.28;padding:16px 0 16px 36px;border-bottom:2px solid rgba(3,61,81,.18);position:relative}
.toc li::before{content:"";position:absolute;left:0;top:32px;width:16px;height:4px;background:var(--y)}
.light .btn{margin-top:44px;background:var(--navy);color:#fff;font-size:32px;padding:28px 54px}
.light .cvw{position:absolute;left:790px;top:400px;width:310px;height:420px;transform:rotate(-5deg) scale(1.32);transform-origin:0 0;box-shadow:0 30px 60px rgba(2,43,58,.35)}
.light .cvw .cv{position:absolute;inset:0}

/* figures row */
.proof{background:radial-gradient(130% 100% at 30% 0%,#0B5470 0%,#033D51 55%,#022B3A 100%)}
.proof .tx{top:236px;bottom:110px;justify-content:center}
.proof h1{font-size:76px}
.proof .sub{margin-top:32px;font-size:34px;color:var(--mist)}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:40px;margin-top:64px}
.stats div{border-top:4px solid var(--y);padding-top:20px}
.stats b{display:block;font-size:100px;font-weight:800;font-stretch:80%;line-height:1;color:var(--y)}
.stats span{display:block;font-size:27px;color:var(--mist);margin-top:12px;line-height:1.25}
.proof .btn{margin-top:72px;font-size:32px;padding:28px 54px}
""" + CSS_P[CSS_P.index("/* mock pages"):]


def NB(t):
    """Escape, and keep hyphenated words (site-of-care, service-line) on one line."""
    return re.sub(r"(\w+(?:-\w+)+)", r'<span class="nw">\1</span>', E(t))


def _logo(white=True):
    return f'<img class="lg" src="live/img/logo_{"white" if white else "black"}.png" alt="Boldt">'


def _src(a):
    return f'<span class="src mock">{E(SRC[a["src"]])}</span>' if a["src"] in SHOW_SRC else ""


def _ph(a, photo=None, pos=None):
    return f'<div class="ph" style="background-image:url(live/img/{photo or a["photo"]});background-position:{pos or a.get("pos", "center")}"></div>'


def _vline(a):
    return f'<div class="vline cta"><i></i><span>{E(a["cta"])}</span></div>'


def _btn(a):
    return f'<span class="btn cta">{E(a["cta"])}</span>'


def markup_d(a):
    L = a["layout"]
    if L == "hbars":
        rows = ""
        for lab, v, txt, on in a["bars"]:
            w = v / a["vmax"] * 100
            rows += (f'<div class="rw{" on" if on else ""}"><span class="l">{E(lab)}</span><div class="t">'
                     f'<div class="b" style="width:{w:.2f}%"></div><span class="v" style="left:{w:.2f}%">{E(txt)}</span></div></div>')
        body = (f'{_logo()}<div class="tx"><h1 data-fit="76" data-min="54" data-fit-h="0">{a["h1"]}</h1>'
                f'<div class="chart mock"><div class="capt">{E(a["cap"])}</div>{rows}</div>{_vline(a)}</div>{_src(a)}')
        cls = "hbars"
    elif L == "vbars":
        mx = a["vmax"]; cols = ""; labs = ""
        for lab, v, txt, on in a["cols"]:
            hatch = f'<i style="height:{100 / 3:.2f}%"></i>' if lab.startswith("10-year") else ""
            cols += f'<div class="cl{" on" if on else ""}"><span class="v">{E(txt)}</span><div class="b" style="height:{v / mx * 100 * .78:.2f}%">{hatch}</div></div>'
            labs += f'<span class="{"on" if on else ""}">{E(lab)}</span>'
        body = (f'{_logo()}<div class="hd"><h1 data-fit="66" data-min="50">{a["h1"]}</h1></div>{_vline(a)}'
                f'<div class="band seam-t"></div><div class="chart mock"><div class="capt">{E(a["cap"])}</div>'
                f'<div class="cols">{cols}</div><div class="cls">{labs}</div></div>{_src(a)}')
        cls = "vbars"
    elif L == "photo" and a["id"] == "O-02":
        body = (f'{_ph(a)}<div class="shade seam-r"></div>{_logo()}<div class="tx"><h1 data-fit="68" data-min="50" data-fit-h="0">{a["h1"]}</h1>'
                f'<p class="sub">{E(a["sup"])}</p>{_btn(a)}</div>{_src(a)}')
        cls = "panel"
    elif L == "photo":
        body = (f'{_logo()}<div class="tx"><h1 data-fit="74" data-min="52" data-fit-h="0">{a["h1"]}</h1>'
                f'<p class="sub">{E(a["sup"])}</p>{_vline(a)}</div><div class="ph seam-t" style="background-image:url(live/img/{a["photo"]});background-position:{a["pos"]}"></div>')
        cls = "topband"
    elif L == "yellow":
        body = (f'{_logo()}<div class="tx"><div class="mock"><div class="big" data-fit="176" data-min="110" data-fit-h="0">{E(a["big"])}</div>'
                f'<div class="bl">{E(a["biglab"])}</div></div><h1 data-fit="64" data-min="48" data-fit-h="0">{a["h1"]}</h1>{_btn(a)}</div>'
                f'{_src(a).replace("src mock", "src mock")}<div class="ph seam-t" style="background-image:url(live/img/bamc_atrium.jpg);background-position:center 55%"></div>')
        cls = "figband"
    elif L == "bigstat":
        body = (f'<div class="ph seam-r" style="background-image:url(live/img/baptist_mob.jpg);background-position:72% center"></div>{_logo()}'
                f'<div class="tx"><div class="mock"><div class="big" data-fit="210" data-min="130" data-fit-h="0">{E(a["big"])}</div><div class="bl">{E(a["biglab"])}</div></div>'
                f'<div class="rule"></div><h1 data-fit="58" data-min="42" data-fit-h="0">{a["h1"]}</h1>{_btn(a)}</div>{_src(a)}')
        cls = "strip"
    elif L == "rows":
        rows = "".join(f'<div class="opt"><i></i><div><b>{NB(t)}</b><span>{NB(d)}</span></div></div>' for t, d in a["rows"])
        body = (f'{_logo()}<div class="tx"><h1 data-fit="72" data-min="50" data-fit-h="0">{a["h1"]}</h1><div class="list">{rows}</div>{_btn(a)}</div>{_src(a)}')
        cls = "opts"
    elif L == "photo4":
        lis = "".join(f'<li>{NB(t)}</li>' for t in a["items"])
        body = (f'{_ph(a)}<div class="g"></div>{_logo()}<div class="tx"><h1 data-fit="64" data-min="48" data-fit-h="0">{a["h1"]}</h1>'
                f'<ul class="pri">{lis}</ul>{_btn(a)}</div>')
        cls = "wash"
    elif L == "contents":
        lis = "".join(f'<li>{NB(t)}</li>' for t in a["items"])
        body = (f'{_logo(False)}<div class="tx"><h1 data-fit="72" data-min="50" data-fit-h="0">{a["h1"]}</h1><ul class="toc">{lis}</ul>{_btn(a)}</div>'
                f'<div class="cvw mock">{cover("live/img/bamc_ext.jpg")}</div>')
        cls = "light"
    elif L == "proof":
        st = "".join(f'<div><b>{E(b)}</b><span>{E(s)}</span></div>' for b, s in a["stats"])
        body = (f'{_logo()}<div class="tx"><h1 data-fit="76" data-min="50" data-fit-h="0">{a["h1"]}</h1><p class="sub">{E(a["sup"])}</p>'
                f'<div class="stats mock">{st}</div>{_btn(a)}</div>{_src(a)}')
        cls = "proof"
    else:
        raise ValueError(L)
    return f'<div class="ad {cls}" id="ad-{a["id"]}">{body}</div>'
