"""2026-style ad set ("Classic"): matches the look and voice of the 2026 Outlook retargeting graphics in Canva
(DAG0eojvsCE): Montserrat light with a bold key phrase, white Boldt logo top left, dark gradients, photo bands,
thin-line or outline-button calls to action, and outlook page mockups. New 2027 data, download goal."""
import html
E = html.escape
HEAD_A = "View Our 2027 Healthcare Real Estate Outlook"   # the 2026 headline, updated

ADS_P = [
 dict(id="P-01", slug="Outpatient-Demand", layout="pa", photo="bamc_ext.jpg", pos="78% 50%", angle="Demand",
  h1="Outpatient demand is forecast to <em>grow 20% by 2036</em>. 2027 is the year to plan the space.",
  cta="Get The 2027 Healthcare Real Estate Outlook",
  intro_a="Outpatient volumes are forecast to grow 20% by 2036, against 7% for inpatient. 📊 See what it means for your real estate in the 2027 Healthcare Real Estate Outlook →",
  intro_b="Care keeps moving closer to home, and medical space is tight. Get the 2027 Healthcare Real Estate Outlook: demand, space, capital and cost signals in one read →",
  head_b="Outpatient demand will grow 20%. See what it means for your space.",
  why="Matches 2026's best-converting ad (outpatient demand, 15 conversions on this image), with the 2027 number."),
 dict(id="P-02", slug="Vacancy", layout="pb", photo="exam_room.jpg", pos="center 55%", angle="Supply",
  h1="<em>MOB vacancy fell to 9.7%.</em> Plan your space for 2027.",
  cta="Download Our 2027 Healthcare Real Estate Outlook",
  intro_a="Medical outpatient vacancy fell to 9.7% in Q3 2026, the third straight quarterly drop. 📊 Get the 2027 Healthcare Real Estate Outlook for what it means for your next project →",
  intro_b="Fewer open suites, less new supply and rising rents at renewal. The 2027 Healthcare Real Estate Outlook covers your options to lease, convert or build. Download now →",
  head_b="MOB vacancy is down to 9.7%. Plan your next outpatient space now.",
  why="Same layout as the 2026 speed-to-market ad, with the clearest 2027 space number."),
 dict(id="P-03", slug="Pages", layout="pc", angle="Outlook",
  h1="<em>The Healthcare<br>Real Estate Outlook:</em>",
  sub="Demand, space, capital and cost signals for 2027.",
  cta="Download Now",
  intro_a="The 2027 Healthcare Real Estate Outlook is here: outpatient demand, MOB vacancy and supply, capital and bid prices, with four priorities for 2027. 📥 Download now →",
  intro_b="Market data through Q3 2026 and policy through November 16, 2026, with 11 cited sources. 📥 Get the 2027 Healthcare Real Estate Outlook →",
  head_b="Get the 2027 Healthcare Real Estate Outlook for your team",
  why="2026 page-mockup layout. The pages are drawn from the 2027 outlook. Swap in the designed PDF pages when final."),
 dict(id="P-04", slug="Magazine-Light", layout="pd", angle="Outlook",
  h1="<em>The Healthcare<br>Real Estate Outlook:</em>",
  sub="What 9.7% vacancy and $14.8B in MOB investment mean for 2027.",
  cta="Download Now",
  intro_a="MOB vacancy is 9.7% and investors put $14.8 billion into medical outpatient buildings over four quarters. 📊 Read what it means for 2027 in our Healthcare Real Estate Outlook →",
  intro_b="Capital is available, and it is selective. The 2027 Healthcare Real Estate Outlook compares the paths open to health systems. Download now →",
  head_b="Compare the cost of owning, leasing or partnering on your next MOB",
  why="2026 light magazine layout. Cover and pages drawn from the 2027 outlook until the designed PDF is final."),
 dict(id="P-05", slug="Magazine-Dark", layout="pd dark", angle="Priorities",
  h1="<em>The Healthcare<br>Real Estate Outlook:</em>",
  sub="Four priorities for health systems planning projects in 2027.",
  cta="Download Now",
  intro_a="Four priorities for 2027: start with service-line economics, compare every space option, choose the capital structure deliberately and bring delivery expertise forward. 📥 Download →",
  intro_b="Demand, capital, delivery and policy point to four priorities for 2027. Get the 2027 Healthcare Real Estate Outlook and see who belongs at the table for each →",
  head_b="Four priorities for your 2027 outpatient and capital plans",
  why="2026 dark magazine layout, with the outlook's four priorities as the hook."),
 dict(id="P-06", slug="New-Supply", layout="pf", photo="baptist_mob.jpg", pos="62% 50%", angle="Supply",
  h1="<em>The 2027 Healthcare Real Estate Outlook:</em>",
  sub="New outpatient space is arriving well below the usual pace.",
  cta="Download the Outlook",
  intro_a="Developers completed 264,000 sq. ft. of medical outpatient space in Q3 2026. The 10-year quarterly average is 2 million to 3 million. 📊 Read the 2027 Healthcare Real Estate Outlook →",
  intro_b="Lease, convert or build? With little new space arriving, the 2027 Healthcare Real Estate Outlook shows when each option works. Download now →",
  head_b="Only 264,000 sq. ft. of new MOB space opened in Q3 2026",
  why="2026 photo-and-button layout. The button now asks for the download, the campaign goal."),
 dict(id="P-07", slug="Investment", layout="pb pill", photo="bamc_atrium.jpg", pos="center 70%", angle="Capital",
  h1="<em>Healthcare Real Estate Outlook:</em> What $14.8B in MOB Investment Means for 2027",
  cta="Download The Outlook",
  intro_a="MOB investment sales reached $14.8 billion over the trailing four quarters, up 58%. 📊 See what it means for health system projects in the 2027 Healthcare Real Estate Outlook →",
  intro_b="Investors are back in medical outpatient buildings, and they are selective. Get the 2027 Healthcare Real Estate Outlook to compare ownership, leasing and partnership paths →",
  head_b="Investors put $14.8B into MOBs. See what it means for your plans.",
  why="Same title style as the 2026 cap-rate ad, with the 2027 capital number."),
 dict(id="P-08", slug="Bid-Prices", layout="pb wide", photo="bamc_ext.jpg", pos="center 62%", angle="Cost",
  h1="How health system leaders <em>plan around rising bid prices</em> in 2027.",
  cta="Download The 2027 Healthcare Real Estate Outlook",
  intro_a="Contractor bid prices are forecast to rise 3.1% to 4.2% in 2027, above the 2% to 3% that was normal before 2020. 📊 The 2027 Healthcare Real Estate Outlook shows what to settle early →",
  intro_b="A late site decision delays entitlements, and deferred procurement exposes the budget to price increases. Download the 2027 Healthcare Real Estate Outlook →",
  head_b="Bid prices could rise up to 4.2% in 2027. Plan your project early.",
  why="Same layout and phrasing as the 2026 de-risk delivery ad, with the 2027 cost forecast."),
]
for a in ADS_P:
    a.setdefault("head_a", HEAD_A); a["kind"] = "awareness"; a["src"] = "outlook"

CSS_P = r""":host{all:initial;display:block;width:1200px;height:1200px;font-family:'Archivo',sans-serif}
:host{--navy:#033D51;--deep:#022B3A;--y:#EBBC4E;--light:#F2F4F5}
*{box-sizing:border-box;margin:0;padding:0}
.ad{position:relative;width:1200px;height:1200px;overflow:hidden;color:#fff;background:var(--deep)}
.ad em{font-style:normal;font-weight:700;color:var(--y)}
.lg{position:absolute;top:110px;left:92px;width:280px}
.hd h1{font-weight:400;line-height:1.16;letter-spacing:-.005em}
.ph{position:absolute;background-size:cover;background-repeat:no-repeat}
.vline{position:absolute;left:92px;display:flex;align-items:stretch;gap:30px}
.vline i{width:6px;background:var(--y)}
.vline span{font-size:34px;font-weight:600;line-height:1.3;max-width:640px;padding:6px 0}
/* A: navy panel left, photo strip right; text centered in the panel */
.pa{background:linear-gradient(160deg,#022B3A 0%,#033D51 100%)}
.pa .ph{left:870px;right:0;top:0;bottom:0}
.pa .ph::before{content:"";position:absolute;left:0;top:0;bottom:0;width:12px;background:var(--y)}
.col{position:absolute;left:92px;top:236px;bottom:96px;display:flex;flex-direction:column;justify-content:center}
.col .vline,.col .btn,.col .sub{position:static}
.pa .col{width:720px}
.pa h1{font-size:80px;line-height:1.14}
.pa .col .vline{margin-top:60px}
/* B: deep navy text block, photo band fills the rest under a yellow seam */
.pb{background:var(--deep);display:flex;flex-direction:column}
.pb .top{flex:0 0 auto;display:flex;flex-direction:column;padding:236px 92px 80px}
.pb .ph{position:relative;flex:1 1 auto}
.pb .ph::before{content:"";position:absolute;left:0;right:0;top:0;height:12px;background:var(--y)}
.pb h1{font-size:84px;font-weight:500;line-height:1.1}
.pb .top .vline{position:static;margin-top:48px}
.pb.pill h1,.pb.wide h1{font-weight:400;font-size:76px;line-height:1.12}
.btn{position:absolute;left:92px;background:#fff;color:var(--navy);border-radius:999px;display:flex;align-items:center;justify-content:center;font-weight:700;white-space:nowrap}
.pb .top .btn{position:static;align-self:flex-start;margin-top:52px;padding:30px 60px;font-size:36px;line-height:1}
.pb.wide .top .btn{align-self:stretch;font-size:34px}
/* C: navy gradient, three pages */
.pc{background:radial-gradient(120% 90% at 30% 10%,#0B5470 0%,#033D51 45%,#022B3A 100%)}
.tx{position:absolute;left:92px;right:80px;top:226px;display:flex;flex-direction:column}
.tx .hd{position:relative}
.pc h1,.pd h1{font-size:88px;line-height:1.06}
.tx .sub{position:static;font-size:44px;font-weight:300;line-height:1.24;margin-top:16px}
.tx .dl{position:static;margin-top:32px;font-size:34px;font-weight:700;display:flex;gap:16px;align-items:center}
.tx .dl::before{content:"";width:56px;height:6px;background:var(--y)}
.sub{position:absolute;left:92px;right:80px;font-size:48px;font-weight:300;line-height:1.22}
.pages{position:absolute;left:92px;right:92px;top:640px;height:500px;display:grid;grid-template-columns:repeat(3,1fr);gap:46px}
.pages>div{box-shadow:0 18px 40px rgba(0,0,0,.45)}
/* D: magazine on light gray (navy type), or on navy */
.pd{background:linear-gradient(180deg,#F7F8F9 0%,#F2F4F5 45%,#DCDDE0 100%);color:var(--navy)}
.pd em{color:var(--navy)}
.pd.dark{background:radial-gradient(130% 100% at 30% 0%,#0B5470 0%,#033D51 55%,#022B3A 100%);color:#fff}
.pd.dark em{color:var(--y)}
.mag{position:absolute;left:200px;top:670px;width:860px;height:500px}
.spread{position:absolute;left:0;top:60px;width:600px;height:400px;display:grid;grid-template-columns:1fr 1fr;transform:rotate(-17deg) skewX(8deg);transform-origin:50% 50%;box-shadow:0 26px 50px rgba(0,0,0,.35)}
.mag .cv{position:absolute;left:500px;top:10px;width:310px;height:420px;transform:rotate(-6deg);box-shadow:0 26px 50px rgba(0,0,0,.4)}
/* F: photo with a navy wash on the left, yellow button; text centered in the panel */
.pf .ph{inset:0}
.pf .shade{position:absolute;left:0;top:0;bottom:0;width:860px;background:linear-gradient(180deg,rgba(2,43,58,.88),rgba(2,43,58,.93))}
.pf .shade::after{content:"";position:absolute;right:0;top:0;bottom:0;width:12px;background:var(--y)}
.pf .col{width:690px}
.pf h1{font-size:78px;line-height:1.1}
.pf .col .sub{font-size:42px;margin-top:32px}
.pf .col .btn{align-self:flex-start;margin-top:60px;padding:32px 64px;border-radius:0;background:var(--y);color:var(--deep);font-size:36px;line-height:1}
/* mock pages (drawn from the outlook's content) */
.cover{position:relative;overflow:hidden;background:linear-gradient(180deg,#033D51 0%,#022B3A 100%);color:#fff;border-top:6px solid #EBBC4E}
.cover .cimg{position:absolute;left:0;right:0;bottom:0;height:52%;background-size:cover;background-position:center 60%}
.cover .clg{position:absolute;top:7%;left:9%;width:30%}
.cover .ct{position:absolute;top:17%;left:9%;right:6%;font-size:23px;line-height:1.1;font-family:'Archivo',sans-serif;font-weight:800;font-stretch:80%}
.cover .ct b{font-weight:800}
.cover .ci{position:absolute;top:36%;left:9%;font-size:12px;font-weight:600;opacity:.9}
.pg{position:relative;background:#fff;color:#111;padding:9% 9%}
.pg .plg{width:26%;display:block;margin-bottom:8%}
.pg .pt{font-size:15px;font-weight:700;line-height:1.2;margin-bottom:7%}
.pg .ln{height:5px;background:#c9ccd0;margin:0 0 9px}
.pg .ln.s{width:70%}.pg .ln.m{width:88%}
.pg .bars{display:flex;align-items:flex-end;gap:8px;height:22%;margin:8% 0}
.pg .bars i{flex:1;background:#c3c7cc}.pg .bars i.on{background:#033D51}
.pg .pt{font-family:'Archivo',sans-serif;font-stretch:85%;font-weight:800;color:#033D51}
.pg .tb{display:grid;grid-template-columns:1fr 1fr;gap:6px 10px;margin:6% 0}
.pg .tb i{height:5px;background:#c9ccd0}.pg .tb i.h{background:#033D51}
"""


def cover(photo_url, big=False):
    return (f'<div class="cover cv"><div class="cimg" style="background-image:url({photo_url})"></div><img class="clg" src="live/img/logo_white.png" alt="">'
            f'<div class="ct"><b>2027 Healthcare</b><br>Real Estate Outlook</div><div class="ci">What\'s Inside</div></div>')


def page_a():
    lines = "".join(f'<div class="ln {c}"></div>' for c in ["", "m", "", "s", "", "m", ""])
    return f'<div class="pg"><img class="plg" src="live/img/logo_black.png" alt=""><div class="pt">2027 Healthcare Real Estate Outlook: 2027 at a glance</div><div class="tb">' + "".join('<i class="h"></i><i></i>' if k == 0 else '<i></i><i></i>' for k in range(6)) + f'</div>{lines}</div>'


def page_b():
    lines = "".join(f'<div class="ln {c}"></div>' for c in ["", "m", "s", "", "m"])
    bars = '<div class="bars"><i class="on" style="height:90%"></i><i style="height:40%"></i><i class="on" style="height:80%"></i><i style="height:30%"></i><i class="on" style="height:62%"></i><i style="height:22%"></i></div>'
    return f'<div class="pg"><img class="plg" src="live/img/logo_black.png" alt=""><div class="pt">Outpatient demand is growing, and it is uneven</div>{lines}{bars}<div class="ln s"></div><div class="ln"></div></div>'


def markup_p(a):
    L = a["layout"]; base = L.split()[0]
    logo = '<img class="lg" src="live/img/logo_white.png" alt="Boldt">'
    ph = f'<div class="ph" style="background-image:url(live/img/{a.get("photo", "")});background-position:{a.get("pos", "center")}"></div>' if a.get("photo") else ""
    if base == "pa":
        body = f'{ph}{logo}<div class="col"><div class="hd"><h1 data-fit="80" data-min="54" data-fit-h="0">{a["h1"]}</h1></div><div class="vline cta"><i></i><span>{E(a["cta"])}</span></div></div>'
    elif base == "pb":
        if "pill" in L or "wide" in L:
            body = f'{logo}<div class="top"><div class="hd"><h1 data-fit="76" data-min="50" data-fit-h="0">{a["h1"]}</h1></div><span class="btn cta">{E(a["cta"])}</span></div>{ph}'
        else:
            body = f'{logo}<div class="top"><div class="hd"><h1 data-fit="84" data-min="56" data-fit-h="0">{a["h1"]}</h1></div><div class="vline cta"><i></i><span>{E(a["cta"])}</span></div></div>{ph}'
    elif base == "pc":
        pages = f'<div class="pages mock">{cover("live/img/bamc_ext.jpg")}{page_a()}{page_b()}</div>'
        body = f'{logo}<div class="tx"><div class="hd"><h1 data-fit="84" data-min="60" data-fit-h="0">{a["h1"]}</h1></div><p class="sub">{E(a["sub"])}</p><span class="dl cta">{E(a["cta"])}</span></div>{pages}'
    elif base == "pd":
        lg = logo if "dark" in L else '<img class="lg" src="live/img/logo_black.png" alt="Boldt">'
        mag = f'<div class="mag mock"><div class="spread">{page_a()}{page_b()}</div>{cover("live/img/bamc_ext.jpg")}</div>'
        body = f'{lg}<div class="tx"><div class="hd"><h1 data-fit="84" data-min="60" data-fit-h="0">{a["h1"]}</h1></div><p class="sub">{E(a["sub"])}</p><span class="dl cta">{E(a["cta"])}</span></div>{mag}'
    elif base == "pf":
        body = f'{ph}<div class="shade"></div>{logo}<div class="col"><div class="hd"><h1 data-fit="78" data-min="52" data-fit-h="0">{a["h1"]}</h1></div><p class="sub">{E(a["sub"])}</p><span class="btn cta">{E(a["cta"])}</span></div>'
    else:
        raise ValueError(L)
    return f'<div class="ad {L}" id="ad-{a["id"]}">{body}</div>'
