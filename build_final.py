"""
Builds kite_100k_model_final.xlsx with all 7 changes applied.
Rebuilt from scratch preserving the same visual style (white/gray, Calibri 11).
"""
import os, sys
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

os.makedirs("/mnt/user-data/outputs", exist_ok=True)
OUT = "/mnt/user-data/outputs/kite_100k_model_final.xlsx"

# ── palette ───────────────────────────────────────────────────────────────────
INK  = "1A1A2E"
GRAY = "F7F7F7"
MID  = "9CA3AF"
WHITE= "FFFFFF"
RULE = "D1D5DB"

# ── AUTHORITATIVE ASSUMPTION CELL REFERENCES ──────────────────────────────────
# Assumptions rows (post-restructure):
#   5  = Activation rate      cols B(Cons) C(Base) D(Opt)
#   6  = Referral rate        cols B/C/D
#   7  = Blended churn 0.046  cols B/C/D (identical)
#   10 = VN M1 signups        B/C/D
#   11 = VN ramp factor       B/C/D
#   12 = MY M1 signups        B/C/D
#   13 = MY ramp factor       B/C/D
#   14 = SG M1 signups        B/C/D
#   15 = SG ramp factor       B/C/D
#   16 = PH M1 signups        B/C/D
#   17 = PH ramp factor       B/C/D
#   28 = SG toggle Y/N        col B  (single cell, not per scenario)
#   29 = PH toggle Y/N        col B
#   33 = avg USDC load 400    col B
#   34 = topup fee 0.005      col B
#   35 = avg card spend 180   col B
#   36 = interchange 0.004    col B

def a(row, col="C"):
    """Absolute Assumptions cell ref."""
    return f"Assumptions!${col}${row}"

# Scenarios: "C"=Conservative (col B), "B"=Base (col C), "O"=Optimistic (col D)
CHURN = {"C": a(7,"B"),  "B": a(7,"C"),  "O": a(7,"D")}
ACT   = {"C": a(5,"B"),  "B": a(5,"C"),  "O": a(5,"D")}
REF   = {"C": a(6,"B"),  "B": a(6,"C"),  "O": a(6,"D")}

VN_M1 ={"C":a(10,"B"),"B":a(10,"C"),"O":a(10,"D")}
VN_RMP={"C":a(11,"B"),"B":a(11,"C"),"O":a(11,"D")}
MY_M1 ={"C":a(12,"B"),"B":a(12,"C"),"O":a(12,"D")}
MY_RMP={"C":a(13,"B"),"B":a(13,"C"),"O":a(13,"D")}
SG_M1 ={"C":a(14,"B"),"B":a(14,"C"),"O":a(14,"D")}
SG_RMP={"C":a(15,"B"),"B":a(15,"C"),"O":a(15,"D")}
PH_M1 ={"C":a(16,"B"),"B":a(16,"C"),"O":a(16,"D")}
PH_RMP={"C":a(17,"B"),"B":a(17,"C"),"O":a(17,"D")}

SG_TOG = a(28,"B")
PH_TOG = a(29,"B")
LOAD   = a(33,"B")
TU_FEE = a(34,"B")
SPEND  = a(35,"B")
IX_FEE = a(36,"B")

# Growth Model column layout (10 columns):
# A=Month B=Vietnam C=Malaysia D=Singapore E=Philippines
# F=Referrals G=TotalActive H=TopupRev I=InterchangeRev J=vs100K
GM_COLS = ["Month","Vietnam","Malaysia","Singapore","Philippines",
           "Referrals","Total Active","Top-up Revenue","Interchange Revenue","vs 100K"]

# Growth Model table start rows
CONS_R1 = 11   # Conservative M1 data row
BASE_R1 = 21   # Base M1 data row
OPT_R1  = 31   # Optimistic M1 data row
CONS_TOT= 17   # Conservative totals row
BASE_TOT= 27
OPT_TOT = 37

# Scenario summary rows (Scenario Summary table at top of Growth Model)
SUM_CONS= 5
SUM_BASE= 6
SUM_OPT = 7

# ── style helpers (same palette as kite_100k_clean) ───────────────────────────
def fl(h): return PatternFill("solid", fgColor=h)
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
    if v is not None:
        cl.value = v
    cl.font      = fn(size, bold, fc, italic)
    cl.fill      = fl(bg)
    cl.alignment = ct() if align=="C" else (rt() if align=="R" else lt())
    if border:  cl.border = border
    if fmt:     cl.number_format = fmt
    return cl

def setup(ws, col_widths, freeze=(3,1)):
    for i, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = ws.cell(*freeze)
    ws.sheet_view.showGridLines = False

def gap(ws, r, nc):
    for c in range(1, nc+1):
        ws.cell(r, c).fill = fl(WHITE)
    ws.row_dimensions[r].height = 6

def sheet_title(ws, r, label, nc):
    ws.row_dimensions[r].height = 32
    cell(ws, r, 1, label, size=14, bold=True)
    for c in range(2, nc+1):
        ws.cell(r, c).fill = fl(WHITE)

def col_hdrs(ws, r, labels, nc=None):
    ws.row_dimensions[r].height = 22
    for i, lbl in enumerate(labels, 1):
        cell(ws, r, i, lbl, size=10, bold=True, align="C", border=bot(True))
    if nc:
        for i in range(len(labels)+1, nc+1):
            ws.cell(r,i).border = bot(True)
            ws.cell(r,i).fill   = fl(WHITE)

def sub_lbl(ws, r, label, nc):
    ws.row_dimensions[r].height = 20
    cell(ws, r, 1, label, size=10, bold=True, fc=MID, border=bot(False))
    for c in range(2, nc+1):
        ws.cell(r,c).fill   = fl(WHITE)
        ws.cell(r,c).border = bot(False)

def drow(ws, r, values, alt=False, fmts=None, aligns=None, bold=False, fc=INK):
    ws.row_dimensions[r].height = 18
    bg = GRAY if alt else WHITE
    for i, v in enumerate(values, 1):
        fmt   = fmts[i-1]   if fmts   else None
        align = aligns[i-1] if aligns else "L"
        cell(ws, r, i, v, bg=bg, fmt=fmt, align=align,
             bold=bold, fc=fc, border=bot(False))

def tot_row(ws, r, values, fmts=None, aligns=None):
    ws.row_dimensions[r].height = 20
    for i, v in enumerate(values, 1):
        fmt   = fmts[i-1]   if fmts   else None
        align = aligns[i-1] if aligns else "C"
        cell(ws, r, i, v, bold=True, fmt=fmt, align=align,
             border=Border(top=Side(style="thin", color=RULE),
                           bottom=Side(style="medium", color=INK)))

def note_row(ws, r, text, nc):
    ws.row_dimensions[r].height = 16
    cell(ws, r, 1, text, size=9, italic=True, fc=MID)
    for c in range(2, nc+1):
        ws.cell(r,c).fill = fl(WHITE)

# ── FORMULA BUILDERS ──────────────────────────────────────────────────────────
def mkt_formula(sc, mkt, month, prev_r, prev_col):
    """
    Cumulative active users for one market in one month.
    sc = "C"(conservative) / "B"(base) / "O"(optimistic)
    """
    m1  = {"vn":VN_M1, "my":MY_M1, "sg":SG_M1, "ph":PH_M1}[mkt][sc]
    rmp = {"vn":VN_RMP,"my":MY_RMP,"sg":SG_RMP,"ph":PH_RMP}[mkt][sc]
    churn = CHURN[sc]

    new_sig  = f"{m1}*{rmp}^{month-1}"
    survivor = f"{prev_col}{prev_r}*(1-{churn})"

    if mkt == "vn" or mkt == "my":
        if month == 1:
            return f"={m1}"
        return f"={survivor}+{new_sig}"

    # Conditional markets (sg, ph)
    if sc == "C":                 # Conservative: always off
        return 0
    if sc == "O":                 # Optimistic: always on
        if month == 1:
            return f"={m1}"
        return f"={survivor}+{new_sig}"
    # Base: use toggle
    tog = SG_TOG if mkt == "sg" else PH_TOG
    if month == 1:
        return f'=IF({tog}="Y",{m1},0)'
    return f'=IF({tog}="Y",{survivor}+{new_sig},0)'

def write_scenario_table(ws, sc, r1, tot_r, nc):
    """Write 6 data rows + 1 totals row for one scenario."""
    MKT_COLS = {"vn": "B", "my": "C", "sg": "D", "ph": "E"}

    for mo in range(1, 7):
        r     = r1 + mo - 1
        alt   = (mo % 2 == 0)
        prev_r= r - 1

        ws.row_dimensions[r].height = 18
        bg = GRAY if alt else WHITE

        # A: Month label
        cell(ws, r, 1, f"M{mo}", bg=bg, align="C", border=bot(False))

        # B-E: Market formulas
        for mkt, col_letter in MKT_COLS.items():
            col_i = ord(col_letter) - ord("A") + 1
            f = mkt_formula(sc, mkt, mo, prev_r, col_letter)
            if f == 0:
                cell(ws, r, col_i, 0, bg=bg, align="C", fmt="#,##0", border=bot(False))
            else:
                c = ws.cell(r, col_i)
                c.value = f
                c.fill  = fl(bg); c.alignment = ct()
                c.border= bot(False); c.number_format = "#,##0"
                c.font  = fn()

        # F: Referrals
        ref_formula = 0 if mo == 1 else f"=G{prev_r}*{REF[sc]}"
        if ref_formula == 0:
            cell(ws, r, 6, 0, bg=bg, align="C", fmt="#,##0", border=bot(False))
        else:
            c = ws.cell(r, 6)
            c.value = ref_formula; c.fill = fl(bg); c.alignment = ct()
            c.border= bot(False); c.number_format = "#,##0"; c.font = fn()

        # G: Total Active = B+C+D+E+F
        c = ws.cell(r, 7)
        c.value = f"=B{r}+C{r}+D{r}+E{r}+F{r}"
        c.fill = fl(bg); c.alignment = ct()
        c.border = bot(False); c.number_format = "#,##0"; c.font = fn()

        # H: Top-up Revenue = G * LOAD * TU_FEE
        c = ws.cell(r, 8)
        c.value = f"=G{r}*{LOAD}*{TU_FEE}"
        c.fill = fl(bg); c.alignment = ct()
        c.border = bot(False); c.number_format = '"$"#,##0'; c.font = fn()

        # I: Interchange Revenue = G * SPEND * IX_FEE
        c = ws.cell(r, 9)
        c.value = f"=G{r}*{SPEND}*{IX_FEE}"
        c.fill = fl(bg); c.alignment = ct()
        c.border = bot(False); c.number_format = '"$"#,##0'; c.font = fn()

        # J: vs 100K
        c = ws.cell(r, 10)
        c.value = f"=G{r}/100000"
        c.fill = fl(bg); c.alignment = ct()
        c.border = bot(False); c.number_format = "0.0%"; c.font = fn()

    # Totals row (Month 6 active + sum of all revenue months)
    r6 = r1 + 5   # M6 data row
    ws.row_dimensions[tot_r].height = 20
    bdr = Border(top=Side(style="thin", color=RULE),
                 bottom=Side(style="medium", color=INK))
    labels = ["M6", f"=B{r6}", f"=C{r6}", f"=D{r6}", f"=E{r6}",
              f"=F{r6}", f"=G{r6}",
              f"=SUM(H{r1}:H{r6})", f"=SUM(I{r1}:I{r6})",
              f"=G{r6}/100000"]
    fmts   = [None,"#,##0","#,##0","#,##0","#,##0","#,##0","#,##0",
              '"$"#,##0','"$"#,##0',"0.0%"]
    for i, (val, fmt) in enumerate(zip(labels, fmts), 1):
        c = ws.cell(tot_r, i)
        c.value = val; c.font = fn(bold=True)
        c.fill = fl(WHITE); c.alignment = ct()
        c.border = bdr; c.number_format = fmt or "@"


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 1 — ASSUMPTIONS
# ═════════════════════════════════════════════════════════════════════════════
wb  = openpyxl.Workbook()
ws1 = wb.active
ws1.title = "Assumptions"
setup(ws1, [30, 14, 14, 14, 38], freeze=(3,1))
NC1 = 5

sheet_title(ws1, 1, "Assumptions", NC1)
gap(ws1, 2, NC1)

# Row 3: col headers
col_hdrs(ws1, 3, ["Parameter","Conservative","Base","Optimistic","Note"])

# Row 4: Growth Drivers sub-label
sub_lbl(ws1, 4, "Growth Drivers", NC1)

# Row 5: Activation rate
drow(ws1, 5, ["Activation rate (first card txn ≤14d)","35%","45%","60%","Editable"],
     aligns=["L","C","C","C","L"])
# Row 6: Referral rate
drow(ws1, 6, ["Referral rate (new activated / active user / month)",
              0.05, 0.10, 0.20, "Editable"],
     fmts=[None,"0.00","0.00","0.00",None],
     aligns=["L","C","C","C","L"], alt=True)
# Row 7: Blended churn (numeric — formulas reference this)
drow(ws1, 7, ["Blended churn  [60% × 3% + 40% × 7%]",
              0.046, 0.046, 0.046,
              "Fixed. Changes only if ICP mix changes."],
     fmts=[None,"0.0%","0.0%","0.0%",None],
     aligns=["L","C","C","C","L"])

gap(ws1, 8, NC1)

# Row 9: Acquisition sub-label
sub_lbl(ws1, 9, "Acquisition — Month 1 Signups & Ramp Factor", NC1)

acq_data = [
    ("Vietnam — Month 1 signups",       800,  1500, 3000),
    ("Vietnam — monthly ramp factor",   1.15, 1.25, 1.40),
    ("Malaysia — Month 1 signups",      500,   900, 1800),
    ("Malaysia — monthly ramp factor",  1.10,  1.20, 1.35),
    ("Singapore — Month 1 signups",     400,   600, 1200),
    ("Singapore — monthly ramp factor", 1.10,  1.20, 1.35),
    ("Philippines — Month 1 signups",   600,   900, 1800),
    ("Philippines — ramp factor",       1.10,  1.20, 1.35),
]
for i, (label, c, b, o) in enumerate(acq_data):
    r = 10 + i
    drow(ws1, r, [label, c, b, o, "Editable"],
         fmts=[None,"#,##0.00","#,##0.00","#,##0.00",None],
         aligns=["L","C","C","C","L"], alt=(i%2==0))

gap(ws1, 18, NC1)

# Row 19: Markets sub-label
sub_lbl(ws1, 19, "Markets", NC1)
col_hdrs(ws1, 20, ["Market","Status","Activated","User Target","Condition"])

markets_data = [
    ("Vietnam",        "Live",        "Month 1", "25,000", "—"),
    ("Malaysia",       "Live",        "Month 1", "15,000", "—"),
    ("Singapore",      "Conditional", "Month 3", "15,000", "MAS / DTSP regulatory clarity"),
    ("Philippines",    "Conditional", "Month 3", "25,000", "Coins.ph off-ramp signed"),
    ("Organic Referral","Derived",    "—",       "20,000", "Referral rate ≥ 0.10"),
]
for i, row in enumerate(markets_data):
    drow(ws1, 21+i, list(row),
         aligns=["L","C","C","C","L"], alt=(i%2==0))

gap(ws1, 26, NC1)

# Row 27: Conditional toggles sub-label
sub_lbl(ws1, 27, "Conditional Market Toggles — set Y to include in projections", NC1)

# Row 28: SG toggle  ← SG_TOG = Assumptions!$B$28
drow(ws1, 28, ["Singapore active in projections (Y / N)", "N", "", "",
               "Set to Y when MAS / DTSP clarity received"],
     aligns=["L","C","C","C","L"])
# Row 29: PH toggle  ← PH_TOG = Assumptions!$B$29
drow(ws1, 29, ["Philippines active in projections (Y / N)", "Y", "", "",
               "Base case = Y. Set to N if Coins.ph deal not signed."],
     aligns=["L","C","C","C","L"], alt=True)

gap(ws1, 30, NC1)

# Row 31: Revenue sub-label
sub_lbl(ws1, 31, "Revenue Inputs", NC1)
col_hdrs(ws1, 32, ["Parameter","Value","","","Note"])

# Rows 33-37 — numeric values so formulas can use them
rev_data = [
    ("Avg monthly USDC loaded per active user",       400,   '"$"#,##0',  "Editable"),
    ("Top-up fee rate",                               0.005, "0.00%",     "Confirmed"),
    ("Avg monthly card spend per active user",        180,   '"$"#,##0',  "Editable"),
    ("Interchange to Kite (est.)",                    0.004, "0.00%",
     "Gross Visa ~1.5%. Kite ~0.4% via Reap. Estimate only."),
    ("Cashback — Phase 2",                            0,     "0%",        "Deferred. Not in model."),
]
for i, (label, val, fmt, note) in enumerate(rev_data):
    r = 33 + i
    ws1.row_dimensions[r].height = 18
    alt = (i % 2 == 0)
    cell(ws1, r, 1, label, bg=GRAY if alt else WHITE, align="L", border=bot(False))
    cell(ws1, r, 2, val,   bg=GRAY if alt else WHITE, align="C",
         fmt=fmt, border=bot(False))
    for c in [3,4]:
        ws1.cell(r,c).fill = fl(GRAY if alt else WHITE)
        ws1.cell(r,c).border = bot(False)
    cell(ws1, r, 5, note,  bg=GRAY if alt else WHITE, align="L",
         italic=True, fc=MID, border=bot(False))


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 2 — GROWTH MODEL
# ═════════════════════════════════════════════════════════════════════════════
ws2 = wb.create_sheet("Growth Model")
# 10 columns
setup(ws2, [8, 13, 13, 13, 13, 13, 14, 15, 15, 10], freeze=(4,1))
NC2 = 10

sheet_title(ws2, 1, "Growth Model — Path to 100K", NC2)
gap(ws2, 2, NC2)

# ── Scenario Summary ──────────────────────────────────────────────────────────
sub_lbl(ws2, 3, "Scenario Summary — Month 6", NC2)
col_hdrs(ws2, 4, ["Scenario","M6 Active Users","% of 100K","100K Met?","Note"],
         nc=NC2)

def scen_summary_row(ws, r, label, tot_row_ref, note, alt=False):
    ws.row_dimensions[r].height = 18
    bg = GRAY if alt else WHITE
    cell(ws, r, 1, label,                    bg=bg, align="L", border=bot(False),
         bold=(label=="Base"))
    c = ws.cell(r,2)
    c.value=f"=G{tot_row_ref}"; c.fill=fl(bg); c.alignment=ct()
    c.border=bot(False); c.number_format="#,##0"; c.font=fn(bold=(label=="Base"))
    c = ws.cell(r,3)
    c.value=f"=G{tot_row_ref}/100000"; c.fill=fl(bg); c.alignment=ct()
    c.border=bot(False); c.number_format="0.0%"; c.font=fn(bold=(label=="Base"))
    c = ws.cell(r,4)
    c.value=f'=IF(G{tot_row_ref}>=100000,"Yes","No")'
    c.fill=fl(bg); c.alignment=ct(); c.border=bot(False)
    c.font=fn(bold=(label=="Base"))
    cell(ws, r, 5, note, bg=bg, align="L", italic=True, fc=MID, border=bot(False))
    for col in range(6, NC2+1):
        ws.cell(r,col).fill=fl(bg); ws.cell(r,col).border=bot(False)

scen_summary_row(ws2, SUM_CONS, "Conservative", CONS_TOT,
                 "VN + MY only — SG/PH excluded")
scen_summary_row(ws2, SUM_BASE, "Base",         BASE_TOT,
                 "VN + MY + PH (per toggle). SG excluded.", alt=True)
scen_summary_row(ws2, SUM_OPT,  "Optimistic",   OPT_TOT,
                 "VN + MY + SG + PH — all markets on")

gap(ws2, 8, NC2)

# ── Conservative Scenario ────────────────────────────────────────────────────
sub_lbl(ws2, 9, "Conservative Scenario  (activation 35%  |  referral 0.05  |  SG/PH off)", NC2)
col_hdrs(ws2, 10, GM_COLS)
write_scenario_table(ws2, "C", CONS_R1, CONS_TOT, NC2)   # rows 11-17

gap(ws2, 18, NC2)

# ── Base Scenario ─────────────────────────────────────────────────────────────
sub_lbl(ws2, 19, "Base Scenario  (activation 45%  |  referral 0.10  |  PH on, SG off)", NC2)
col_hdrs(ws2, 20, GM_COLS)
write_scenario_table(ws2, "B", BASE_R1, BASE_TOT, NC2)   # rows 21-27

gap(ws2, 28, NC2)

# ── Optimistic Scenario ───────────────────────────────────────────────────────
sub_lbl(ws2, 29, "Optimistic Scenario  (activation 60%  |  referral 0.20  |  SG+PH on)", NC2)
col_hdrs(ws2, 30, GM_COLS)
write_scenario_table(ws2, "O", OPT_R1, OPT_TOT, NC2)   # rows 31-37

gap(ws2, 38, NC2)

# ── How to Close the Gap ──────────────────────────────────────────────────────
sub_lbl(ws2, 39, "How to Close the Gap to 100K", NC2)
col_hdrs(ws2, 40, ["Lever","Additional M6 Users","Condition"], nc=NC2)

levers = [
    ("Activate Philippines",       "~25,000", "Coins.ph off-ramp signed"),
    ("Activate Singapore",         "~15,000", "MAS / DTSP regulatory clarity"),
    ("Optimistic acquisition ramp","~59,000", "Lift ramp factor to 1.40× across all markets"),
    ("Improve referral rate",      "~8,000",  "Lift referral from 0.10 → 0.20 per user"),
]
for i, (lever, uplift, cond) in enumerate(levers):
    drow(ws2, 41+i, [lever, uplift, cond] + [""]*7,
         alt=(i%2==0), aligns=["L","C","L"]+["L"]*7)

gap(ws2, 45, NC2)
note_row(ws2, 46,
    "Top-up fee (0.5%) confirmed. Interchange (0.4%) estimated via Reap. "
    "Revenue figures are directional — do not use in investor materials without validation.", NC2)


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 3 — CHANNELS
# ═════════════════════════════════════════════════════════════════════════════
ws3 = wb.create_sheet("Channels")
setup(ws3, [28, 20, 14, 12, 10, 14, 14, 12], freeze=(4,1))
NC3 = 8

sheet_title(ws3, 1, "Channels", NC3)
gap(ws3, 2, NC3)
sub_lbl(ws3, 3, "Channel Performance — replace sample data with actuals", NC3)
col_hdrs(ws3, 4, ["Channel","ICP","Monthly Signups","Activation",
                  "CAC ($)","Quality Users","30-Day Retention","Status"])

# Data rows 5-10 (inputs: signups, activation, CAC, retention)
channels = [
    ("Vietnamese Telegram Groups", "Freelancers",       340, 0.52,  9, 0.38),
    ("Filipino Facebook Groups",   "Freelancers",       280, 0.44, 11, 0.31),
    ("Request.finance / Bitwage",  "Freelancers Web3",  120, 0.71, 14, 0.55),
    ("SEA Telegram (SG + KL)",     "Crypto Natives",    150, 0.35, 18, 0.27),
    ("Twitter/X SEA",              "Crypto Natives",     95, 0.29, 22, 0.18),
    ("Search — non-custodial",     "Crypto Natives",     80, 0.25, 22, 0.20),
]
for i, (ch, icp, sigs, act, cac, ret) in enumerate(channels):
    r   = 5 + i
    alt = (i % 2 == 0)
    bg  = GRAY if alt else WHITE

    cell(ws3, r, 1, ch,   bg=bg, align="L", border=bot(False))
    cell(ws3, r, 2, icp,  bg=bg, align="L", border=bot(False))
    cell(ws3, r, 3, sigs, bg=bg, align="C", fmt="#,##0",  border=bot(False))
    cell(ws3, r, 4, act,  bg=bg, align="C", fmt="0%",     border=bot(False))
    cell(ws3, r, 5, cac,  bg=bg, align="C", fmt='"$"0',   border=bot(False))
    # F: Quality Users — formula
    c = ws3.cell(r, 6)
    c.value = f"=C{r}*D{r}"; c.fill=fl(bg); c.alignment=ct()
    c.border=bot(False); c.number_format="#,##0"; c.font=fn()
    cell(ws3, r, 7, ret, bg=bg, align="C", fmt="0%",  border=bot(False))
    # H: Status — formula
    c = ws3.cell(r, 8)
    c.value = f'=IF(D{r}>0.4,"Scale",IF(D{r}>=0.2,"Monitor","Pause"))'
    c.fill=fl(bg); c.alignment=ct(); c.border=bot(False); c.font=fn()

# Row 11: Totals row
tot_r3 = 11
ws3.row_dimensions[tot_r3].height = 20
bdr3 = Border(top=Side(style="thin", color=RULE),
              bottom=Side(style="medium", color=INK))
tot_vals = [
    ("Totals",                    None,          "L"),
    ("",                          None,          "C"),
    ("=SUM(C5:C10)",              "#,##0",       "C"),
    ("=SUMPRODUCT(C5:C10,D5:D10)/SUM(C5:C10)", "0%", "C"),
    ("=SUMPRODUCT(C5:C10,E5:E10)/SUM(C5:C10)", '"$"0.00', "C"),
    ("=SUM(F5:F10)",              "#,##0",       "C"),
    ("",                          None,          "C"),
    ("",                          None,          "C"),
]
for i, (val, fmt, align) in enumerate(tot_vals, 1):
    c = ws3.cell(tot_r3, i)
    c.value = val; c.font = fn(bold=True)
    c.fill = fl(WHITE); c.alignment = ct() if align=="C" else lt()
    c.border = bdr3
    if fmt: c.number_format = fmt

gap(ws3, 12, NC3)

# Scale / Monitor / Pause rules
sub_lbl(ws3, 13, "When to Scale / Monitor / Pause", NC3)
col_hdrs(ws3, 14, ["Status","Rule","Action"], nc=NC3)
rules = [
    ("Scale",   "Activation > 40%",              "Increase budget. Double signups target."),
    ("Monitor", "Activation 20–40%",              "Hold spend. Audit messaging and ICP fit."),
    ("Pause",   "Activation < 20% for 2 weeks",  "Stop spend. Diagnose before reallocating."),
]
for i, (status, rule, action) in enumerate(rules):
    drow(ws3, 15+i, [status, rule, action]+[""]*5,
         alt=(i%2==0), aligns=["L","L","L"]+["L"]*5)


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 4 — DECISION MATRIX
# ═════════════════════════════════════════════════════════════════════════════
ws4 = wb.create_sheet("Decision Matrix")
setup(ws4, [28, 30, 28, 36, 16], freeze=(4,1))
NC4 = 5

sheet_title(ws4, 1, "Decision Matrix — When a Metric Breaks, Do This", NC4)
gap(ws4, 2, NC4)
sub_lbl(ws4, 3, "Operating Triggers and Responses", NC4)
col_hdrs(ws4, 4, ["Metric","Trigger","Signal","Action","Time to Act"])

dm = [
    ("Quality Active Users",
     "Week-on-week decline  OR  below 20% of registered users",
     "Wrong ICP signing up, or product friction blocking activation",
     "Stop acquisition spend. Interview 10 users. Identify exact drop point before resuming.",
     "48 hours"),
    ("Card Spend Activation",
     "Below 30% of quality active users making a card transaction",
     "Card is not the default spend tool. Users holding USDC but not spending.",
     "Audit KYC-to-card activation flow. Add a first-spend prompt with small incentive.",
     "72 hours"),
    ("Referral Rate",
     "Below 0.05 per user per month by day 31",
     "Word-of-mouth is not compounding. Referral mechanic is broken or incentive wrong.",
     "Pause referral program. Interview 5 referrers and 5 non-referrers. Redesign before relaunch.",
     "1 week"),
    ("Net Revenue",
     "Negative for 3 consecutive weeks after month 1",
     "Load or card spend volume is below model assumptions at current scale.",
     "Review avg load size vs $400 assumption. Revise ICP targeting if consistently below.",
     "2 weeks"),
    ("Philippines",
     "Coins.ph unsigned by end of month 2",
     "25K Philippines user target is blocked.",
     "Set PH toggle to N in Assumptions. Reallocate acquisition budget to VN and MY.",
     "Immediate"),
    ("Singapore",
     "MAS / DTSP clarity not received by month 2",
     "15K Singapore target is blocked. Phase 1 addressable drops to 65K.",
     "Set SG toggle to N in Assumptions. Hold all SG spend until regulatory status confirmed.",
     "Immediate"),
]
for i, row in enumerate(dm):
    drow(ws4, 5+i, list(row), alt=(i%2==0),
         aligns=["L","L","L","L","C"])


# ═════════════════════════════════════════════════════════════════════════════
# SHEET 5 — SUMMARY
# ═════════════════════════════════════════════════════════════════════════════
ws5 = wb.create_sheet("Summary")
setup(ws5, [32, 22, 18, 18, 30], freeze=(3,1))
NC5 = 5

sheet_title(ws5, 1, "Summary", NC5)
gap(ws5, 2, NC5)
sub_lbl(ws5, 3, "Base Case — Month 6", NC5)
col_hdrs(ws5, 4, ["Metric","Value","","","Note"], nc=NC5)

# Four summary stats pulling from Growth Model
gm = "'Growth Model'"
ch = "Channels"

# M6 active (base) = G{BASE_TOT} on Growth Model
base_m6_ref = f"={gm}!G{BASE_TOT}"
# M6 revenue (base) = H+I of base totals row
base_rev_ref = f"={gm}!H{BASE_TOT}+{gm}!I{BASE_TOT}"
# Top channel by activation
top_ch_ref   = f"=INDEX({ch}!A5:A10,MATCH(MAX({ch}!D5:D10),{ch}!D5:D10,0))"
# 100K target met
target_ref   = (f'=IF({gm}!G{BASE_TOT}>=100000,'
                f'"YES — base case hits target",'
                f'"NO — activate conditional markets")')

summary_stats = [
    ("Month 6 Active Users — Base Case",   base_m6_ref,  "#,##0",  "Pulls from Growth Model base totals row"),
    ("Month 6 Net Revenue — Base Case",    base_rev_ref, '"$"#,##0',"Top-up + interchange combined"),
    ("Top Channel by Activation Rate",     top_ch_ref,   "@",       "Highest activation% in Channels sheet"),
    ("100K Target Met (Base)",             target_ref,   "@",       "Based on base case M6 active"),
]
for i, (metric, val_formula, fmt, note) in enumerate(summary_stats):
    r = 5 + i
    ws5.row_dimensions[r].height = 18
    alt = (i % 2 == 0)
    bg  = GRAY if alt else WHITE
    cell(ws5, r, 1, metric, bg=bg, align="L", border=bot(False))
    c = ws5.cell(r, 2)
    c.value = val_formula; c.fill=fl(bg); c.alignment=ct()
    c.border=bot(False); c.number_format=fmt; c.font=fn(bold=True)
    for col in [3,4]:
        ws5.cell(r,col).fill=fl(bg); ws5.cell(r,col).border=bot(False)
    cell(ws5, r, 5, note, bg=bg, align="L", italic=True, fc=MID, border=bot(False))

gap(ws5, 9, NC5)

# Scenario comparison table
sub_lbl(ws5, 10, "Scenario Comparison", NC5)
col_hdrs(ws5, 11,
         ["Scenario","Month-6 Active","Month-6 Revenue","100K Met","Note"])

scen_rows = [
    ("Conservative", CONS_TOT, "VN + MY only — SG/PH off"),
    ("Base",         BASE_TOT, "VN + MY + PH (toggle). SG off."),
    ("Optimistic",   OPT_TOT,  "VN + MY + SG + PH — all on"),
]
for i, (sc_name, tot, note) in enumerate(scen_rows):
    r   = 12 + i
    alt = (i % 2 == 0)
    bg  = GRAY if alt else WHITE
    bold= (sc_name == "Base")
    cell(ws5, r, 1, sc_name, bg=bg, align="L", bold=bold, border=bot(False))
    for ci, (val, fmt) in enumerate([
        (f"={gm}!G{tot}",   "#,##0"),
        (f"={gm}!H{tot}+{gm}!I{tot}", '"$"#,##0'),
        (f'=IF({gm}!G{tot}>=100000,"Yes","No")', "@"),
    ], 2):
        c = ws5.cell(r, ci)
        c.value=val; c.fill=fl(bg); c.alignment=ct()
        c.border=bot(False); c.number_format=fmt
        c.font=fn(bold=bold)
    cell(ws5, r, 5, note, bg=bg, align="L", italic=True, fc=MID, border=bot(False))

gap(ws5, 15, NC5)
note_row(ws5, 16,
    "Philippines and Singapore toggles in Assumptions sheet (rows 28-29). "
    "Base case: Philippines = Y, Singapore = N.", NC5)


# ═════════════════════════════════════════════════════════════════════════════
# SAVE
# ═════════════════════════════════════════════════════════════════════════════
wb.save(OUT)
print(f"Saved: {OUT}")
