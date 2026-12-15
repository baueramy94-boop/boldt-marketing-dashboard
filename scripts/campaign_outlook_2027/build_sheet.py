"""Copy and launch sheet for the 2027 Outlook campaign (Excel)."""
import os, re, csv
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter
import content as C
from ad_copy import ADS, SRC
from doc_ad import DOC
from build_ads import fname

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "site", "Outlook-2027_Copy-and-Launch-Sheet.xlsx")
NAVY = "033D51"; Y = "EBBC4E"
F = lambda **k: Font(name="Arial", size=k.pop("size", 10), **k)
HFILL = PatternFill("solid", fgColor=NAVY); INPUT = PatternFill("solid", fgColor="FFF2CC")
thin = Side(style="thin", color="DCDDE0"); BOT = Border(bottom=thin)
strip = lambda h: re.sub(r"<[^>]+>", "", h.replace("</li>", "\n").replace("<li>", "• ")).strip()


def sheet(wb, title, headers, rows, widths, note=None):
    ws = wb.create_sheet(title); r0 = 1
    if note:
        ws.cell(1, 1, note).font = F(italic=True, color="616266"); r0 = 3
    for j, h in enumerate(headers, 1):
        c = ws.cell(r0, j, h); c.font = F(bold=True, color="FFFFFF"); c.fill = HFILL; c.alignment = Alignment(vertical="center", wrap_text=True)
    for i, row in enumerate(rows, r0 + 1):
        for j, v in enumerate(row, 1):
            c = ws.cell(i, j, v); c.font = F(); c.alignment = Alignment(vertical="top", wrap_text=True); c.border = BOT
    for j, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = ws.cell(r0 + 1, 1)
    return ws, r0


def utm(a, v):
    return f"{C.LP}?utm_source=linkedin&utm_medium=paid_social&utm_campaign=2027-hre-outlook&utm_content={a['id'].lower()}-{v}"


def main():
    wb = Workbook(); wb.remove(wb.active)
    # ---------- ads
    rows = []
    for a in ADS:
        img = a["h1"]
        dest = C.LP + ("#download" if a["id"] != "RT-2" else "")
        rows.append([a["id"], "Awareness" if a["kind"] == "awareness" else "Retargeting", a["angle"], fname(a) + ".png", img,
                     a["intro_a"], len(a["intro_a"]), a["intro_b"], len(a["intro_b"]), a["head_a"], len(a["head_a"]), a["head_b"], len(a["head_b"]),
                     "Download" if a["id"] != "RT-2" else "Learn more", utm(a, "a"), utm(a, "b"), SRC[a["src"]], a["why"]])
    ws, r0 = sheet(wb, "LinkedIn ads", ["Ad", "Kind", "Angle", "Image file", "On-image headline", "Intro text A", "Chars", "Intro text B", "Chars", "Headline A", "Chars", "Headline B", "Chars", "Button", "URL, campaign A", "URL, campaign B", "Source on image", "Why this ad"],
                   rows, [7, 11, 11, 34, 36, 48, 6, 48, 6, 34, 6, 34, 6, 10, 44, 44, 34, 40],
                   "Campaign A uses headline A on every ad; campaign B uses headline B. Same images, same budget. Intro text A and B are two ad variations inside each campaign. The image files are in the ads ZIP on the review page.")
    # ---------- document ad
    sheet(wb, "Document ad", ["Setting", "Value"], [[k, strip(v)] for k, v in DOC], [22, 110])
    # ---------- emails
    rows = [[e["n"], e["send"], e["to"], e["subj_a"], e["subj_b"], e["pre"], "\n".join(e["body"]), e["cta"],
             f"{C.LP}?utm_source=hubspot&utm_medium=email&utm_campaign=2027-hre-outlook&utm_content=e{i + 1}"] for i, e in enumerate(C.EMAILS)]
    sheet(wb, "Emails", ["Email", "Send", "List", "Subject A", "Subject B", "Preview text", "Body", "Button", "Button URL"], rows, [22, 22, 30, 34, 34, 40, 70, 24, 44])
    rows = [[e["n"], e["send"], e["to"], e["subj"], "\n".join(e["body"]), "Draft for Chris White to approve"] for e in C.SALES]
    sheet(wb, "Sales emails", ["Email", "Send", "To", "Subject", "Body", "Status"], rows, [18, 18, 36, 26, 70, 26])
    rows = [[f"Post {i + 1}", d, t, img, b, f"{C.LP}?utm_source=linkedin&utm_medium=social&utm_campaign=2027-hre-outlook&utm_content=post{i + 1}"] for i, (d, t, b, img) in enumerate(C.POSTS)]
    sheet(wb, "Organic posts", ["Post", "Date", "Topic", "Image (ad, button line removed)", "Text", "Link"], rows, [8, 9, 11, 16, 80, 44])
    # ---------- google
    G = C.GOOGLE; n = max(len(G["keywords"]), len(G["negatives"]), len(G["headlines"]), len(G["descriptions"]))
    gx = lambda L, i: L[i] if i < len(L) else None
    rows = [[gx(G["keywords"], i), gx(G["negatives"], i), gx(G["headlines"], i), len(G["headlines"][i]) if i < len(G["headlines"]) else None, gx(G["descriptions"], i), len(G["descriptions"][i]) if i < len(G["descriptions"]) else None] for i in range(n)]
    sheet(wb, "Google search", ["Keyword (phrase)", "Negative keyword", "Headline (30 max)", "Chars", "Description (90 max)", "Chars"], rows, [40, 20, 30, 7, 80, 7], G["where"])
    # ---------- budget with formulas
    ws = wb.create_sheet("Budget"); ws.cell(1, 1, "Proposed 2027 outlook budget ($). Yellow cells are inputs: change any month and the totals update. 2026 outlook spend was $24,891 (LinkedIn, Windsor.ai).").font = F(italic=True, color="616266")
    hdr = ["Line"] + C.MONTHS + ["Year"]
    for j, h in enumerate(hdr, 1):
        c = ws.cell(3, j, h); c.font = F(bold=True, color="FFFFFF"); c.fill = HFILL
    r = 4
    for k, v in C.BUDGET.items():
        ws.cell(r, 1, k).font = F()
        for j, x in enumerate(v, 2):
            c = ws.cell(r, j, x); c.font = F(color="0000FF"); c.fill = INPUT; c.number_format = '$#,##0'
        c = ws.cell(r, 14, f"=SUM(B{r}:M{r})"); c.font = F(bold=True); c.number_format = '$#,##0'; r += 1
    ws.cell(r, 1, "Total").font = F(bold=True)
    for j in range(2, 15):
        L = get_column_letter(j); c = ws.cell(r, j, f"=SUM({L}4:{L}{r - 1})"); c.font = F(bold=True); c.number_format = '$#,##0'; c.border = Border(top=Side(style="medium", color=NAVY))
    ws.cell(r + 2, 1, "2026 outlook spend").font = F(); c = ws.cell(r + 2, 14, 24891); c.font = F(color="0000FF"); c.number_format = '$#,##0'
    ws.cell(r + 3, 1, "Change from 2026").font = F(); c = ws.cell(r + 3, 14, f"=N{r}-N{r + 2}"); c.font = F(); c.number_format = '$#,##0;($#,##0);-'
    ws.column_dimensions["A"].width = 32
    for j in range(2, 15): ws.column_dimensions[get_column_letter(j)].width = 10
    # ---------- KPIs
    sheet(wb, "Targets", ["Measure", "2026 outlook", "2027 target", "2027 actual (fill in monthly)"], [list(k) + [None] for k in C.KPIS], [52, 18, 18, 26])
    # ---------- checklist
    tasks = [("Send the final designed outlook PDF", "Amy", "2026-12-30"), ("Upload the PDF to HubSpot File Manager", "Amy", "2027-01-05"),
             ("Build the landing page in HubSpot from landing-page.html and connect the download form", "Amy", "2027-01-06"),
             ("Create the HubSpot campaign and add the page, form, emails and social posts", "Amy", "2027-01-06"),
             ("Build LinkedIn campaign group, campaigns A and B, and upload the 11 awareness ads", "Amy", "2027-01-07"),
             ("Build the retargeting campaign group, document ad and lead form, and RT-1 and RT-2", "Amy", "2027-01-07"),
             ("Build matched audiences: site and landing page visitors, ad engagers, target accounts", "Amy", "2027-01-07"),
             ("Connect the LinkedIn lead form to HubSpot", "Amy", "2027-01-07"),
             ("Build and test emails 1 to 3 in HubSpot", "Amy", "2027-01-08"),
             ("Chris White approves sales follow-ups 1 and 2", "Chris White", "2027-01-08"),
             ("Add the Google ad group with keywords, negatives and the responsive search ad", "Amy", "2027-01-08"),
             ("Check every UTM link and the form thank-you page", "Amy", "2027-01-08"),
             ("Launch: campaigns A and B live, email 1, organic post 1", "Amy", "2027-01-12"),
             ("Check the Campaign Map tab files the new campaigns under Healthcare", "Amy", "2027-01-13"),
             ("Turn on retargeting once the warm audience passes 300", "Amy", "2027-01-26"),
             ("First headline A against B read", "Analytics", "2027-02-23")]
    ws, r0 = sheet(wb, "Launch checklist", ["Task", "Owner", "Due", "Status"], [[t, o, d, "Not started"] for t, o, d in tasks], [80, 14, 12, 14],
                   "Change the Status cells (yellow) as tasks finish.")
    dv = DataValidation(type="list", formula1='"Not started,In progress,Done,Blocked"', allow_blank=True); ws.add_data_validation(dv)
    for i in range(r0 + 1, r0 + 1 + len(tasks)):
        dv.add(ws.cell(i, 4)); ws.cell(i, 4).fill = INPUT
    # ---------- 2026 data
    rows = list(csv.reader(open(os.path.join(HERE, "../data/li_outlook_2026.csv"))))
    fmt = {"S1": "Image (static), Jan to Feb copy test", "S2": "Image (static), Feb to Jul", "S3": "Image (static), Apr to Dec", "DOC": "Document ad, lead gen (outlook)", "DOCB": "Document ad (Baptist case study)", "DOC0": "Document ad tests", "MSG": "Message ads"}
    body = [[fmt[g], c, f"2026-{m}", int(i), int(k), float(s), int(cv)] for g, c, m, i, k, s, cv in rows[1:]]
    ws, r0 = sheet(wb, "2026 data", ["Format", "Creative ID", "Month", "Impressions", "Clicks", "Spend", "Conversions"], body, [36, 14, 10, 12, 10, 12, 12], C.DATA_NOTE)
    for i in range(r0 + 1, r0 + 1 + len(body)): ws.cell(i, 6).number_format = '$#,##0.00'
    t = r0 + 1 + len(body)
    ws.cell(t, 1, "Total").font = F(bold=True)
    for j, L in [(4, "D"), (5, "E"), (6, "F"), (7, "G")]:
        c = ws.cell(t, j, f"=SUM({L}{r0 + 1}:{L}{t - 1})"); c.font = F(bold=True); c.number_format = '$#,##0' if L == "F" else '#,##0'
    wb.save(OUT); print("saved", OUT)


main()
