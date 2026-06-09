"""
Builds kite_100k_model.xlsx — 5-sheet Kite growth model.
"""
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.workbook.defined_name import DefinedName

# ─── PALETTE ──────────────────────────────────────────────────────────────────
NAVY   = "1A1A2E"
GREEN  = "00C07F"
LGRAY  = "F7F7F7"
WHITE  = "FFFFFF"
AMBER  = "FFF3CD"
AMBR_D = "92400E"   # dark amber text
YELLOW = "FFFF00"
BLACK  = "000000"
RED_BG = "FFCCCC"
GRN_BG = "CCFFCC"

COL_W  = 22
RH_D   = 18   # data row
RH_H   = 28   # header row
RH_S   = 22   # section row

# ─── MODEL CONSTANTS ──────────────────────────────────────────────────────────
BLENDED_CHURN = 0.046           # (60% × 3%) + (40% × 7%)
AVG_LOAD      = 400
TOPUP_FEE     = 0.005
AVG_SPEND     = 180
INTERCHANGE   = 0.004
ICP1_MIX      = 0.60
ICP2_MIX      = 0.40

SCENARIOS = {
    "Conservative": dict(vn_m1=800,  vn_r=1.15, my_m1=500,  my_r=1.10,
                         sg_m1=400,  sg_r=1.10, ph_m1=600,  ph_r=1.10,
                         act=0.35, ref=0.05),
    "Base":         dict(vn_m1=1500, vn_r=1.25, my_m1=900,  my_r=1.20,
                         sg_m1=600,  sg_r=1.20, ph_m1=900,  ph_r=1.20,
                         act=0.45, ref=0.10),
    "Optimistic":   dict(vn_m1=3000, vn_r=1.40, my_m1=1800, my_r=1.35,
                         sg_m1=1200, sg_r=1.35, ph_m1=1800, ph_r=1.35,
                         act=0.60, ref=0.20),
}
MKEY = {"Vietnam":("vn_m1","vn_r"), "Malaysia":("my_m1","my_r"),
        "Singapore":("sg_m1","sg_r"), "Philippines":("ph_m1","ph_r")}
MARKETS = ["Vietnam", "Malaysia", "Singapore", "Philippines"]


def compute(sc, sg_on=False, ph_on=False):
    p = SCENARIOS[sc]
    cum  = {m: 0 for m in MARKETS}
    qual = {m: 0 for m in MARKETS}
    rows = []
    for mo in range(1, 7):
        mrows = []
        for mkt in MARKETS:
            off = (mkt == "Singapore" and not sg_on) or \
                  (mkt == "Philippines" and not ph_on)
            if off:
                mrows.append((mkt, dict(new=0,ch=0,rf=0,net=0,cum=0,
                               qual=0,i1=0,i2=0,tp=0.0,ix=0.0,mg=0.0)))
                continue
            mk, rk = MKEY[mkt]
            new   = round(p[mk] * (p[rk] ** (mo - 1)))
            ch    = round(cum[mkt] * BLENDED_CHURN) if mo > 1 else 0
            rf    = round(qual[mkt] * p["ref"])      if mo > 1 else 0
            net   = new + rf - ch
            c     = cum[mkt] + net if mo > 1 else new
            q     = round(c * p["act"])
            tp    = round(c * AVG_LOAD  * TOPUP_FEE,   2)
            ix    = round(c * AVG_SPEND * INTERCHANGE,  2)
            cum[mkt]  = c
            qual[mkt] = q
            mrows.append((mkt, dict(new=new, ch=ch, rf=rf, net=net,
                          cum=c, qual=q, i1=round(c*ICP1_MIX),
                          i2=round(c*ICP2_MIX), tp=tp, ix=ix, mg=round(tp+ix,2))))
        rows.append((mo, mrows))
    return rows


# ─── STYLE HELPERS ────────────────────────────────────────────────────────────
def tb():
    s = Side(style="thin", color=BLACK)
    return Border(left=s, right=s, top=s, bottom=s)

def fl(h): return PatternFill("solid", fgColor=h)
def fn(bold=False, color=BLACK, size=11, italic=False):
    return Font(name="Calibri", bold=bold, color="FF"+color, size=size, italic=italic)
def ct(): return Alignment(horizontal="center", vertical="center")
def lt(): return Alignment(horizontal="left",   vertical="center")

def w(cell, v=None, bg=WHITE, bold=False, fc=BLACK,
      align="L", italic=False, fmt=None):
    if v is not None:
        cell.value = v
    cell.fill      = fl(bg)
    cell.font      = fn(bold=bold, color=fc, italic=italic)
    cell.alignment = ct() if align == "C" else lt()
    cell.border    = tb()
    if fmt:
        cell.number_format = fmt
    return cell

def H(ws, r, c, v):        # navy header
    return w(ws.cell(r,c), v, bg=NAVY,   bold=True,  fc=WHITE, align="C")
def G(ws, r, c, v=None):   # green cell
    return w(ws.cell(r,c), v, bg=GREEN,  bold=True,  fc=WHITE, align="C")
def S(ws, r, c, v):        # section label (green, left)
    cc = w(ws.cell(r,c), v, bg=GREEN, bold=True, fc=WHITE, align="L")
    ws.row_dimensions[r].height = RH_S
    return cc
def A(ws, r, c, v):        # amber label
    cc = w(ws.cell(r,c), v, bg=AMBER, bold=True, fc=AMBR_D, align="L")
    ws.row_dimensions[r].height = RH_S
    return cc
def Y(ws, r, c, v=None, italic=False, fmt=None):   # yellow input
    return w(ws.cell(r,c), v, bg=YELLOW, italic=italic, align="C", fmt=fmt)
def D(ws, r, c, v=None, alt=False, align="C", fmt=None, italic=False):  # data
    return w(ws.cell(r,c), v, bg=LGRAY if alt else WHITE,
             align=align, fmt=fmt, italic=italic)
def blank_row(ws, r, nc, alt=False):
    for c in range(1, nc+1):
        w(ws.cell(r,c), bg=LGRAY if alt else WHITE)
    ws.row_dimensions[r].height = RH_D

def setup(ws, nc, freeze=3, tab=None):
    for i in range(1, nc+1):
        ws.column_dimensions[get_column_letter(i)].width = COL_W
    ws.freeze_panes = ws.cell(row=freeze, column=1)
    if tab:
        ws.sheet_properties.tabColor = tab

def title_bar(ws, r, v, nc):
    ws.row_dimensions[r].height = RH_H
    for c in range(1, nc+1):
        H(ws, r, c, v if c == 1 else None)

def hdr_row(ws, r, labels, nc=None):
    ws.row_dimensions[r].height = RH_H
    for i, lbl in enumerate(labels, 1):
        H(ws, r, i, lbl)
    if nc:
        for i in range(len(labels)+1, nc+1):
            H(ws, r, i, None)

def green_total_row(ws, r, nc):
    ws.row_dimensions[r].height = RH_D
    for c in range(1, nc+1):
        G(ws, r, c)

def note_cell(ws, r, c, v):
    cc = w(ws.cell(r,c), v, italic=True, fc="6B7280", align="L")
    return cc


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 1: ASSUMPTIONS
# ═══════════════════════════════════════════════════════════════════════════════
ws1 = openpyxl.Workbook().active  # placeholder — real wb below
wb  = openpyxl.Workbook()
ws1 = wb.active
ws1.title = "ASSUMPTIONS"
setup(ws1, 5, freeze=3, tab="FFFFE0")
NC1 = 5

title_bar(ws1, 1, "KITE — INPUT ASSUMPTIONS", NC1)
S(ws1, 2, 1, "INPUT ASSUMPTIONS — yellow cells are editable inputs")
for c in range(2, NC1+1): w(ws1.cell(2,c), bg=GREEN, bold=True, fc=WHITE)

r = 3

# ── ICP PARAMETERS ────────────────────────────────────────────────────────────
S(ws1, r, 1, "ICP PARAMETERS"); [w(ws1.cell(r,c), bg=GREEN) for c in range(2,NC1+1)]; r+=1
hdr_row(ws1, r, ["ICP Name", "Churn Rate (monthly)", "Mix at Launch", "", "Notes"]); r+=1

for i, (name, churn, mix, note) in enumerate([
    ("ICP1 — Freelancers",    "3%",  "60%", "Primary ICP — lower churn"),
    ("ICP2 — Crypto Natives", "7%",  "40%", "Secondary ICP — higher churn"),
]):
    alt = (i % 2 == 0)
    D(ws1, r, 1, name, alt=alt, align="L")
    Y(ws1, r, 2, churn); Y(ws1, r, 3, mix)
    D(ws1, r, 4, None, alt=alt)
    D(ws1, r, 5, note, alt=alt, align="L")
    ws1.row_dimensions[r].height = RH_D; r+=1

note_cell(ws1, r, 1, "Blended churn = (0.60 × 3%) + (0.40 × 7%) = 4.6% monthly")
for c in range(2, NC1+1): w(ws1.cell(r,c), italic=True, fc="6B7280")
ws1.row_dimensions[r].height = RH_D; r+=1

# ── MARKET TARGETS ────────────────────────────────────────────────────────────
S(ws1, r, 1, "MARKET TARGETS"); [w(ws1.cell(r,c), bg=GREEN) for c in range(2,NC1+1)]; r+=1
hdr_row(ws1, r, ["Market", "Launch Status", "Month Activated", "User Target", "Conditional On"]); r+=1

markets_cfg = [
    ("Vietnam",       "Live",        "1",  "25,000", "—"),
    ("Malaysia",      "Live",        "1",  "15,000", "—"),
    ("Singapore",     "Conditional", "3",  "15,000", "MAS/DTSP regulatory clarity"),
    ("Philippines",   "Conditional", "3",  "25,000", "Coins.ph off-ramp agreement signed"),
    ("Organic Referral", "Derived",  "—",  "20,000", "Referral rate ≥ 0.10"),
]
for i, (mkt, status, mo, target, cond) in enumerate(markets_cfg):
    alt = (i % 2 == 0)
    D(ws1, r, 1, mkt,    alt=alt, align="L")
    D(ws1, r, 2, status, alt=alt, align="C")
    D(ws1, r, 3, mo,     alt=alt, align="C")
    Y(ws1, r, 4, target)
    D(ws1, r, 5, cond,   alt=alt, align="L")
    ws1.row_dimensions[r].height = RH_D; r+=1

# ── CONDITIONAL TOGGLES ───────────────────────────────────────────────────────
S(ws1, r, 1, "CONDITIONAL MARKET TOGGLES"); [w(ws1.cell(r,c), bg=GREEN) for c in range(2,NC1+1)]; r+=1

for label, val in [("Singapore Active (TRUE/FALSE):", False),
                   ("Philippines Active (TRUE/FALSE):", False)]:
    D(ws1, r, 1, label, align="L")
    Y(ws1, r, 2, val)
    D(ws1, r, 3, None); D(ws1, r, 4, None); D(ws1, r, 5, None)
    ws1.row_dimensions[r].height = RH_D; r+=1

note_cell(ws1, r, 1, "Set to TRUE only when partnership or regulatory condition is confirmed.")
for c in range(2, NC1+1): w(ws1.cell(r,c), italic=True, fc="6B7280")
ws1.row_dimensions[r].height = RH_D; r+=1

# ── ACQUISITION SCENARIOS ────────────────────────────────────────────────────
S(ws1, r, 1, "ACQUISITION SCENARIOS"); [w(ws1.cell(r,c), bg=GREEN) for c in range(2,NC1+1)]; r+=1
hdr_row(ws1, r, ["Parameter", "Conservative", "Base", "Optimistic", "Notes"]); r+=1

SCENARIO_ROW = r  # track for dropdown reference
acq_params = [
    ("Monthly new users — Vietnam (Month 1)",    800,   1500,  3000,  "Editable"),
    ("Vietnam ramp factor per month (×)",         1.15,  1.25,  1.40,  "Applied as M1 × ramp^(month-1)"),
    ("Monthly new users — Malaysia (Month 1)",    500,   900,   1800,  "Editable"),
    ("Malaysia ramp factor per month (×)",        1.10,  1.20,  1.35,  "Editable"),
    ("Activation rate (% → first card txn ≤14d)", "35%", "45%", "60%", "Editable"),
    ("Referral rate (new act. / quality user / mo)", 0.05, 0.10, 0.20, "Editable"),
]
for i, (param, cons, base, opt, note) in enumerate(acq_params):
    alt = (i % 2 == 0)
    D(ws1, r, 1, param, alt=alt, align="L")
    Y(ws1, r, 2, cons); Y(ws1, r, 3, base); Y(ws1, r, 4, opt)
    D(ws1, r, 5, note, alt=alt, align="L")
    ws1.row_dimensions[r].height = RH_D; r+=1

# Scenario selector
S(ws1, r, 1, "SCENARIO SELECTOR"); [w(ws1.cell(r,c), bg=GREEN) for c in range(2,NC1+1)]; r+=1
D(ws1, r, 1, "Active Scenario (select from dropdown):", align="L")
SCENARIO_CELL_ROW = r
Y(ws1, r, 2, "Base")
D(ws1, r, 3, None); D(ws1, r, 4, None)
D(ws1, r, 5, "Controls GROWTH_MODEL via INDEX/MATCH", align="L")
ws1.row_dimensions[r].height = RH_D

# Data validation dropdown
dv = DataValidation(type="list",
                    formula1='"Conservative,Base,Optimistic"',
                    allow_blank=False)
dv.error       = "Choose: Conservative, Base, or Optimistic"
dv.errorTitle  = "Invalid Scenario"
dv.prompt      = "Select a scenario"
dv.promptTitle = "Scenario"
ws1.add_data_validation(dv)
dv.add(ws1.cell(row=SCENARIO_CELL_ROW, column=2))
SCENARIO_REF = f"ASSUMPTIONS!$B${SCENARIO_CELL_ROW}"
r += 1

# ── REVENUE ASSUMPTIONS ───────────────────────────────────────────────────────
S(ws1, r, 1, "REVENUE ASSUMPTIONS"); [w(ws1.cell(r,c), bg=GREEN) for c in range(2,NC1+1)]; r+=1
A(ws1, r, 1, "REVENUE ASSUMPTIONS — all figures are estimates. Directional only.")
for c in range(2, NC1+1): w(ws1.cell(r,c), bg=AMBER, fc=AMBR_D)
r+=1

rev_params = [
    ("Average monthly USDC loaded per active user",  "$400",  None, None,
     "Editable"),
    ("Top-up fee rate (confirmed from deck)",         "0.50%", None, None,
     "Confirmed — 0.5% per load"),
    ("Average monthly card spend per active user",   "$180",  None, None,
     "Editable"),
    ("Interchange income to Kite (est.)",             "0.40%", None, None,
     "Gross Visa ~1.5%. Kite captures ~0.3–0.5% via Reap. 0.4% midpoint. Mark as assumption."),
    ("Cashback rate — Phase 2 only",                  "0%",    None, None,
     "Cashback deferred. Set to 0 until Phase 2 confirmed live."),
]
for i, (param, val, _, __, note) in enumerate(rev_params):
    alt = (i % 2 == 0)
    D(ws1, r, 1, param, alt=alt, align="L")
    Y(ws1, r, 2, val)
    D(ws1, r, 3, None, alt=alt); D(ws1, r, 4, None, alt=alt)
    note_cell(ws1, r, 5, note)
    ws1.row_dimensions[r].height = RH_D; r+=1


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 2: GROWTH_MODEL
# ═══════════════════════════════════════════════════════════════════════════════
ws2 = wb.create_sheet("GROWTH_MODEL")
setup(ws2, 13, freeze=4, tab="00C07F")
NC2 = 13

title_bar(ws2, 1, "KITE — 6-MONTH GROWTH MODEL", NC2)

# Scenario label row — references ASSUMPTIONS
r2 = 2
ws2.row_dimensions[r2].height = RH_S
G(ws2, r2, 1, "ACTIVE SCENARIO:")
c_scen = ws2.cell(r2, 2)
c_scen.value  = f"={SCENARIO_REF}"
c_scen.fill   = fl(GREEN); c_scen.font = fn(bold=True, color=WHITE)
c_scen.alignment = ct(); c_scen.border = tb()
for c in range(3, NC2+1): G(ws2, r2, c)

# Column headers
GMCOLS = ["Month", "Market", "New Users", "Churned", "Referral Users",
          "Net New", "Cumulative Active", "Quality Active Users",
          "ICP1 Count", "ICP2 Count", "Top-up Revenue",
          "Interchange Revenue", "Net Margin"]
hdr_row(ws2, 3, GMCOLS)

# Compute Base scenario (default display — SG/PH inactive)
base_rows = compute("Base", sg_on=False, ph_on=False)

r2 = 4
for mo, mrows in base_rows:
    mo_cum_total = 0
    mo_qual      = 0
    mo_tp        = 0.0
    mo_ix        = 0.0
    alt_block    = (mo % 2 == 0)

    for mi, (mkt, d) in enumerate(mrows):
        alt = ((r2 % 2) == 0)
        D(ws2, r2, 1,  mo,        alt=alt, align="C")
        D(ws2, r2, 2,  mkt,       alt=alt, align="L")
        D(ws2, r2, 3,  d["new"],  alt=alt, fmt="#,##0")
        D(ws2, r2, 4,  d["ch"],   alt=alt, fmt="#,##0")
        D(ws2, r2, 5,  d["rf"],   alt=alt, fmt="#,##0")
        D(ws2, r2, 6,  d["net"],  alt=alt, fmt="#,##0")
        D(ws2, r2, 7,  d["cum"],  alt=alt, fmt="#,##0")
        D(ws2, r2, 8,  d["qual"], alt=alt, fmt="#,##0")
        D(ws2, r2, 9,  d["i1"],   alt=alt, fmt="#,##0")
        D(ws2, r2, 10, d["i2"],   alt=alt, fmt="#,##0")
        D(ws2, r2, 11, d["tp"],   alt=alt, fmt='"$"#,##0.00')
        D(ws2, r2, 12, d["ix"],   alt=alt, fmt='"$"#,##0.00')
        D(ws2, r2, 13, d["mg"],   alt=alt, fmt='"$"#,##0.00')
        ws2.row_dimensions[r2].height = RH_D
        mo_cum_total += d["cum"]
        mo_qual      += d["qual"]
        mo_tp        += d["tp"]
        mo_ix        += d["ix"]
        r2 += 1

    # Monthly total row (green)
    green_total_row(ws2, r2, NC2)
    ws2.cell(r2,1).value = mo
    ws2.cell(r2,2).value = f"MONTH {mo} TOTAL"
    ws2.cell(r2,3).value = None
    ws2.cell(r2,4).value = None
    ws2.cell(r2,5).value = None
    ws2.cell(r2,6).value = None
    ws2.cell(r2,7).value = mo_cum_total
    ws2.cell(r2,8).value = mo_qual
    ws2.cell(r2,9).value = round(mo_cum_total * ICP1_MIX)
    ws2.cell(r2,10).value= round(mo_cum_total * ICP2_MIX)
    ws2.cell(r2,11).value= round(mo_tp,2)
    ws2.cell(r2,12).value= round(mo_ix,2)
    ws2.cell(r2,13).value= round(mo_tp + mo_ix, 2)
    for c in range(7, NC2+1):
        cell = ws2.cell(r2,c)
        cell.font = fn(bold=True, color=WHITE)
        cell.alignment = ct()
        cell.border = tb()
        if c >= 11:
            cell.number_format = '"$"#,##0.00'
        else:
            cell.number_format = "#,##0"
    ws2.row_dimensions[r2].height = RH_D
    r2 += 1

# Month 6 final cumulative (already in last total row)
m6_cum   = sum(d["cum"]  for mkt,d in base_rows[-1][1])
m6_qual  = sum(d["qual"] for mkt,d in base_rows[-1][1])
m6_margin= sum(d["mg"]   for mkt,d in base_rows[-1][1])

# Target assessment row
r2 += 1
ws2.row_dimensions[r2].height = RH_D
w(ws2.cell(r2,1), "MONTH 6 TARGET ASSESSMENT", bold=True, align="L")
if m6_cum >= 100000:
    target_cell = ws2.cell(r2, 2)
    w(target_cell, "100K TARGET MET", bg=GRN_BG, bold=True, fc="007700", align="C")
else:
    target_cell = ws2.cell(r2, 2)
    w(target_cell, "BELOW TARGET — review assumptions", bg="FFF3CD", bold=True, fc=AMBR_D, align="C")
for c in range(3, NC2+1):
    D(ws2, r2, c)
r2 += 1

# Footnote rows
for note in [
    "All revenue figures are directional estimates based on assumptions above.",
    "Top-up fee (0.5%) is confirmed. Interchange (0.4%) is estimated.",
    "Do not use these figures in investor materials without validation.",
]:
    ws2.row_dimensions[r2].height = RH_D
    note_cell(ws2, r2, 1, note)
    for c in range(2, NC2+1):
        w(ws2.cell(r2,c), italic=True, fc="6B7280")
    r2 += 1


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 3: CHANNELS
# ═══════════════════════════════════════════════════════════════════════════════
ws3 = wb.create_sheet("CHANNELS")
setup(ws3, 8, freeze=4, tab="4472C4")
NC3 = 8

title_bar(ws3, 1, "KITE — CHANNEL PERFORMANCE MODEL", NC3)
S(ws3, 2, 1, "CHANNEL PERFORMANCE — yellow cells are editable inputs")
for c in range(2, NC3+1): w(ws3.cell(2,c), bg=GREEN)

hdr_row(ws3, 3, ["Channel", "ICP Type", "Monthly Signups",
                 "Activation Rate", "Quality Users",
                 "CAC ($)", "30-Day Retention", "Status"])

# Channel data: (name, icp, signups, act_rate, cac, ret30, is_sample)
channels = [
    ("Filipino FB Groups",          "Freelancers",       280,  0.44, 11,  0.31, True),
    ("Vietnamese TG Groups",        "Freelancers",       340,  0.52,  9,  0.38, True),
    ("SEA Telegram (SG + KL)",      "Crypto Natives",    150,  0.35, 18,  0.27, False),
    ("Request.finance / Bitwage",   "Freelancers Web3",  120,  0.71, 14,  0.55, True),
    ("Search Intent — non-custodial","Crypto Natives",    80,  0.25, 22,  0.20, False),
    ("Twitter/X SEA",               "Crypto Natives",    95,  0.29, 22,  0.18, False),
]

from openpyxl.comments import Comment

r3 = 4
for i, (ch, icp, sigs, act, cac, ret, sample) in enumerate(channels):
    alt   = (i % 2 == 0)
    italic= sample
    D(ws3, r3, 1, ch,  alt=alt, align="L", italic=italic)
    D(ws3, r3, 2, icp, alt=alt, align="L", italic=italic)
    Y(ws3, r3, 3, sigs, italic=italic, fmt="#,##0")
    Y(ws3, r3, 4, act,  italic=italic, fmt="0%")
    # Quality Users formula
    qcell = ws3.cell(r3, 5)
    qcell.value  = f"=C{r3}*D{r3}"
    qcell.fill   = fl(LGRAY if alt else WHITE)
    qcell.font   = fn(italic=italic)
    qcell.alignment = ct(); qcell.border = tb()
    qcell.number_format = "#,##0"
    Y(ws3, r3, 6, cac,  italic=italic, fmt='"$"#,##0')
    Y(ws3, r3, 7, ret,  italic=italic, fmt="0%")
    # Status formula
    scell = ws3.cell(r3, 8)
    scell.value  = f'=IF(D{r3}>0.4,"Scale",IF(D{r3}>=0.2,"Monitor","Pause"))'
    scell.fill   = fl(LGRAY if alt else WHITE)
    scell.font   = fn()
    scell.alignment = ct(); scell.border = tb()
    if sample:
        cmt = Comment("Sample — replace with actuals.", "Kite Model")
        ws3.cell(r3, 3).comment = cmt
    ws3.row_dimensions[r3].height = RH_D
    r3 += 1


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 4: DECISION_MATRIX
# ═══════════════════════════════════════════════════════════════════════════════
ws4 = wb.create_sheet("DECISION_MATRIX")
setup(ws4, 6, freeze=3, tab="FF6B35")
NC4 = 6

title_bar(ws4, 1, "OPERATING DECISION MATRIX — When a Metric Breaks, This Is the Action", NC4)
S(ws4, 2, 1, "Metric Triggers and Responses")
for c in range(2, NC4+1): w(ws4.cell(2,c), bg=GREEN)

hdr_row(ws4, 3, ["Metric", "Threshold That Triggers Action",
                 "What It Signals", "Immediate Action",
                 "Owner", "Time to Act"])

DM = [
    ("Quality Active Users",
     "Declines WoW OR below 20% of registered users",
     "Wrong ICP signing up or product friction blocking activation",
     "Stop all acquisition spend. Interview 10 users. Identify exact drop point before resuming.",
     "Founder", "48 hours"),
    ("Feature Adoption — Card Spend",
     "Below 30% of quality active users making a card transaction",
     "Users holding USDC but not spending. Card is not the default.",
     "Check KYC-to-card activation flow. Add first-spend prompt with small incentive.",
     "Product", "72 hours"),
    ("Referral Rate",
     "Below 0.05 per quality active user per month",
     "Word-of-mouth not working. Referral mechanic is broken or incentive is wrong.",
     "Pause referral program. Interview 5 who referred and 5 who did not. Redesign before relaunch.",
     "Growth", "1 week"),
    ("Channel Activation",
     "Any channel below 20% activation for 2 consecutive weeks",
     "Channel is bringing wrong ICP or messaging sets wrong expectations.",
     "Pause spend on that channel. Do not reallocate budget until root cause is named.",
     "Growth", "1 week"),
    ("Net Margin",
     "Negative for 3 consecutive weeks (excl. month 1)",
     "Top-up volume or card spend too low to cover operating costs at current scale.",
     "Review avg load size and spend per user. If below model, revise ICP targeting.",
     "Founder", "2 weeks"),
    ("Philippines User Target",
     "Coins.ph partnership unsigned by month 2",
     "25K Philippines target at risk. Base case drops to 75K.",
     "Move Philippines to Phase 2. Reallocate acquisition budget to Vietnam and Malaysia.",
     "Founder", "Immediate on signal"),
    ("Singapore User Target",
     "MAS/DTSP clarity not received by month 2",
     "15K Singapore target blocked. Phase 1 addressable drops to 60K.",
     "Hold Singapore spend. Do not onboard SG users until regulatory status confirmed.",
     "Founder", "Immediate on signal"),
]

r4 = 4
for i, row_data in enumerate(DM):
    alt = (i % 2 == 0)
    for c, val in enumerate(row_data, 1):
        D(ws4, r4, c, val, alt=alt, align="L" if c not in (5,6) else "C")
    ws4.row_dimensions[r4].height = RH_D
    r4 += 1


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 5: SUMMARY
# ═══════════════════════════════════════════════════════════════════════════════
ws5 = wb.create_sheet("SUMMARY")
setup(ws5, 9, freeze=3, tab="1A1A2E")
NC5 = 9

title_bar(ws5, 1, "KITE — STRATEGIC SUMMARY DASHBOARD", NC5)
S(ws5, 2, 1, "Base Scenario — VN + MY Active (SG / PH Conditional)")
for c in range(2, NC5+1): w(ws5.cell(2,c), bg=GREEN)

# ── 2×2 STAT BOXES ────────────────────────────────────────────────────────────
# Box 1 (cols 1-4): Month-6 Cumulative Active
# Box 2 (cols 6-9): Month-6 Quality Active
# Box 3 (cols 1-4): Month-6 Net Margin
# Box 4 (cols 6-9): Top Channel by Activation

r5 = 3

def stat_box(ws, row, col_start, label, value, sub, nc=4):
    ws.row_dimensions[row].height   = RH_D
    ws.row_dimensions[row+1].height = RH_H
    ws.row_dimensions[row+2].height = RH_D
    # Label row (navy)
    for c in range(col_start, col_start+nc):
        H(ws, row, c, label if c == col_start else None)
    # Value row (green)
    for c in range(col_start, col_start+nc):
        G(ws, row+1, c, value if c == col_start else None)
    # Sub row
    for c in range(col_start, col_start+nc):
        D(ws, row+2, c, sub if c == col_start else None, align="L")

stat_box(ws5, r5, 1, "MONTH 6 — CUMULATIVE ACTIVE USERS",
         f"{m6_cum:,}", "Base scenario, VN + MY only (SG/PH inactive)")
stat_box(ws5, r5, 6, "MONTH 6 — QUALITY ACTIVE USERS",
         f"{m6_qual:,}", "Cumulative Active × 45% Activation Rate")

r5 += 4  # 3 rows per box + 1 gap
blank_row(ws5, r5, NC5); r5 += 1

stat_box(ws5, r5, 1, "MONTH 6 — NET MARGIN (USD)",
         f"${m6_margin:,.2f}", "Top-up (0.5%) + Interchange (0.4%) combined")

top_ch_by_act = max(channels, key=lambda x: x[3])
stat_box(ws5, r5, 6, "TOP CHANNEL BY ACTIVATION RATE",
         top_ch_by_act[0], f"{top_ch_by_act[3]*100:.0f}% activation | CAC ${top_ch_by_act[4]}")

r5 += 4
blank_row(ws5, r5, NC5); r5 += 1

# ── SCENARIO COMPARISON TABLE ─────────────────────────────────────────────────
S(ws5, r5, 1, "SCENARIO COMPARISON (VN + MY ACTIVE; SG/PH INACTIVE)")
for c in range(2, NC5+1): w(ws5.cell(r5,c), bg=GREEN)
r5 += 1

hdr_row(ws5, r5, ["Scenario", "Month-6 Active Users",
                  "Month-6 Net Margin", "100K Target Met",
                  "Notes"], nc=NC5)
r5 += 1

scen_colors = {"Conservative": (LGRAY, BLACK), "Base": (WHITE, BLACK), "Optimistic": (GRN_BG, "007700")}
for i, sc_name in enumerate(["Conservative", "Base", "Optimistic"]):
    sc_rows = compute(sc_name, sg_on=False, ph_on=False)
    sc_m6   = sum(d["cum"] for _, d in sc_rows[-1][1])
    sc_mg   = sum(d["mg"]  for _, d in sc_rows[-1][1])
    target  = "YES" if sc_m6 >= 100000 else "NO — activate SG/PH to approach 100K"
    bg, fc  = scen_colors[sc_name]
    for c, val in enumerate(
        [sc_name, f"{sc_m6:,}", f"${sc_mg:,.2f}", target,
         "Activate SG+PH toggles to increase" if sc_m6 < 100000 else "Target met"], 1):
        w(ws5.cell(r5, c), val, bg=bg, fc=fc, align="C" if c != 5 else "L",
          bold=(sc_name=="Base"))
        for extra in range(6, NC5+1):
            w(ws5.cell(r5, extra), bg=bg, fc=fc)
    ws5.row_dimensions[r5].height = RH_D; r5 += 1

blank_row(ws5, r5, NC5); r5 += 1

# ── CONDITIONAL MARKET STATUS ─────────────────────────────────────────────────
S(ws5, r5, 1, "CONDITIONAL MARKET STATUS")
for c in range(2, NC5+1): w(ws5.cell(r5,c), bg=GREEN)
r5 += 1

for mkt, ref_cell, target, cond_note in [
    ("Philippines", "ASSUMPTIONS!$B$17", "25,000 users",
     "Requires Coins.ph off-ramp agreement"),
    ("Singapore",   "ASSUMPTIONS!$B$16", "15,000 users",
     "Requires MAS/DTSP regulatory clarity"),
]:
    # Default FALSE so show INACTIVE with amber
    w(ws5.cell(r5,1), mkt, bold=True, align="L")
    status_cell = ws5.cell(r5,2)
    status_cell.value = f"INACTIVE — {target} not counted"
    status_cell.fill  = fl(AMBER); status_cell.font = fn(bold=True, color=AMBR_D)
    status_cell.alignment = lt(); status_cell.border = tb()
    w(ws5.cell(r5,3), cond_note, italic=True, fc="6B7280", align="L")
    for c in range(4, NC5+1): D(ws5, r5, c)
    ws5.row_dimensions[r5].height = RH_D; r5 += 1

blank_row(ws5, r5, NC5); r5 += 1

# Footer
footer_notes = [
    "Model built for directional planning only. All assumptions in ASSUMPTIONS sheet.",
    "Revenue estimates are not forecasts. Activate conditional markets only when dependencies confirmed.",
    "Blended churn: 4.6% (ICP1 Freelancers 3% × 60% + ICP2 Crypto 7% × 40%).",
]
for note in footer_notes:
    note_cell(ws5, r5, 1, note)
    for c in range(2, NC5+1): w(ws5.cell(r5,c), italic=True, fc="6B7280")
    ws5.row_dimensions[r5].height = RH_D; r5 += 1


# ─── SAVE ─────────────────────────────────────────────────────────────────────
out = "/home/user/claude/kite_100k_model.xlsx"
wb.save(out)
print(f"Saved: {out}")
