"""
kite_100k_clean.xlsx  —  3-sheet minimalist model
Palette: white / #F7F7F7 / #1A1A2E text. Zero bright fills.
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

# ── palette ──────────────────────────────────────────────────────────────────
INK   = "1A1A2E"
GRAY  = "F7F7F7"   # alternate row
MID   = "9CA3AF"   # subdued label text
WHITE = "FFFFFF"
RULE  = "D1D5DB"   # thin divider colour

# ── model constants ──────────────────────────────────────────────────────────
BLENDED_CHURN = 0.046
AVG_LOAD, TOPUP_FEE   = 400,  0.005
AVG_SPEND, INTERCHANGE = 180, 0.004
ICP1, ICP2            = 0.60, 0.40

SCENARIOS = {
    "Conservative": dict(vn=800,  vn_r=1.15, my=500,  my_r=1.10,
                         sg=400,  sg_r=1.10, ph=600,  ph_r=1.10,
                         act=0.35, ref=0.05),
    "Base":         dict(vn=1500, vn_r=1.25, my=900,  my_r=1.20,
                         sg=600,  sg_r=1.20, ph=900,  ph_r=1.20,
                         act=0.45, ref=0.10),
    "Optimistic":   dict(vn=3000, vn_r=1.40, my=1800, my_r=1.35,
                         sg=1200, sg_r=1.35, ph=1800, ph_r=1.35,
                         act=0.60, ref=0.20),
}

def compute(sc, sg=False, ph=False):
    p   = SCENARIOS[sc]
    cum = {"vn":0,"my":0,"sg":0,"ph":0}
    ql  = {"vn":0,"my":0,"sg":0,"ph":0}
    out = []
    mkeys = [("vn","vn_r"), ("my","my_r"),
             ("sg","sg_r"), ("ph","ph_r")]
    active_flags = {"vn":True,"my":True,"sg":sg,"ph":ph}
    for mo in range(1,7):
        row = {"mo": mo}
        for mk, rk in mkeys:
            if not active_flags[mk]:
                row[mk] = 0; continue
            new   = round(p[mk] * (p[rk]**(mo-1)))
            churn = round(cum[mk]*BLENDED_CHURN) if mo>1 else 0
            ref   = round(ql[mk]*p["ref"])        if mo>1 else 0
            c     = cum[mk] + new + ref - churn   if mo>1 else new
            cum[mk]=c; ql[mk]=round(c*p["act"])
            row[mk]=c
        tot           = sum(row[m] for m in ("vn","my","sg","ph"))
        row["total"]  = tot
        row["revenue"]= round(tot*(AVG_LOAD*TOPUP_FEE + AVG_SPEND*INTERCHANGE), 0)
        out.append(row)
    return out

# ── style helpers ─────────────────────────────────────────────────────────────
def fl(h):  return PatternFill("solid", fgColor=h)
def bot(thick=False):
    w = "medium" if thick else "thin"
    return Border(bottom=Side(style=w, color=INK if thick else RULE))
def fn(size=11, bold=False, color=INK, italic=False):
    return Font(name="Calibri", size=size, bold=bold,
                color="FF"+color, italic=italic)
def ct(): return Alignment(horizontal="center", vertical="center")
def lt(): return Alignment(horizontal="left",   vertical="center")
def rt(): return Alignment(horizontal="right",  vertical="center")

def cell(ws, r, c, v=None, size=11, bold=False, fc=INK, bg=WHITE,
         align="L", italic=False, fmt=None, border=None):
    cl = ws.cell(r, c)
    if v is not None: cl.value = v
    cl.font      = fn(size, bold, fc, italic)
    cl.fill      = fl(bg)
    cl.alignment = ct() if align=="C" else (rt() if align=="R" else lt())
    if border: cl.border = border
    if fmt:    cl.number_format = fmt
    return cl

def setup(ws, col_widths, freeze=(3,1)):
    for i, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = ws.cell(*freeze)
    ws.sheet_view.showGridLines = False   # no gridlines → cleaner

def section_gap(ws, r, ncols):
    """Empty row used as visual breathing space."""
    for c in range(1, ncols+1):
        ws.cell(r, c).fill = fl(WHITE)
    ws.row_dimensions[r].height = 6

def sheet_title(ws, r, label, ncols):
    ws.row_dimensions[r].height = 32
    cell(ws, r, 1, label, size=14, bold=True, fc=INK, bg=WHITE, align="L")
    for c in range(2, ncols+1):
        ws.cell(r, c).fill = fl(WHITE)

def col_headers(ws, r, labels, ncols=None):
    ws.row_dimensions[r].height = 22
    for i, lbl in enumerate(labels, 1):
        cell(ws, r, i, lbl, size=10, bold=True, fc=INK, bg=WHITE,
             align="C", border=bot(thick=True))
    if ncols:
        for i in range(len(labels)+1, ncols+1):
            ws.cell(r,i).border = bot(thick=True)
            ws.cell(r,i).fill   = fl(WHITE)

def sub_label(ws, r, label, ncols):
    ws.row_dimensions[r].height = 20
    cell(ws, r, 1, label, size=10, bold=True, fc=MID, bg=WHITE,
         align="L", border=bot(thick=False))
    for c in range(2, ncols+1):
        ws.cell(r,c).fill = fl(WHITE)
        ws.cell(r,c).border = bot(thick=False)

def data_row(ws, r, values, alt=False, fmts=None, aligns=None, bold=False):
    ws.row_dimensions[r].height = 18
    bg = GRAY if alt else WHITE
    for i, v in enumerate(values, 1):
        fmt   = fmts[i-1]   if fmts   else None
        align = aligns[i-1] if aligns else "L"
        cell(ws, r, i, v, bg=bg, fmt=fmt, align=align, bold=bold,
             border=bot(thick=False))

def total_row(ws, r, values, fmts=None, aligns=None):
    ws.row_dimensions[r].height = 20
    for i, v in enumerate(values, 1):
        fmt   = fmts[i-1]   if fmts   else None
        align = aligns[i-1] if aligns else "L"
        cell(ws, r, i, v, bold=True, fc=INK, bg=WHITE,
             fmt=fmt, align=align,
             border=Border(top=Side(style="thin", color=RULE),
                           bottom=Side(style="medium", color=INK)))


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 1 — ASSUMPTIONS
# ═════════════════════════════════════════════════════════════════════════════
wb = openpyxl.Workbook()
ws1 = wb.active
ws1.title = "Assumptions"
# cols: label(24) | cons(14) | base(14) | opt(14) | note(34)
setup(ws1, [26, 14, 14, 14, 36], freeze=(3,1))
NC = 5

sheet_title(ws1, 1, "Assumptions", NC)
section_gap(ws1, 2, NC)

r = 3
# top-level column headers
col_headers(ws1, r, ["Parameter", "Conservative", "Base", "Optimistic", "Note"])
r += 1

# ── Growth Drivers ────────────────────────────────────────────────────────────
sub_label(ws1, r, "Growth Drivers", NC); r += 1

growth_rows = [
    ("Activation rate (first card txn ≤14d)", "35%","45%","60%",  "Editable"),
    ("Monthly churn — activated users",        "10%", "8%", "5%",  "Editable"),
    ("Monthly churn — non-activated users",    "60%","50%","40%",  "Editable"),
    ("Referral rate (new activated / active / mo)", "0.05","0.10","0.20","Editable"),
    ("Blended churn (60% ICP1 × 3% + 40% ICP2 × 7%)", "4.6%","4.6%","4.6%",
     "Fixed — changes only if ICP mix changes"),
]
fmts_gr = [None, None, None, None, None]
alns_gr = ["L","C","C","C","L"]
for i, row in enumerate(growth_rows):
    data_row(ws1, r, row, alt=(i%2==0), aligns=alns_gr); r += 1

section_gap(ws1, r, NC); r += 1

# ── Markets ───────────────────────────────────────────────────────────────────
sub_label(ws1, r, "Markets", NC); r += 1
col_headers(ws1, r, ["Market", "Status", "Activated", "User Target", "Condition"])
r += 1

markets = [
    ("Vietnam",       "Live",        "Month 1", "25,000", "—"),
    ("Malaysia",      "Live",        "Month 1", "15,000", "—"),
    ("Singapore",     "Conditional", "Month 3", "15,000", "MAS / DTSP regulatory clarity"),
    ("Philippines",   "Conditional", "Month 3", "25,000", "Coins.ph off-ramp signed"),
    ("Organic Referral", "Derived",  "—",       "20,000", "Requires referral rate ≥ 0.10"),
]
alns_mkt = ["L","C","C","C","L"]
for i, row in enumerate(markets):
    data_row(ws1, r, row, alt=(i%2==0), aligns=alns_mkt); r += 1

section_gap(ws1, r, NC); r += 1

# ── Revenue Inputs ────────────────────────────────────────────────────────────
sub_label(ws1, r, "Revenue Inputs", NC); r += 1
col_headers(ws1, r, ["Parameter", "Value", "", "", "Note"])
r += 1

rev_rows = [
    ("Avg monthly USDC loaded per active user", "$400", "","","Editable"),
    ("Top-up fee rate",  "0.50%","","","Confirmed"),
    ("Avg monthly card spend per active user",  "$180", "","","Editable"),
    ("Interchange to Kite (est.)",  "0.40%","","",
     "Gross Visa ~1.5%. Kite captures ~0.4% via Reap. Estimate only."),
    ("Cashback — Phase 2",  "0%","","","Deferred. Not in model."),
]
alns_rv = ["L","C","C","C","L"]
for i, row in enumerate(rev_rows):
    data_row(ws1, r, row, alt=(i%2==0), aligns=alns_rv); r += 1


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 2 — GROWTH MODEL
# ═════════════════════════════════════════════════════════════════════════════
ws2 = wb.create_sheet("Growth Model")
# cols: month(10) | vn(14) | my(14) | sg(14) | ph(14) | total(16) | rev(18) | vs100k(14)
setup(ws2, [10, 14, 14, 14, 14, 16, 18, 16], freeze=(4,1))
NC2 = 8

sheet_title(ws2, 1, "Growth Model — Path to 100K", NC2)
section_gap(ws2, 2, NC2)

r2 = 3
# ── Scenario hero ─────────────────────────────────────────────────────────────
sub_label(ws2, r2, "Month-6 Active Users by Scenario", NC2); r2 += 1
col_headers(ws2, r2,
    ["Scenario", "Month-6 Active", "% of 100K", "100K Met?",
     "Note", "", "", ""])
r2 += 1

hero_data = [
    # sc_name, sg_active, ph_active
    ("Conservative", False, False),
    ("Base",         False, False),
    ("Optimistic",   True,  True),
]
alns_hero = ["L","C","C","C","L","L","L","L"]
for i, (sc, sg_on, ph_on) in enumerate(hero_data):
    rows = compute(sc, sg_on, ph_on)
    m6   = rows[-1]["total"]
    pct  = f"{m6/1000:.1f}K  ({m6/100000*100:.0f}%)"
    met  = "Yes" if m6 >= 100000 else "No"
    note = ("VN + MY + SG + PH" if sg_on and ph_on
            else "VN + MY only — activate SG/PH to close gap")
    data_row(ws2, r2, [sc, f"{m6:,}", pct, met, note, "","",""],
             alt=(i%2==0), aligns=alns_hero,
             bold=(sc=="Base"))
    r2 += 1

section_gap(ws2, r2, NC2); r2 += 1

# ── Monthly table (Base, VN+MY) ───────────────────────────────────────────────
sub_label(ws2, r2, "Month-by-Month — Base Scenario (VN + MY active; SG / PH conditional)", NC2)
r2 += 1
col_headers(ws2, r2,
    ["Month", "Vietnam", "Malaysia", "Singapore", "Philippines",
     "Total Active", "Net Revenue", "vs 100K"])
r2 += 1

base_rows  = compute("Base",  sg=False, ph=False)
fmts_gm   = [None, "#,##0","#,##0","#,##0","#,##0","#,##0",'"$"#,##0',None]
alns_gm   = ["C","C","C","C","C","C","C","C"]

for i, row in enumerate(base_rows):
    mo   = row["mo"]
    tot  = row["total"]
    rev  = row["revenue"]
    pct  = f"{tot/100000*100:.1f}%"
    vals = [f"M{mo}", row["vn"], row["my"],
            "—", "—", tot, rev, pct]
    data_row(ws2, r2, vals, alt=(i%2==0), fmts=fmts_gm, aligns=alns_gm)
    r2 += 1

# totals row
m6_all = base_rows[-1]
total_row(ws2, r2,
    ["Month 6", m6_all["vn"], m6_all["my"], "—", "—",
     m6_all["total"], m6_all["revenue"],
     f"{m6_all['total']/100000*100:.1f}%"],
    fmts=fmts_gm, aligns=alns_gm)
r2 += 1

section_gap(ws2, r2, NC2); r2 += 1

# ── What closes the gap ───────────────────────────────────────────────────────
sub_label(ws2, r2, "How to Close the Gap to 100K", NC2); r2 += 1
col_headers(ws2, r2,
    ["Lever", "Additional M6 Users", "Condition", "", "", "", "", ""])
r2 += 1

levers = [
    ("Activate Philippines",  "~25,000", "Coins.ph off-ramp signed"),
    ("Activate Singapore",    "~15,000", "MAS / DTSP regulatory clarity"),
    ("Optimistic acquisition","~59,000", "Increase ramp factor to 1.40×"),
    ("Improve referral rate", "~8,000",  "Lift referral from 0.10 → 0.20"),
]
for i, (lever, uplift, cond) in enumerate(levers):
    data_row(ws2, r2,
             [lever, uplift, cond, "","","","",""],
             alt=(i%2==0),
             aligns=["L","C","L","L","L","L","L","L"])
    r2 += 1


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 3 — CHANNELS
# ═════════════════════════════════════════════════════════════════════════════
ws3 = wb.create_sheet("Channels")
# cols: channel(28) | icp(20) | signups(14) | act%(12) | cac(10) | quality(14) | ret30(12) | status(12)
setup(ws3, [28, 20, 14, 12, 10, 14, 12, 12], freeze=(4,1))
NC3 = 8

sheet_title(ws3, 1, "Channels", NC3)
section_gap(ws3, 2, NC3)

r3 = 3
sub_label(ws3, r3, "Channel Performance — replace sample data with actuals", NC3); r3 += 1
col_headers(ws3, r3,
    ["Channel", "ICP", "Monthly Signups", "Activation",
     "CAC", "Quality Users", "30-Day Retention", "Status"])
r3 += 1

channels = [
    ("Vietnamese Telegram Groups", "Freelancers",       340, 0.52,  9, 0.38),
    ("Filipino Facebook Groups",   "Freelancers",       280, 0.44, 11, 0.31),
    ("Request.finance / Bitwage",  "Freelancers Web3",  120, 0.71, 14, 0.55),
    ("SEA Telegram (SG + KL)",     "Crypto Natives",    150, 0.35, 18, 0.27),
    ("Twitter/X SEA",              "Crypto Natives",     95, 0.29, 22, 0.18),
    ("Search — non-custodial",     "Crypto Natives",     80, 0.25, 22, 0.20),
]
fmts_ch  = ["","","#,##0","0%",'"$"0',"#,##0","0%",""]
alns_ch  = ["L","L","C","C","C","C","C","C"]

for i, (ch, icp, sigs, act, cac, ret) in enumerate(channels):
    qual   = round(sigs * act)
    status = "Scale" if act > 0.40 else ("Monitor" if act >= 0.20 else "Pause")
    alt    = (i % 2 == 0)
    data_row(ws3, r3,
             [ch, icp, sigs, act, cac, qual, ret, status],
             alt=alt, fmts=fmts_ch, aligns=alns_ch)
    r3 += 1

section_gap(ws3, r3, NC3); r3 += 1

# ── Channel decision rules ────────────────────────────────────────────────────
sub_label(ws3, r3, "When to Scale / Monitor / Pause", NC3); r3 += 1
col_headers(ws3, r3, ["Status", "Rule", "Action", "","","","",""])
r3 += 1

rules = [
    ("Scale",   "Activation > 40%",             "Increase budget. Double signups target."),
    ("Monitor", "Activation 20–40%",             "Hold spend. Audit messaging and ICP fit."),
    ("Pause",   "Activation < 20% for 2 weeks",  "Stop spend. Diagnose before reallocating."),
]
for i, (status, rule, action) in enumerate(rules):
    data_row(ws3, r3, [status, rule, action, "","","","",""],
             alt=(i%2==0),
             aligns=["L","L","L","L","L","L","L","L"])
    r3 += 1


# ═════════════════════════════════════════════════════════════════════════════
# SAVE
# ═════════════════════════════════════════════════════════════════════════════
out = "/home/user/claude/kite_100k_clean.xlsx"
wb.save(out)
print(f"Saved: {out}")
