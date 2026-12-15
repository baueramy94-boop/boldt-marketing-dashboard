"""Landing page for the 2027 Healthcare Real Estate Outlook (one self-contained HTML file)."""
import base64, html, os, io
from PIL import Image
from content import SOURCES
HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(HERE, "site")
E = html.escape


def b64(path, w=None, q=80):
    if path.endswith(".jpg"):
        im = Image.open(path).convert("RGB")
        if w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=q, optimize=True, progressive=True)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    mime = "font/woff2" if path.endswith(".woff2") else "image/png"
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


IMG = lambda n, w=1600: b64(os.path.join(SITE, "live/img", n), w)
FONT = b64(os.path.join(SITE, "live/fonts/archivo.woff2"))
LOGO_B = b64(os.path.join(SITE, "live/img/logo_black.png")); LOGO_W = b64(os.path.join(SITE, "live/img/logo_white.png"))

GLANCE = [
 ("Outpatient volume growth, 2026 to 2036 (forecast)", "+20%, compared with +7% for inpatient discharges", "Growth is concentrated outside the hospital."),
 ("Medical outpatient building (MOB) vacancy, Q3 2026", "9.7%, down for a third straight quarter", "Existing buildings offer fewer leasing options."),
 ("New MOB space completed, Q3 2026", "264,000 sq. ft., compared with just over 1 million a year earlier", "Little new supply is arriving."),
 ("MOB investment sales, trailing four quarters", "$14.8 billion, up 58%", "Investor capital is available for well-structured projects."),
 ("Federal funds target range", "3.75% to 4.00%, held on October 28", "Plan around today's cost of capital."),
 ("Contractor bid prices, 2027 (forecast)", "+3.1% to +4.2%", "Delay adds cost."),
 ("Medicare outpatient payment update, 2027", "+2.3%, with 637 services leaving the inpatient-only list", "More care can move. Payment is rising more slowly than construction costs."),
]
FIG1 = [("All service lines", 20, 7), ("Cardiovascular", 29, 13), ("Neurosciences", 27, 11), ("Behavioral health", 22, 7), ("Cancer", 20, 2), ("Orthopedics", 17, -4), ("Women's health", 9, -6)]
OPTIONS = [("Lease existing medical space", "The service needs standard clinic space and the right submarket has availability.", "Few vacancies in the best locations, limited ability to change the layout, and rent growth at renewal."),
           ("Convert another property type", "A well-located building is available and the clinical program is light on imaging and procedures.", "Structural, mechanical and parking limits, and code upgrades that change the budget."),
           ("Develop a purpose-built facility", "The program includes procedures, imaging or several service lines, or the site is strategic for the long term.", "A longer lead time, entitlement and construction risk, and the need to choose a capital structure.")]
PRIORITIES = [("Start with service-line economics", "Which services are growing in this submarket? What will they be paid in 2027 and after? What access and capacity goals must the project meet?", "Strategy, service-line leaders and finance"),
              ("Compare every space option", "Can existing medical space or a conversion meet the clinical need? What is the total occupancy cost of each option over the full term?", "Real estate, facilities and operations"),
              ("Choose the capital structure deliberately", "Do we want to own this building, and when? How does each structure affect debt capacity, accounting and governance?", "Finance, treasury and legal"),
              ("Bring delivery expertise forward", "Are site, design, approvals, equipment and procurement connected before the scope and opening date are fixed?", "Facilities, construction and supply chain")]


def fig1():
    lo, hi = -8, 32; X = lambda v: (v - lo) / (hi - lo) * 100
    z = X(0); rows = ""
    for lab, o, i in FIG1:
        def bar(v, cls):
            left, w = (z, X(v) - z) if v >= 0 else (X(v), z - X(v))
            sign = "+" if v > 0 else ("" if v == 0 else "−")
            return f'<div class="gb {cls}" style="left:{left:.2f}%;width:{w:.2f}%"></div><span class="gv {cls}" style="{"left:" + format(X(v), ".2f") + "%" if v >= 0 else "right:" + format(100 - X(v), ".2f") + "%"}">{sign}{abs(v)}%</span>'
        rows += f'<div class="gr"><span class="gl{" all" if lab.startswith("All") else ""}">{E(lab)}</span><div class="gt"><div class="g1">{bar(o, "o")}</div><div class="g2">{bar(i, "i")}</div></div></div>'
    return f'<div class="gchart" style="--z:{z:.2f}%"><div class="key"><span><i class="o"></i>Outpatient volume</span><span><i class="i"></i>Inpatient discharges</span></div>{rows}<div class="zero"></div></div>'


def fig2():
    cols = [("Q3 2026", 0.264, "264,000", 1, 0), ("Q3 2025", 1.03, "Just over 1 million", 0, 0), ("Quarterly average, past decade", 3.0, "2 million to 3 million", 0, 1), ("Net absorption, Q3 2026", 0.931, "931,000", 0, 0)]
    out = ""
    for lab, v, t, on, rng in cols:
        h = v / 3.2 * 100
        inner = f'<i style="height:{100/3:.2f}%"></i>' if rng else ""
        tt = E(t).replace("2 million to 3 million", "2&nbsp;million to&nbsp;3&nbsp;million").replace("over 1 million", "over 1&nbsp;million")
        out += f'<div class="vc{" on" if on else ""}"><span class="vv">{tt}</span><div class="vb" style="height:{h:.2f}%">{inner}</div><span class="vl">{E(lab)}</span></div>'
    return f'<div class="vchart">{out}</div>'


def fig3():
    rows = [("Contractor bid prices, 2027 forecast", 3.1, 4.2, "+3.1% to +4.2%", 1), ("Contractor bid prices, 2026 forecast", 3.5, 4.6, "+3.5% to +4.6%", 0), ("Bid price norm before 2020", 2.0, 3.0, "2% to 3% a year", 0), ("Medicare outpatient payment update, 2027", 2.3, 2.3, "+2.3%", 0)]
    mx = 6.0; out = ""
    for lab, a, b, t, on in rows:
        hatch = f'<i style="left:{a / b * 100:.2f}%"></i>' if b > a else ""
        out += f'<div class="hr{" on" if on else ""}"><span class="hl">{E(lab)}</span><div class="ht"><div class="hbar" style="width:{b / mx * 100:.2f}%">{hatch}</div><span class="hv" style="left:{b / mx * 100:.2f}%">{E(t)}</span></div></div>'
    return f'<div class="hchart">{out}</div>'


CSS = """@font-face{font-family:'Archivo';src:url(%FONT%) format('woff2');font-weight:100 900;font-stretch:62% 125%;font-display:swap}
:root{--navy:#033D51;--deep:#022B3A;--y:#EBBC4E;--gray:#616266;--lg:#DCDDE0;--bar:#C3C7CC;--ink:#14232A;--soft:#F3F4F6}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;font-family:Archivo,system-ui,sans-serif;color:var(--ink);font-size:18px;line-height:1.55;background:#fff}
h1,h2,h3{font-weight:800;font-stretch:75%;line-height:1.02;letter-spacing:-.01em;color:var(--navy);margin:0;text-wrap:balance}
p,li,td{text-wrap:pretty}
a{color:var(--navy)}
.wrap{max-width:1200px;margin:0 auto;padding:0 32px}
header.top{position:sticky;top:0;z-index:10;background:#fff;border-bottom:1px solid var(--lg)}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;height:74px}
header.top img{height:28px}
.btn{display:inline-flex;align-items:center;gap:8px;background:var(--navy);color:#fff;text-decoration:none;font-weight:700;font-size:16px;padding:12px 20px;border-radius:4px;border:0;cursor:pointer;font-family:inherit}
.btn:hover{background:var(--deep)}.btn.y{background:var(--y);color:var(--deep)}.btn.y:hover{background:#F3CB68}
/* hero */
.hero{background:var(--navy);color:#fff;position:relative;overflow:hidden}
.hero .wrap{display:grid;grid-template-columns:1.15fr .85fr;gap:56px;padding-top:72px;padding-bottom:72px;align-items:start}
.hero h1{color:#fff;font-size:clamp(46px,6.2vw,84px)}
.hero .lead{font-size:22px;line-height:1.45;color:#DCE6EA;margin:26px 0 0;max-width:620px}
.hero .meta{margin:26px 0 0;padding-top:18px;border-top:4px solid var(--y);font-size:16px;color:#A9BCC5;max-width:620px}
.hero .facts{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:40px;max-width:640px}
.hero .facts b{display:block;font-size:54px;font-weight:800;font-stretch:72%;line-height:1;color:#fff}
.hero .facts span{display:block;font-size:15.5px;color:#C9D6DC;margin-top:8px;line-height:1.35}
.formcard{background:#fff;color:var(--ink);border-top:8px solid var(--y);padding:30px 30px 26px;box-shadow:0 20px 50px rgba(0,0,0,.25)}
.formcard h2{font-size:38px}
.formcard>p{margin:8px 0 18px;color:var(--gray);font-size:16px}
form.lead{display:grid;gap:12px}
.row2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
form.lead label{display:grid;gap:4px;font-size:14px;font-weight:600;color:#33454D}
form.lead input,form.lead select{font:inherit;font-size:16px;padding:11px 12px;border:1px solid #B9C0C5;border-radius:3px;background:#fff;color:var(--ink);width:100%}
form.lead input:focus,form.lead select:focus{outline:2px solid var(--navy);outline-offset:0;border-color:var(--navy)}
form.lead input[aria-invalid=true]{border-color:#B23B2A}
form.lead button{margin-top:6px;justify-content:center;font-size:17px;padding:14px 20px}
.fine{font-size:13px;color:var(--gray);margin:2px 0 0}
.ok{background:#EAF3EE;border-left:4px solid #296C51;padding:14px 16px;font-size:16px}
.ok[hidden]{display:none}
/* photo band */
.band{height:min(46vw,520px);background-size:cover;background-position:center 42%;position:relative}
.band figcaption{position:absolute;left:0;right:0;bottom:0;background:linear-gradient(0deg,rgba(2,43,58,.85),rgba(2,43,58,0));color:#fff;padding:60px 0 22px;font-size:16px}
/* sections */
section.s{padding:84px 0}
section.s.alt{background:var(--soft)}
.sh{display:grid;grid-template-columns:1fr 1.1fr;gap:56px;align-items:end;margin-bottom:38px}
.sh h2{font-size:clamp(36px,4.4vw,58px)}
.sh p{margin:0;color:#33454D;font-size:19px}
table.t{width:100%;border-collapse:collapse;font-size:17px;background:#fff}
table.t th{text-align:left;font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--gray);font-weight:700;padding:12px 18px;border-bottom:3px solid var(--navy)}
table.t td{padding:18px;border-bottom:1px solid var(--lg);vertical-align:top}
table.t td:first-child{font-weight:700;color:var(--navy);width:32%}
table.t td:nth-child(2){font-weight:600;width:34%}
.figs{display:grid;gap:28px}
figure.fig{margin:0;background:#fff;border:1px solid var(--lg);padding:34px 36px 26px}
.fig h3{font-size:clamp(28px,3vw,38px);max-width:900px}
.fig .sub{color:var(--gray);font-size:15.5px;margin:10px 0 26px}
.fig .src{font-size:13.5px;color:var(--gray);margin-top:22px;border-top:1px solid var(--lg);padding-top:12px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:28px}
/* fig 1 */
.gchart{position:relative}
.key{display:flex;gap:26px;font-size:15px;font-weight:600;margin-bottom:14px}.key i{display:inline-block;width:14px;height:14px;margin-right:8px;vertical-align:-1px}.key i.o{background:var(--navy)}.key i.i{background:var(--bar)}
.gr{display:grid;grid-template-columns:190px 1fr;align-items:center;gap:16px;padding:8px 0;border-top:1px solid #EEF0F2}
.gl{font-size:16px;font-weight:600}.gl.all{font-weight:800;color:var(--navy)}
.gt{position:relative;display:grid;gap:5px}
.g1,.g2{position:relative;height:20px}
.gb{position:absolute;top:0;bottom:0}.gb.o{background:var(--navy)}.gb.i{background:var(--bar)}
.gv{position:absolute;top:50%;transform:translateY(-50%);font-size:14px;font-weight:700;padding:0 8px;white-space:nowrap}.gv.o{color:var(--navy)}.gv.i{color:var(--gray)}
.zero{position:absolute;top:36px;bottom:0;left:calc(190px + 16px + (100% - 206px) * var(--z) / 100%);width:2px;background:#9AA1A7}
/* fig 2 */
.vchart{display:grid;grid-template-columns:repeat(4,1fr);gap:40px;height:300px;max-width:900px;align-items:end;border-bottom:2px solid var(--lg);padding-bottom:0;margin-bottom:64px}
.vc{display:flex;flex-direction:column;justify-content:flex-end;align-items:stretch;height:100%;position:relative}
.vv{font-size:16px;font-weight:800;text-align:center;color:var(--gray);margin-bottom:8px;line-height:1.15}
.vc.on .vv{color:var(--navy)}
.vb{background:var(--bar);position:relative}.vc.on .vb{background:var(--navy)}
.vb i{position:absolute;left:0;right:0;top:0;background:repeating-linear-gradient(135deg,#E4E6E9 0 8px,#D2D5D9 8px 16px)}
.vl{position:absolute;top:100%;left:0;right:0;text-align:center;font-size:14.5px;font-weight:600;margin-top:10px;line-height:1.25}
/* fig 3 */
.hchart{display:grid;gap:18px}
.hchart{max-width:980px}.hr{display:grid;grid-template-columns:300px 1fr;gap:16px;align-items:center}
.hl{font-size:15.5px;font-weight:600;line-height:1.25}.hr.on .hl{color:var(--navy);font-weight:800}
.ht{position:relative;height:34px}
.hbar{position:absolute;left:0;top:0;bottom:0;background:var(--bar)}.hr.on .hbar{background:var(--navy)}
.hbar i{position:absolute;top:0;bottom:0;right:0;background:repeating-linear-gradient(135deg,#E4E6E9 0 8px,#D2D5D9 8px 16px)}
.hr.on .hbar i{background:repeating-linear-gradient(135deg,#5E8193 0 8px,#033D51 8px 16px)}
.hv{position:absolute;top:50%;transform:translateY(-50%);padding-left:10px;font-size:15px;font-weight:800;white-space:nowrap;color:var(--gray)}.hr.on .hv{color:var(--navy)}
/* options */
.opts{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}
.opt{background:#fff;border-top:6px solid var(--navy);padding:26px 26px 24px}
.opt h3{font-size:30px;margin-bottom:14px}
.opt dt{font-size:13px;letter-spacing:.08em;text-transform:uppercase;font-weight:700;color:var(--gray);margin-top:12px}
.opt dd{margin:4px 0 0;font-size:16.5px}
/* priorities */
.pri{display:grid;grid-template-columns:repeat(2,1fr);gap:0;border-top:3px solid var(--navy)}
.pr{padding:28px 30px 28px 0;border-bottom:1px solid var(--lg)}
.pr:nth-child(odd){border-right:1px solid var(--lg)}.pr:nth-child(even){padding-left:30px}
.pr h3{font-size:32px}
.pr p{margin:12px 0 10px;font-size:17px}
.pr .who{font-size:15px;color:var(--gray)}.pr .who b{color:var(--navy)}
/* boldt */
.boldt{background:var(--navy);color:#fff}
.boldt .wrap{display:grid;grid-template-columns:1fr 1fr;gap:0;padding:0;max-width:none}
.boldt .tx{padding:76px 56px 70px max(32px,calc((100vw - 1200px) / 2 + 32px))}
.boldt h2{color:#fff;font-size:clamp(36px,4.2vw,56px)}
.boldt .tx>p{color:#DCE6EA;font-size:19px;margin:20px 0 0}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin:34px 0}
.stats div{border-top:4px solid var(--y);padding-top:12px}
.stats b{display:block;font-size:44px;font-weight:800;font-stretch:72%;line-height:1}
.stats span{display:block;font-size:14px;color:#C9D6DC;margin-top:6px;line-height:1.3}
.ways{margin:0;padding:0;list-style:none;display:grid;gap:16px}
.ways li{font-size:17px;color:#DCE6EA;padding-left:20px;border-left:3px solid var(--y)}
.ways b{color:#fff}
.boldt .ph{background-size:cover;background-position:center;min-height:100%}
.boldt .tx>p.fine2{font-size:13px;color:#9FB3BD;margin-top:20px}
/* cta */
.cta{background:var(--y);padding:64px 0}
.cta .wrap{display:flex;gap:40px;align-items:center;justify-content:space-between;flex-wrap:wrap}
.cta h2{font-size:clamp(36px,4.4vw,58px);color:var(--deep)}
.cta p{margin:10px 0 0;font-size:19px;color:var(--deep);max-width:680px}
.cta .btns{display:flex;gap:12px;flex-wrap:wrap}
.cta .btn{background:var(--deep)}
/* sources */
.srcs{font-size:14.5px;color:#33454D;columns:2;column-gap:44px;padding-left:20px;margin:0}
.srcs li{break-inside:avoid;margin-bottom:10px}
.method{font-size:14.5px;color:var(--gray);max-width:900px;margin:0 0 22px}
footer{background:var(--deep);color:#A9BCC5;font-size:14px;padding:34px 0}
footer .wrap{display:flex;justify-content:space-between;align-items:center;gap:20px;flex-wrap:wrap}
footer img{height:24px}footer a{color:#fff}
@media (max-width:980px){.hero .wrap,.sh,.two,.boldt .wrap{grid-template-columns:1fr}.opts{grid-template-columns:1fr}.pri{grid-template-columns:1fr}.pr:nth-child(odd){border-right:0}.pr:nth-child(even){padding-left:0}
 .boldt .tx{padding:56px 32px}.boldt .ph{min-height:320px}.srcs{columns:1}.stats{grid-template-columns:repeat(2,1fr)}}
@media (max-width:620px){.wrap{padding:0 20px}.hero .wrap{padding-top:48px;padding-bottom:48px;gap:36px}.hero .facts{grid-template-columns:1fr 1fr}.row2{grid-template-columns:1fr}
 table.t thead{display:none}table.t tr{display:block;border-bottom:1px solid var(--lg);padding:12px 0}table.t td{display:block;border:0;padding:4px 0;width:auto!important}
 .gr,.hr{grid-template-columns:1fr}.ht{margin-right:118px}.gt{margin-right:40px}.zero{display:none}.vchart{gap:12px}.vl{font-size:12.5px}.vv{font-size:13px}figure.fig{padding:24px 20px}.formcard{padding:24px 20px}}
"""

JS = r"""
(function(){
 /* keep the last two words of each text block together, so no line ends with a single word */
 var SEL='h1,h2,h3,p,li,td,dd,figcaption,.vl,.gl,.hl,.stats span,.facts span';
 function bind(){document.querySelectorAll(SEL).forEach(function(el){
   if(el.dataset.nb)return; var w=el.lastChild; while(w&&w.nodeType!==3)w=w.lastChild||w.previousSibling;
   if(!w)return; var t=w.nodeValue, i=t.replace(/\s+$/,'').lastIndexOf(' '); if(i<1)return;
   var before=t; w.nodeValue=t.slice(0,i)+' '+t.slice(i+1);
   if(el.scrollWidth>el.clientWidth+1){w.nodeValue=before;} el.dataset.nb=1;});}
 bind();
 /* demo form: replace with the HubSpot form embed */
 var f=document.querySelector('form.lead'); if(!f)return;
 f.addEventListener('submit',function(e){e.preventDefault();var ok=true;
  f.querySelectorAll('[required]').forEach(function(i){var bad=!i.value.trim()||(i.type==='email'&&!/^\S+@\S+\.\S+$/.test(i.value));i.setAttribute('aria-invalid',bad);if(bad&&ok){i.focus();ok=false;}});
  if(!ok)return; f.querySelectorAll('label,button,.fine').forEach(function(x){x.hidden=true;}); f.querySelector('.ok').hidden=false;});
 var q=new URLSearchParams(location.search);['utm_source','utm_medium','utm_campaign','utm_content'].forEach(function(k){var i=f.querySelector('[name='+k+']');if(i&&q.get(k))i.value=q.get(k);});
})();
"""


def page():
    glance = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>" for a, b, c in GLANCE)
    opts = "".join(f'<div class="opt"><h3>{E(t)}</h3><dl><dt>Works best when</dt><dd>{E(w)}</dd><dt>Watch for</dt><dd>{E(x)}</dd></dl></div>' for t, w, x in OPTIONS)
    pri = "".join(f'<div class="pr"><h3>{E(t)}</h3><p>{E(q)}</p><div class="who"><b>At the table:</b> {E(w)}</div></div>' for t, q, w in PRIORITIES)
    srcs = "".join(f'<li><a href="{E(u)}" target="_blank" rel="noopener">{E(t)}</a></li>' for t, u in SOURCES)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>2027 Healthcare Real Estate Outlook | Boldt Real Estate</title>
<meta name="description" content="Outpatient demand, MOB vacancy and supply, capital, bid prices and Medicare's 2027 rule, with four priorities for health systems planning projects in 2027.">
<style>{CSS.replace('%FONT%', FONT)}</style></head><body>
<!-- 2027 Healthcare Real Estate Outlook landing page. Proposed URL: /lp-2027-healthcare-real-estate-outlook/ -->
<header class="top"><div class="wrap"><img src="{LOGO_B}" alt="Boldt Real Estate"><a class="btn" href="#download">Download the outlook</a></div></header>
<section class="hero" id="download"><div class="wrap">
 <div><h1>2027 Healthcare Real Estate Outlook</h1>
  <p class="lead">Outpatient demand is strong and medical space is tight. The projects that open in 2027 will be the ones planned around service-line economics, capital and delivery from the start.</p>
  <div class="facts"><div><b>+20%</b><span>Forecast outpatient volume growth, 2026 to 2036</span></div><div><b>9.7%</b><span>MOB vacancy, Q3 2026</span></div><div><b>637</b><span>Services leaving Medicare's inpatient-only list in 2027</span></div></div>
  <p class="meta">Market data through Q3 2026. Policy developments through November 16, 2026. Forecasts are labeled as forecasts.</p></div>
 <div class="formcard"><h2>Download the full outlook</h2><p>The PDF covers demand, space, capital, delivery and Medicare policy, with four priorities for 2027.</p>
 <!-- FORM: replace this <form> with the HubSpot form embed for "2027 Healthcare Real Estate Outlook Download". Keep the field names (firstname, lastname, email, company, jobtitle, outpatient_project_24_months) and send the PDF link in the follow-up email and thank-you message. -->
 <form class="lead" novalidate>
  <div class="row2"><label><span>First name</span><input name="firstname" autocomplete="given-name" required></label>
   <label><span>Last name</span><input name="lastname" autocomplete="family-name" required></label></div>
  <label><span>Work email</span><input name="email" type="email" autocomplete="email" required></label>
  <div class="row2"><label><span>Organization</span><input name="company" autocomplete="organization" required></label>
   <label><span>Job title</span><input name="jobtitle" autocomplete="organization-title" required></label></div>
  <label><span>Planning an outpatient project in the next 24 months?</span><select name="outpatient_project_24_months"><option value="">Select (optional)</option><option>Yes</option><option>No</option><option>Not sure</option></select></label>
  <input type="hidden" name="utm_source"><input type="hidden" name="utm_medium"><input type="hidden" name="utm_campaign"><input type="hidden" name="utm_content">
  <button class="btn" type="submit">Download the PDF <span aria-hidden="true">&rarr;</span></button>
  <p class="fine">We'll also email you the link. We never share your information.</p>
  <div class="ok" hidden><strong>Thank you.</strong> Your copy of the 2027 outlook is on its way to your inbox. <a href="#">Download the PDF now</a>.</div>
 </form></div></div></section>
<figure class="band" style="background-image:url({IMG('baptist_mob.jpg', 2000)});margin:0"><figcaption><div class="wrap">Baptist Memorial Health Care: two on-campus medical office buildings developed by Boldt Real Estate, delivered on time and on budget.</div></figcaption></figure>
<section class="s"><div class="wrap"><div class="sh"><h2>2027 at a glance</h2><p>Healthcare real estate enters 2027 with strong long-term demand and a harder set of investment decisions. Seven readings set the context.</p></div>
 <table class="t"><thead><tr><th>Indicator</th><th>Latest reading</th><th>What it means for planning</th></tr></thead><tbody>{glance}</tbody></table></div></section>
<section class="s alt"><div class="wrap"><div class="sh"><h2>Three charts from the outlook</h2><p>The full PDF follows each of these through to what it means for a health system's building program and capital plan.</p></div>
 <div class="figs">
 <figure class="fig"><h3>Outpatient growth leads inpatient growth in every major service line.</h3><p class="sub">Projected change in volume, 2026 to 2036</p>{fig1()}<p class="src">Source: 2026 national forecast of healthcare demand (Vizient), with service-line detail from published coverage of the forecast (Becker's Hospital Review, AHA).</p></figure>
 <figure class="fig"><h3>New medical outpatient space is arriving well below the usual pace.</h3><p class="sub">U.S. medical outpatient buildings, square feet per quarter</p>{fig2()}<p class="src">Source: CBRE, Q3 2026 U.S. Medical Outpatient Buildings Market Report.</p></figure>
 <figure class="fig"><h3>Bids are rising faster than before 2020 and faster than Medicare outpatient payment.</h3><p class="sub">Annual change, percent</p>{fig3()}<p class="src">Sources: JLL, 2027 U.S. Construction Perspective (Nov. 2026), and CMS, CY 2027 OPPS/ASC final rule.</p></figure>
 </div></div></section>
<section class="s"><div class="wrap"><div class="sh"><h2>With little new space arriving, there are three options</h2><p>The best option depends on clinical requirements, patient access, speed to occupancy, long-term operating cost and the value of controlling the site.</p></div>
 <div class="opts">{opts}</div></div></section>
<section class="s alt"><div class="wrap"><div class="sh"><h2>Four priorities for 2027</h2><p>Each works best when clinical leadership, finance, strategy, facilities and operations agree on what success looks like before development begins.</p></div>
 <div class="pri">{pri}</div></div></section>
<section class="boldt"><div class="wrap"><div class="tx"><h2>How Boldt Real Estate works with health systems</h2>
 <p>Boldt Real Estate develops, finances and owns healthcare facilities with health system partners. It is part of The Boldt Group, a 100% employee-owned construction and real estate organization founded in 1889.</p>
 <div class="stats"><div><b>$2.5B+</b><span>Healthcare real estate developed</span></div><div><b>$6.5B+</b><span>Healthcare construction completed</span></div><div><b>135+</b><span>Years in business</span></div><div><b>100%</b><span>Employee-owned</span></div></div>
 <ul class="ways"><li><b>Planning before commitment.</b> Market research, site selection and entitlement work start from the health system's service-line goals.</li>
 <li><b>Capital on the health system's terms.</b> Boldt provides the capital for development and construction and holds its buildings for the long term. The health system chooses a financial option based on whether and when it wants to own the facility.</li>
 <li><b>Open-book delivery.</b> Design, construction and procurement teams join planning early, and costs and contingency are shared openly with the health system.</li></ul>
 <p class="fine2">Company-reported figures.</p></div>
 <div class="ph" style="background-image:url({IMG('bamc_atrium.jpg', 1400)})" role="img" aria-label="Atrium of a Boldt-built hospital"></div></div></section>
<section class="cta"><div class="wrap"><div><h2>Plan your 2027 projects.</h2><p>To discuss an outpatient development or capital strategy, contact Chris White, Business Development Manager, at <a href="mailto:chris.white@boldt.com">chris.white@boldt.com</a>.</p></div>
 <div class="btns"><a class="btn" href="mailto:chris.white@boldt.com?subject=2027%20projects">Email Chris White</a><a class="btn" href="#download">Download the outlook</a></div></div></section>
<section class="s"><div class="wrap"><h2 style="font-size:36px;margin-bottom:16px">Sources and methodology</h2>
 <p class="method">Market figures are reported as of the period stated. Research providers use different coverage universes and definitions, so figures from different studies are not directly interchangeable. Outlook statements are forward-looking judgments, and actual results may differ. Boldt figures are company-reported.</p>
 <ol class="srcs">{srcs}</ol></div></section>
<footer><div class="wrap"><img src="{LOGO_W}" alt="Boldt Real Estate"><span><a href="https://www.boldthealthcarerealestate.com">boldthealthcarerealestate.com</a></span></div></footer>
<script>{JS}</script></body></html>"""


if __name__ == "__main__":
    p = page(); open(os.path.join(SITE, "landing-page.html"), "w").write(p); print("lp", len(p) // 1024, "KB")
