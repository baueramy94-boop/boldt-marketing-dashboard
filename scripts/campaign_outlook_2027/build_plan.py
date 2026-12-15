"""Campaign plan page: plan.html (self-contained)."""
import html, os
import content as C
from ad_copy import ADS, SRC
from build_lp import FONT, LOGO_W, IMG
from build_ads import fname
from doc_ad import DOC
E = html.escape
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")
money = lambda v: f"${v:,.0f}"


def spend_chart():
    mx = max(x[1] for x in C.SPEND26); tot = sum(x[1] for x in C.SPEND26); out = ""
    for lab, sp, cv in C.SPEND26:
        on = lab == "Image ads"
        out += (f'<div class="br{" on" if on else ""}"><span class="bl">{E(lab)}</span><div class="bt"><div class="bb" style="width:{sp / mx * 100:.1f}%"></div>'
                f'<span class="bv" style="left:{sp / mx * 100:.1f}%">{money(sp)} · {sp / tot * 100:.0f}% of spend · {cv} conversion{"s" if cv != 1 else ""}</span></div></div>')
    return out


def angle_chart():
    out = ""
    for lab, imp, ctr, cv, cpc in C.ANGLES26:
        on = lab.startswith("Outpatient")
        out += (f'<div class="br{" on" if on else ""}"><span class="bl">{E(lab)}</span><div class="bt"><div class="bb" style="width:{ctr / 2.4 * 100:.1f}%"></div>'
                f'<span class="bv" style="left:{ctr / 2.4 * 100:.1f}%">{ctr:.2f}% CTR · {cv} conversions{" at " + money(cpc) + " each" if cpc else ""}</span></div></div>')
    return out


def month_chart():
    mx = max(m[1] for m in C.MONTHS26); out = ""
    for m, imp, ctr in C.MONTHS26:
        on = m == "Oct"
        out += f'<div class="mc{" on" if on else ""}"><span class="mv">{ctr:.2f}%</span><div class="mb" style="height:{imp / mx * 100:.1f}%"></div><span class="ml">{m}</span></div>'
    return out


CSS = """@font-face{font-family:'Archivo';src:url(%FONT%) format('woff2');font-weight:100 900;font-stretch:62% 125%;font-display:swap}
:root{--navy:#033D51;--deep:#022B3A;--y:#EBBC4E;--gray:#616266;--lg:#DCDDE0;--bar:#C3C7CC;--ink:#14232A;--soft:#F3F4F6}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;font-family:Archivo,system-ui,sans-serif;color:var(--ink);font-size:16.5px;line-height:1.55;background:var(--soft)}
h1,h2,h3{font-weight:800;font-stretch:75%;line-height:1.04;letter-spacing:-.01em;color:var(--navy);margin:0;text-wrap:balance}
p,li,td{text-wrap:pretty}a{color:var(--navy)}
.top{background:var(--navy);color:#fff;border-bottom:6px solid var(--y)}
.top .in{max-width:1180px;margin:0 auto;padding:34px 28px 30px;display:grid;grid-template-columns:1fr auto;gap:24px;align-items:end}
.top img{height:26px;margin-bottom:22px}.top h1{color:#fff;font-size:clamp(36px,5vw,60px)}.top p{margin:10px 0 0;color:#C9D6DC;max-width:760px}
.top .back{color:#fff;font-weight:700;text-decoration:none;opacity:.85;font-size:15px}
nav.toc{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1px solid var(--lg)}
nav.toc .in{max-width:1180px;margin:0 auto;padding:10px 28px;display:flex;gap:6px 18px;flex-wrap:wrap;font-size:14px;font-weight:700}
nav.toc a{text-decoration:none}
main{max-width:1180px;margin:0 auto;padding:28px 28px 70px}
section{background:#fff;border:1px solid var(--lg);padding:34px 36px;margin-bottom:22px;scroll-margin-top:56px}
section h2{font-size:clamp(30px,3.4vw,42px);margin-bottom:6px}
.lede{color:#33454D;margin:6px 0 22px;max-width:880px;font-size:17.5px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin-top:22px}
.kpis div{border-top:5px solid var(--y);padding-top:12px}.kpis b{display:block;font-size:42px;font-weight:800;font-stretch:72%;line-height:1;color:var(--navy)}.kpis span{font-size:14px;color:#33454D}
table{width:100%;border-collapse:collapse;font-size:15px}
th{text-align:left;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--gray);padding:10px 12px;border-bottom:3px solid var(--navy);vertical-align:bottom}
td{padding:12px;border-bottom:1px solid var(--lg);vertical-align:top}td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
tr.tot td{font-weight:800;color:var(--navy);border-top:2px solid var(--navy)}
.find{display:grid;gap:0;border-top:3px solid var(--navy)}
.f{display:grid;grid-template-columns:1.05fr 1.5fr 1.2fr;gap:22px;padding:18px 0;border-bottom:1px solid var(--lg)}
.f h3{font-size:24px}.f p{margin:0}.f .d{background:#FBF4E2;border-left:4px solid var(--y);padding:8px 12px;font-weight:600;color:var(--deep)}
.charts{display:grid;grid-template-columns:1fr;gap:22px;margin-top:26px}
.ch{border:1px solid var(--lg);padding:22px 22px 16px}.ch h3{font-size:22px}.ch .sub{color:var(--gray);font-size:13.5px;margin:4px 0 16px}
.br{display:grid;grid-template-columns:200px 1fr;gap:12px;align-items:center;margin:10px 0}
.bl{font-size:14.5px;font-weight:600}.br.on .bl{color:var(--navy);font-weight:800}
.bt{position:relative;height:26px;margin-right:340px}.bb{position:absolute;left:0;top:0;bottom:0;background:var(--bar)}.br.on .bb{background:var(--navy)}
.bv{position:absolute;top:50%;transform:translateY(-50%);padding-left:8px;font-size:13px;font-weight:700;color:var(--gray);white-space:nowrap}.br.on .bv{color:var(--navy)}
.months{display:grid;grid-template-columns:repeat(12,1fr);gap:8px;height:210px;align-items:end;border-bottom:2px solid var(--lg);margin:26px 0 34px}
.mc{display:flex;flex-direction:column;justify-content:flex-end;height:100%;position:relative}
.mb{background:var(--bar)}.mc.on .mb{background:var(--navy)}
.mv{font-size:12px;font-weight:700;text-align:center;color:var(--gray);margin-bottom:4px}.mc.on .mv{color:var(--navy)}
.ml{position:absolute;top:100%;left:0;right:0;text-align:center;font-size:12.5px;font-weight:600;margin-top:6px}
.note{font-size:13px;color:var(--gray);margin-top:14px}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:22px}
.tw{overflow-x:auto}#budget table{font-size:13.5px}#budget td,#budget th{padding:9px 7px}
.card{border:1px solid var(--lg);border-top:5px solid var(--navy);padding:18px 20px}
.card h3{font-size:22px;margin-bottom:6px}.card .m{font-size:13.5px;color:var(--gray);margin:0 0 10px}
.card .sb{font-weight:700;color:var(--navy);margin:8px 0 2px;font-size:14.5px}
.card .body{white-space:pre-line;font-size:15px;background:var(--soft);padding:12px 14px;margin-top:8px}
.approve{display:inline-block;background:#FBF4E2;border:1px solid var(--y);color:var(--deep);font-size:12px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;padding:2px 8px;margin-bottom:8px}
.adrow{display:grid;grid-template-columns:150px 1fr;gap:18px;padding:14px 0;border-bottom:1px solid var(--lg)}
.adrow img{width:150px;height:150px;display:block;border:1px solid var(--lg)}
.adrow h3{font-size:20px}.adrow dl{margin:6px 0 0;display:grid;grid-template-columns:90px 1fr;gap:4px 12px;font-size:14px}.adrow dt{font-weight:700;color:var(--gray)}.adrow dd{margin:0}
.kw{display:flex;flex-wrap:wrap;gap:6px}.kw span{background:var(--soft);border:1px solid var(--lg);padding:3px 9px;font-size:13.5px}
ol.open li{margin:8px 0}
.srcs{font-size:13.5px;columns:2;column-gap:36px}.srcs li{break-inside:avoid;margin-bottom:6px}
@media (max-width:860px){.f,.charts,.grid2{grid-template-columns:1fr}.kpis{grid-template-columns:1fr 1fr}.srcs{columns:1}section{padding:24px 20px}.top .in{grid-template-columns:1fr}
 .bt{margin-right:0}.bv{position:static;transform:none;display:block;padding:4px 0 0;white-space:normal}.br{grid-template-columns:1fr}table{font-size:13.5px}.tw{overflow-x:auto}}
@media print{nav.toc{display:none}section{break-inside:avoid}}
"""


def page():
    tot = [sum(v[i] for v in C.BUDGET.values()) for i in range(12)]
    budget_rows = "".join(f'<tr><td>{E(k)}</td>' + "".join(f'<td class="n">{money(x)}</td>' for x in v) + f'<td class="n"><b>{money(sum(v))}</b></td></tr>' for k, v in C.BUDGET.items())
    budget_rows += '<tr class="tot"><td>Total</td>' + "".join(f'<td class="n">{money(x)}</td>' for x in tot) + f'<td class="n">{money(sum(tot))}</td></tr>'
    find = "".join(f'<div class="f"><h3>{E(h)}</h3><p>{E(d)}</p><p class="d">{E(x)}</p></div>' for h, d, x in C.FINDINGS)
    aud = "".join(f"<tr><td><b>{E(a)}</b></td><td>{E(b)}</td></tr>" for a, b in C.AUDIENCE)
    ch = "".join(f'<tr><td><b>{E(a)}</b></td><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td><td class="n">{money(e) if e else "None"}</td><td>{E(f)}</td></tr>' for a, b, c, d, e, f in C.CHANNELS)
    tests = "".join(f"<tr><td><b>{E(a)}</b></td><td>{E(b)}</td><td>{E(c)}</td></tr>" for a, b, c in C.TESTS)
    kp = "".join(f'<tr><td>{E(a)}</td><td class="n">{E(b)}</td><td class="n"><b>{E(c)}</b></td></tr>' for a, b, c in C.KPIS)
    cal = "".join(f"<tr><td class='n'><b>{E(a)}</b></td><td><b>{E(b)}</b></td><td>{E(c)}</td></tr>" for a, b, c in C.CALENDAR)
    ads = ""
    for a in ADS:
        ads += (f'<div class="adrow"><img src="ads/{fname(a)}.png" alt=""><div><h3>{a["id"]}: {E(a["h1"])}</h3><dl>'
                f'<dt>Angle</dt><dd>{E(a["angle"])}, {E(a["kind"])}</dd><dt>Headline A</dt><dd>{E(a["head_a"])}</dd><dt>Headline B</dt><dd>{E(a["head_b"])}</dd>'
                f'<dt>Why</dt><dd>{E(a["why"])}</dd></dl></div></div>')
    doc = "".join(f'<tr><td><b>{E(k)}</b></td><td>{v}</td></tr>' for k, v in DOC)
    emails = "".join(f'<div class="card"><h3>{E(e["n"])}</h3><p class="m">{E(e["send"])} · {E(e["to"])}</p><p class="sb">Subject A: {E(e["subj_a"])}</p><p class="sb">Subject B: {E(e["subj_b"])}</p><p class="m">Preview text: {E(e["pre"])}</p><div class="body">{E(chr(10).join(e["body"]))}</div></div>' for e in C.EMAILS)
    sales = "".join(f'<div class="card"><span class="approve">Draft for Chris White to approve</span><h3>{E(e["n"])}</h3><p class="m">{E(e["send"])} · {E(e["to"])}</p><p class="sb">Subject: {E(e["subj"])}</p><div class="body">{E(chr(10).join(e["body"]))}</div></div>' for e in C.SALES)
    posts = "".join(f'<div class="card"><h3>Post {i + 1}: {E(t)}</h3><p class="m">{E(d)} · Image: ad {E(img)} with the button line removed</p><div class="body">{E(b)}</div></div>' for i, (d, t, b, img) in enumerate(C.POSTS))
    G = C.GOOGLE
    google = (f'<p>{E(G["where"])}</p><p class="sb" style="font-weight:700;color:var(--navy)">Keywords (phrase match)</p><div class="kw">{"".join(f"<span>{E(k)}</span>" for k in G["keywords"])}</div>'
              f'<p class="sb" style="font-weight:700;color:var(--navy);margin-top:14px">Negative keywords</p><div class="kw">{"".join(f"<span>{E(k)}</span>" for k in G["negatives"])}</div>'
              f'<div class="grid2" style="margin-top:18px"><div><p class="sb" style="font-weight:700;color:var(--navy)">Headlines (30 characters max)</p><table>{"".join(f"<tr><td>{E(h)}</td><td class=n>{len(h)}</td></tr>" for h in G["headlines"])}</table></div>'
              f'<div><p class="sb" style="font-weight:700;color:var(--navy)">Descriptions (90 characters max)</p><table>{"".join(f"<tr><td>{E(h)}</td><td class=n>{len(h)}</td></tr>" for h in G["descriptions"])}</table></div></div>'
              f'<p class="note">Google Ads conversions are left out of dashboard reporting, so this ad group is judged on landing page sessions in Factors and form fills in HubSpot.</p>')
    naming = "".join(f"<tr><td><b>{E(a)}</b></td><td>{E(b)}</td></tr>" for a, b in C.NAMING)
    opens = "".join(f"<li>{E(x)}</li>" for x in C.OPEN_ITEMS)
    srcs = "".join(f'<li><a href="{E(u)}" target="_blank" rel="noopener">{E(t)}</a></li>' for t, u in C.SOURCES)
    Y = C.Y26
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>2027 Healthcare Real Estate Outlook: campaign plan</title><style>{CSS.replace('%FONT%', FONT)}</style></head><body>
<header class="top"><div class="in"><div><img src="{LOGO_W}" alt="Boldt"><h1>2027 Healthcare Real Estate Outlook: campaign plan</h1>
<p>A multichannel campaign for the 2027 outlook, built from how the 2026 outlook performed. Healthcare only. Prepared December 15, 2026. Target launch {E(C.LAUNCH)}.</p></div>
<a class="back" href="/index.html#campaigns">&larr; Campaigns</a></div></header>
<nav class="toc"><div class="in"><a href="#summary">Summary</a><a href="#y2026">What 2026 showed</a><a href="#audience">Audience</a><a href="#channels">Channels</a><a href="#ads">LinkedIn ads</a><a href="#tests">Tests</a><a href="#budget">Budget</a><a href="#kpis">Targets</a><a href="#calendar">Calendar</a><a href="#email">Email</a><a href="#sales">Sales</a><a href="#organic">Organic</a><a href="#google">Google</a><a href="#tracking">Tracking</a><a href="#open">Open items</a></div></nav>
<main>
<section id="summary"><h2>Summary</h2><p class="lede">The 2027 campaign keeps what worked in 2026 (single-image LinkedIn ads with a market reading, running all year) and fixes what didn't: clicks went to a page with no form, one document ad took over half the budget, and headlines were never tested.</p>
 <div class="kpis"><div><b>13</b><span>LinkedIn image ads: 11 awareness, 2 retargeting</span></div><div><b>{money(sum(tot))}</b><span>Proposed budget, the same as 2026's {money(Y["spend"])}</span></div><div><b>40</b><span>Named leads targeted, against 13 in 2026</span></div><div><b>Jan 12</b><span>Target launch, with a second push in October</span></div></div>
 <p class="note">Also in the campaign: the document ad (the designed PDF Boldt provides), a landing page with a form, three HubSpot emails, two sales emails for Chris White, six LinkedIn posts and one Google search ad group.</p></section>
<section id="y2026"><h2>What the 2026 outlook campaign showed</h2><p class="lede">{money(Y["spend"])} on LinkedIn across the year: {Y["impr"]:,} impressions, {Y["clicks"]:,} clicks and {Y["conv"]} LinkedIn conversions. Each finding below sets a decision for 2027.</p>
 <div class="find">{find}</div>
 <div class="charts"><div class="ch"><h3>Image ads earned 32 of 44 conversions on 26% of the spend.</h3><p class="sub">2026 outlook LinkedIn spend and conversions by format</p>{spend_chart()}</div>
 <div class="ch"><h3>Demand ads converted at $92 each. Capital ads drew none.</h3><p class="sub">2026 outlook image ads by angle</p>{angle_chart()}</div></div>
 <div class="ch" style="margin-top:22px"><h3>October was the second-biggest month, ten months after launch.</h3><p class="sub">2026 outlook image ads: impressions by month (bars) and CTR (labels)</p><div class="months">{month_chart()}</div></div>
 <p class="note">{E(C.DATA_NOTE)}</p></section>
<section id="audience"><h2>Audience</h2><p class="lede">Real estate, facilities, construction, finance and strategy leaders at health systems. In October 2026, 38% of healthcare LinkedIn impressions reached clinical titles, so clinical functions are excluded.</p><div class="tw"><table>{aud}</table></div></section>
<section id="channels"><h2>Channels</h2><div class="tw"><table><thead><tr><th>Channel</th><th>Job</th><th>Assets</th><th>Audience</th><th>Budget</th><th>Timing</th></tr></thead><tbody>{ch}</tbody></table></div></section>
<section id="ads"><h2>LinkedIn ads</h2><p class="lede">Review, edit and approve each ad on the <a href="ads.html">ads review page</a>. Every awareness ad sends people to the landing page.</p>{ads}
 <h3 style="font-size:26px;margin:26px 0 8px">Document ad</h3><div class="tw"><table>{doc}</table></div></section>
<section id="tests"><h2>Tests</h2><p class="lede">A finding needs 10,000 impressions and at least two ads. Anything smaller is reported as directional.</p><div class="tw"><table><thead><tr><th>Test</th><th>Setup</th><th>How it's called</th></tr></thead><tbody>{tests}</tbody></table></div></section>
<section id="budget"><h2>Budget by month</h2><p class="lede">A proposal at the 2026 total. Awareness is heaviest January to March and again in October. Message ads, which spent $3,491 in 2026 with no conversions, are not funded.</p>
 <div class="tw"><table><thead><tr><th>Line</th>{"".join(f"<th>{m}</th>" for m in C.MONTHS)}<th>Year</th></tr></thead><tbody>{budget_rows}</tbody></table></div></section>
<section id="kpis"><h2>Targets</h2><div class="tw"><table><thead><tr><th>Measure</th><th>2026 outlook</th><th>2027 target</th></tr></thead><tbody>{kp}</tbody></table></div><p class="note">Reported monthly in the dashboard's paid media and creative pages. Account journeys end at MQL.</p></section>
<section id="calendar"><h2>Calendar</h2><div class="tw"><table><tbody>{cal}</tbody></table></div></section>
<section id="email"><h2>HubSpot emails</h2><div class="grid2">{emails}</div></section>
<section id="sales"><h2>Sales follow-up</h2><p class="lede">Sent by Chris White from his own inbox. The 13 people who downloaded the 2026 outlook through LinkedIn are the first list.</p><div class="grid2">{sales}</div></section>
<section id="organic"><h2>LinkedIn organic posts</h2><p class="lede">Company page, Tuesdays from launch. Ask the sales team to reshare each one.</p><div class="grid2">{posts}</div></section>
<section id="google"><h2>Google search</h2>{google}</section>
<section id="tracking"><h2>Names and tracking</h2><div class="tw"><table>{naming}</table></div></section>
<section id="open"><h2>Open items</h2><ol class="open">{opens}</ol></section>
<section><h2>Sources</h2><p class="note" style="margin-top:0">Every figure in the ads, landing page, emails and posts comes from the 2027 outlook. Its sources:</p><ol class="srcs">{srcs}</ol></section>
</main>
<script>(function(){{document.querySelectorAll('h1,h2,h3,p,li,td,dd').forEach(function(el){{var w=el.lastChild;while(w&&w.nodeType!==3)w=w.lastChild||w.previousSibling;if(!w)return;var t=w.nodeValue,i=t.replace(/\\s+$/,'').lastIndexOf(' ');if(i<1)return;var b=t;w.nodeValue=t.slice(0,i)+'\\u00a0'+t.slice(i+1);if(el.scrollWidth>el.clientWidth+1)w.nodeValue=b;}});}})();</script>
</body></html>"""


if __name__ == "__main__":
    p = page(); open(os.path.join(SITE, "plan.html"), "w").write(p); print("plan", len(p) // 1024, "KB")
