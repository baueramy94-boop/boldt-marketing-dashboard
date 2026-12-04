"""Animated graphics for the leadership email digest (Dec 4, 2026).

python3 scripts/build_digest_gifs.py 2026-11 [mql=29 engaged=143 ytd=289]

Reads public/data/<ym>.json and writes public/email/<ym>/numbers.gif, goals.gif and sessions.gif (public: the password gate
lets /email/ through so email apps can load them). Each GIF plays once and stops on the final numbers; its first frame is the
final picture too, so Outlook versions that show only the first frame still show the right numbers. Numbers are worked out the
same way as the digest tiles on the dashboard (index.html, digestData).
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = lambda w, s: ImageFont.truetype(os.path.join(ROOT, "scripts", "fonts", f"Archivo-{w}.ttf"), s)
NAVY, YEL, SLATE, LIGHT, INK, GRAY, WHITE = (3, 61, 81), (235, 188, 78), (169, 190, 201), (227, 230, 233), (31, 35, 40), (95, 99, 104), (255, 255, 255)
W = 1072            # 2x of the 536px it shows at in the email
SS = 2              # drawn at twice that, then scaled down for smooth edges
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

def ease(t): return 1 - (1 - t) ** 3
def fmt(n): return f"{int(round(n)):,}"
def money_k(n): return f"${n/1000:.0f}K" if n >= 100000 else f"${n/1000:.1f}K" if n >= 10000 else f"${n:,.0f}"

def save(frames, durations, path):
    """Shared palette from the final frame so colors don't flicker; plays once (no loop block)."""
    final = frames[-1].convert("RGB").quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = final.getpalette()[:64 * 3]      # snap near-brand colors to the exact brand colors (white must match the email)
    for i in range(0, len(pal), 3):
        for c in (WHITE, NAVY, YEL, SLATE, LIGHT, INK, GRAY):
            if sum(abs(pal[i + j] - c[j]) for j in range(3)) <= 24: pal[i:i + 3] = list(c)
    final.putpalette(pal)
    pal = [f.convert("RGB").quantize(palette=final, dither=Image.Dither.NONE) for f in frames]
    # first frame = the final picture, shown for an instant, for email apps that only show frame one
    seq = [pal[-1]] + pal
    dur = [20] + durations
    seq[0].save(path, save_all=True, append_images=seq[1:], duration=dur, optimize=True, disposal=1)
    return os.path.getsize(path)

def canvas(h, bg):
    return Image.new("RGB", (W * SS, h * SS), bg)

def down(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)

def ctext(d, x, y, s, font, fill, anchor="ms"):
    d.text((x * SS, y * SS), s, font=font, fill=fill, anchor=anchor)

def numbers_gif(items, path, steps=26):
    H = 250
    big, lab = FONT(900, 92 * SS), FONT(600, 24 * SS)
    frames, durs = [], []
    for k in range(steps + 1):
        t = ease(k / steps)
        im = canvas(H, NAVY); d = ImageDraw.Draw(im)
        col = W / len(items)
        for i, (v, label, txt) in enumerate(items):
            cx = col * i + col / 2
            shown = txt(v * t) if k < steps else txt(v)
            ctext(d, cx, 122, shown, big, WHITE)
            bw = 120 * t
            d.rectangle(((cx - 60) * SS, 146 * SS, (cx - 60 + bw) * SS, 154 * SS), fill=YEL)
            for j, line in enumerate(label.split("\n")):
                ctext(d, cx, 196 + j * 30, line, lab, (201, 214, 221))
            if i:
                d.line((col * i * SS, 50 * SS, col * i * SS, 210 * SS), fill=(40, 90, 108), width=2 * SS)
        frames.append(down(im)); durs.append(45)
    durs[-1] = 60000
    return save(frames, durs, path)

def goals_gif(items, path, steps=30):
    H = 400
    pctf, lab, sub = FONT(900, 60 * SS), FONT(700, 25 * SS), FONT(500, 22 * SS)
    frames, durs = [], []
    R, TH = 112, 26
    for k in range(steps + 1):
        t = ease(k / steps)
        im = canvas(H, WHITE); d = ImageDraw.Draw(im)
        col = W / len(items)
        for i, (p, label, detail) in enumerate(items):
            cx, cy = col * i + col / 2, 150
            box = ((cx - R) * SS, (cy - R) * SS, (cx + R) * SS, (cy + R) * SS)
            d.ellipse(box, outline=LIGHT, width=TH * SS)
            sweep = 360 * min(p, 1) * t
            if sweep > 0.5:
                d.arc(box, start=-90, end=-90 + sweep, fill=NAVY, width=TH * SS)
                a = math.radians(-90 + sweep)    # yellow cap at the end of the arc
                ex, ey = cx + (R - TH / 2) * math.cos(a), cy + (R - TH / 2) * math.sin(a)
                d.ellipse(((ex - TH / 2) * SS, (ey - TH / 2) * SS, (ex + TH / 2) * SS, (ey + TH / 2) * SS), fill=YEL)
            ctext(d, cx, cy + 20, f"{round(p * 100 * t)}%", pctf, NAVY)
            ctext(d, cx, 318, label, lab, INK)
            ctext(d, cx, 352, detail, sub, GRAY)
        frames.append(down(im)); durs.append(40)
    durs[-1] = 60000
    return save(frames, durs, path)

def sessions_gif(series, path, steps=34):
    H = 360
    val, lab = FONT(700, 22 * SS), FONT(600, 22 * SS)
    n, mx = len(series), max(v for _, v in series) or 1
    left, right, top, base = 24, 24, 50, 300
    slot = (W - left - right) / n
    frames, durs = [], []
    for k in range(steps + 1):
        im = canvas(H, WHITE); d = ImageDraw.Draw(im)
        for g in range(1, 4):                       # light gridlines
            y = base - (base - top) * g / 4
            d.line((left * SS, y * SS, (W - right) * SS, y * SS), fill=(238, 240, 242), width=2 * SS)
        for i, (m, v) in enumerate(series):
            last = i == n - 1
            delay = i * 0.06                        # bars rise one after another
            t = ease(max(0, min(1, (k / steps - delay) / (1 - 0.06 * (n - 1))))) if k < steps else 1
            h = (base - top) * v / mx * t
            x0, x1 = left + slot * i + slot * 0.16, left + slot * (i + 1) - slot * 0.16
            if h > 0:
                d.rectangle((x0 * SS, (base - h) * SS, x1 * SS, base * SS), fill=NAVY if last else SLATE)
            if t >= 0.999:
                ctext(d, (x0 + x1) / 2, base - h - 10, fmt(v), val, NAVY if last else GRAY)
            ctext(d, (x0 + x1) / 2, base + 36, m, lab, NAVY if last else GRAY)
        d.line((left * SS, base * SS, (W - right) * SS, base * SS), fill=(201, 205, 210), width=2 * SS)
        frames.append(down(im)); durs.append(40)
    durs[-1] = 60000
    return save(frames, durs, path)

def main(ym, over):
    """over: numbers as the live dashboard shows them after companies are removed from the New MQL list,
    e.g. mql=29 engaged=143 ytd=289 (the data file doesn't know about removals)."""
    D = json.load(open(os.path.join(ROOT, "public", "data", f"{ym}.json")))
    cm = D["currentMonth"]; L = D["leads"]
    mql = L["mql"][:cm]
    if "mql" in over: mql[-1] = over["mql"]
    ytd = over.get("ytd", sum(x or 0 for x in mql)); goal = L["goals"]["conservative"] * cm
    sql = sum(x for x in L["sql"] if x is not None); sqlGoal = L["sqlGoal"]
    lines = [l for l in D["budget"]["lines"] if l.get("hcTab")]
    spent = sum(sum(l["actual"][:cm]) for l in lines); budget = sum(sum(l["budget"][:cm]) for l in lines)
    fw = D.get("factorsWeb") or {"months": [], "sources": {}}
    sess = [(m, sum(a[i] or 0 for a in fw["sources"].values())) for i, m in enumerate(fw["months"])][-9:]
    month = MONTHS[cm - 1]
    out = os.path.join(ROOT, "public", "email", ym); os.makedirs(out, exist_ok=True)
    engaged = over.get("engaged", (D.get("defMql") or {}).get("activeOct"))
    cur = dict(sess).get(D["months"][cm - 1])
    nums = [(mql[-1], f"New MQLs\nin {month}", fmt)]
    if engaged is not None: nums.append((engaged, f"Healthcare companies\nengaged", fmt))
    if cur is not None: nums.append((cur, f"Website sessions\nin {month}", fmt))
    sizes = {
        "numbers.gif": numbers_gif(nums, os.path.join(out, "numbers.gif")),
        "goals.gif": goals_gif([
            (ytd / goal, "MQLs year to date", f"{fmt(ytd)} of the {fmt(goal)} goal"),
            (sql / sqlGoal, "SQLs year to date", f"{fmt(sql)} of the {fmt(sqlGoal)} goal"),
            (spent / budget, "Budget used", f"{money_k(spent)} of {money_k(budget)} to date")], os.path.join(out, "goals.gif")),
    }
    if sess: sizes["sessions.gif"] = sessions_gif(sess, os.path.join(out, "sessions.gif"))
    # the numbers each GIF shows: the digest uses a GIF only while these still match the dashboard
    shown = {"numbers.gif": {"mql": mql[-1], "engaged": engaged, "sessions": cur}, "goals.gif": {"ytd": ytd, "sql": sql, "spent": round(spent)}, "sessions.gif": {"last": cur}}
    json.dump({"month": ym, "files": sorted(sizes), "shown": {k: v for k, v in shown.items() if k in sizes}}, open(os.path.join(out, "index.json"), "w"))
    for k, v in sizes.items(): print(f"{ym}/{k}: {v/1024:.0f} KB")

if __name__ == "__main__":
    main(sys.argv[1], {k: int(v) for k, v in (a.split("=") for a in sys.argv[2:])})
