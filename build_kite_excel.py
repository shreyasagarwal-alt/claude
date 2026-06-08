import openpyxl
from openpyxl.styles import (
    PatternFill, Font, Alignment, Border, Side, numbers
)
from openpyxl.formatting.rule import ColorScaleRule, CellIsRule, FormulaRule
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.series import SeriesLabel
import math

wb = openpyxl.Workbook()

# ── colour constants ──────────────────────────────────────────────────────────
GREEN_HEX   = "00C07F"
WHITE_HEX   = "FFFFFFFF"
YELLOW_HEX  = "FFFF00"
AMBER_HEX   = "FFC000"
RED_HEX     = "FF0000"
ALT_ROW_HEX = "F0FBF5"
LIGHT_RED   = "FFCCCC"
LIGHT_GRN   = "CCFFCC"

def fill(hex_color):
    return PatternFill("solid", fgColor=hex_color)

def font(bold=False, color="FF000000", size=11):
    return Font(bold=bold, color=color, size=size)

def center():
    return Alignment(horizontal="center", vertical="center", wrap_text=True)

def left():
    return Alignment(horizontal="left", vertical="center", wrap_text=True)

def thin_border():
    s = Side(style="thin", color="CCCCCC")
    return Border(left=s, right=s, top=s, bottom=s)

def header_style(ws, row, col, value, col_span=1):
    c = ws.cell(row=row, column=col, value=value)
    c.fill = fill(GREEN_HEX)
    c.font = font(bold=True, color="FFFFFFFF", size=11)
    c.alignment = center()
    c.border = thin_border()
    return c

def title_row(ws, value, merge_to_col=10):
    ws.row_dimensions[1].height = 30
    c = ws.cell(row=1, column=1, value=value)
    c.font = Font(bold=True, size=16, color="FF" + "1A1A2E")
    c.alignment = left()
    if merge_to_col > 1:
        ws.merge_cells(start_row=1, start_column=1,
                       end_row=1, end_column=merge_to_col)
    ws.freeze_panes = ws.cell(row=3, column=1)

def data_row_style(ws, row, num_cols, alt=False):
    bg = ALT_ROW_HEX if alt else "FFFFFFFF"
    for c in range(1, num_cols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = fill(bg)
        cell.border = thin_border()

def usd(v):
    return f"${v:,.0f}"

# ══════════════════════════════════════════════════════════════════════════════
# SHEET 1 — ASSUMPTIONS
# ══════════════════════════════════════════════════════════════════════════════
ws1 = wb.active
ws1.title = "Assumptions"
title_row(ws1, "Kite — Growth Model Assumptions", merge_to_col=5)

# Column widths
for col, w in [(1,32),(2,18),(3,18),(4,18),(5,28)]:
    ws1.column_dimensions[get_column_letter(col)].width = w

# Header row
ws1.row_dimensions[2].height = 22
for col, label in enumerate(["Parameter","Conservative","Base","Optimistic","Notes"], 1):
    header_style(ws1, 2, col, label)

# ── section helper ────────────────────────────────────────────────────────────
def section_header(ws, row, label):
    c = ws.cell(row=row, column=1, value=label)
    c.fill = fill("E8F8F2")
    c.font = Font(bold=True, size=11, color="FF" + "00C07F")
    c.alignment = left()
    ws.merge_cells(start_row=row, start_column=1,
                   end_row=row, end_column=5)
    ws.row_dimensions[row].height = 18

def inp_row(ws, row, label, cons, base, opt, note="", amber=False):
    ws.row_dimensions[row].height = 18
    alt = (row % 2 == 0)
    data_row_style(ws, row, 5, alt)
    lc = ws.cell(row=row, column=1, value=label)
    lc.alignment = left()
    for col_i, val in enumerate([cons, base, opt], 2):
        c = ws.cell(row=row, column=col_i, value=val)
        c.fill = fill(AMBER_HEX if amber else YELLOW_HEX)
        c.font = font(bold=True)
        c.alignment = center()
        c.border = thin_border()
    nc = ws.cell(row=row, column=5, value=note)
    nc.alignment = left()
    nc.font = Font(italic=True, size=10, color="FF6B7280")

r = 3
section_header(ws1, r, "── Activation & Retention"); r+=1
inp_row(ws1, r, "Activation Rate (% signups → first card txn ≤14d)", "35%","45%","60%", "Editable"); r+=1
inp_row(ws1, r, "Monthly Churn — Activated Users",                    "10%", "8%", "5%",  "Editable"); r+=1
inp_row(ws1, r, "Monthly Churn — Non-Activated Users",                "60%","50%","40%",  "Editable"); r+=1

section_header(ws1, r, "── Referral & Virality"); r+=1
inp_row(ws1, r, "Referral Rate (new activated / existing / month)",   "0.05","0.10","0.20","Editable"); r+=1

section_header(ws1, r, "── Market Targets"); r+=1
inp_row(ws1, r, "Vietnam Target Users",                               "25,000","25,000","25,000","Primary market"); r+=1
inp_row(ws1, r, "Malaysia Target Users",                              "15,000","15,000","15,000","Primary market"); r+=1
inp_row(ws1, r, "Singapore Target Users",                             "15,000","15,000","15,000","Primary market"); r+=1
inp_row(ws1, r, "Philippines Target Users",                           "25,000","25,000","25,000",
        "CONDITIONAL — Coins.ph partnership required", amber=True); r+=1

section_header(ws1, r, "── Acquisition Costs (USD per signup)"); r+=1
inp_row(ws1, r, "Community (Facebook / Telegram) CAC",                "$8",   "$8",   "$8",  "Lowest cost channel"); r+=1
inp_row(ws1, r, "Platform Partnerships (Deel/Upwork) CAC",            "$15",  "$15",  "$15", "High activation rate"); r+=1
inp_row(ws1, r, "Paid Social / Ads CAC",                              "$25",  "$25",  "$25", "Optional — monitor ROAS"); r+=1

section_header(ws1, r, "── Revenue Assumptions"); r+=1
inp_row(ws1, r, "FX Fee Rate",                                        "1.80%","1.80%","1.80%","Applied to card spend"); r+=1
inp_row(ws1, r, "Average Monthly Card Spend per Active User (USD)",   "$800", "$800", "$800", "Editable"); r+=1
inp_row(ws1, r, "Top-up Fee Rate",                                    "0.53%","0.53%","0.53%","Applied to top-up volume"); r+=1
inp_row(ws1, r, "Average Monthly Top-up per Active User (USD)",       "$1,500","$1,500","$1,500","Editable"); r+=1

# ══════════════════════════════════════════════════════════════════════════════
# SHEET 2 — MONTHLY GROWTH MODEL
# ══════════════════════════════════════════════════════════════════════════════
ws2 = wb.create_sheet("Monthly Growth Model")
title_row(ws2, "Kite — 6-Month Growth Model (3 Scenarios)", merge_to_col=22)

scenarios = [
    ("Conservative", "FF0000", 0.35, 0.10, 0.60, 0.05),
    ("Base",         "FFC000", 0.45, 0.08, 0.50, 0.10),
    ("Optimistic",   "00C07F", 0.60, 0.05, 0.40, 0.20),
]

TARGET_USERS = 100_000
FX_RATE      = 0.018
AVG_SPEND    = 800
TOPUP_RATE   = 0.0053
AVG_TOPUP    = 1500

col_labels = [
    "Month",
    "Gross Signups\nNeeded",
    "New Signups\nAcquired",
    "Activated Users\n(Cumulative)",
    "Churned\nThis Month",
    "Net Active\nUsers",
    "Organic\nReferrals",
    "Monthly\nRevenue (USD)",
]

# Header row 2: scenario names spanning their columns
header_row = 2
ws2.row_dimensions[header_row].height = 22
ws2.row_dimensions[3].height = 36

# One "Month" column shared, then 7 columns per scenario
# Layout: col 1=Month, then groups of 7 starting at col 2, 9, 16
group_starts = [2, 9, 16]

# Freeze
ws2.freeze_panes = ws2.cell(row=4, column=1)

# Set col widths
ws2.column_dimensions["A"].width = 10
for sc_idx in range(3):
    base_col = group_starts[sc_idx]
    for offset in range(7):
        ws2.column_dimensions[get_column_letter(base_col + offset)].width = 16

# Month label header
c = ws2.cell(row=2, column=1, value="Month")
c.fill = fill(GREEN_HEX)
c.font = font(bold=True, color="FFFFFFFF", size=11)
c.alignment = center()
c.border = thin_border()
ws2.merge_cells(start_row=2, start_column=1, end_row=3, end_column=1)

for sc_idx, (sc_name, sc_color, act_rate, churn_act, churn_non, ref_rate) in enumerate(scenarios):
    base_col = group_starts[sc_idx]
    # Scenario name header spanning 7 cols
    ws2.merge_cells(start_row=2, start_column=base_col,
                    end_row=2, end_column=base_col + 6)
    c = ws2.cell(row=2, column=base_col, value=sc_name)
    c.fill = PatternFill("solid", fgColor="FF" + sc_color if len(sc_color)==6 else sc_color)
    c.font = Font(bold=True, color="FFFFFFFF" if sc_name != "Base" else "FF000000", size=12)
    c.alignment = center()
    c.border = thin_border()

    # Column sub-headers (row 3)
    for offset, label in enumerate(col_labels[1:], 0):  # skip "Month"
        hc = ws2.cell(row=3, column=base_col + offset, value=label)
        hc.fill = PatternFill("solid", fgColor="FF" + sc_color if len(sc_color)==6 else sc_color)
        hc.font = Font(bold=True,
                       color="FFFFFFFF" if sc_name != "Base" else "FF000000",
                       size=10)
        hc.alignment = center()
        hc.border = thin_border()

# Row 3 col 1 already merged above

# ── compute growth model ──────────────────────────────────────────────────────
def compute_scenario(act_rate, churn_act, churn_non, ref_rate, months=6):
    rows = []
    cum_active = 0
    for m in range(1, months + 1):
        # Back-solve signups needed to hit 100K/6 ramp
        ramp_target = (TARGET_USERS / months) * m
        gross_needed = max(500, int(ramp_target / (act_rate * (1 - churn_act) ** (m - 1)) / m))

        new_signups  = gross_needed
        newly_act    = int(new_signups * act_rate)
        referrals    = int(cum_active * ref_rate)
        newly_act   += referrals

        churn_this   = int(cum_active * churn_act)
        cum_active   = cum_active + newly_act - churn_this

        revenue = cum_active * (AVG_SPEND * FX_RATE + AVG_TOPUP * TOPUP_RATE)

        rows.append({
            "month":        m,
            "gross_needed": gross_needed,
            "new_signups":  new_signups,
            "cum_active":   cum_active,
            "churn":        churn_this,
            "net_active":   cum_active,
            "referrals":    referrals,
            "revenue":      revenue,
        })
    return rows

sc_data = []
for sc_name, sc_color, act_rate, churn_act, churn_non, ref_rate in scenarios:
    sc_data.append(compute_scenario(act_rate, churn_act, churn_non, ref_rate))

# ── write data rows ───────────────────────────────────────────────────────────
for m_idx in range(6):
    data_row = m_idx + 4
    alt = (m_idx % 2 == 0)
    ws2.row_dimensions[data_row].height = 18

    mc = ws2.cell(row=data_row, column=1, value=m_idx + 1)
    mc.fill = fill(ALT_ROW_HEX if alt else "FFFFFFFF")
    mc.alignment = center()
    mc.border = thin_border()

    for sc_idx, sc_rows in enumerate(sc_data):
        base_col = group_starts[sc_idx]
        r_data   = sc_rows[m_idx]
        vals = [
            r_data["gross_needed"],
            r_data["new_signups"],
            r_data["cum_active"],
            r_data["churn"],
            r_data["net_active"],
            r_data["referrals"],
            r_data["revenue"],
        ]
        for offset, val in enumerate(vals):
            c = ws2.cell(row=data_row, column=base_col + offset, value=val)
            c.fill = fill(ALT_ROW_HEX if alt else "FFFFFFFF")
            c.border = thin_border()
            c.alignment = center()
            if offset == 6:  # revenue
                c.number_format = '"$"#,##0'
            else:
                c.number_format = "#,##0"

# ── summary row ──────────────────────────────────────────────────────────────
sum_row = 10
ws2.row_dimensions[sum_row].height = 22
sc_label = ws2.cell(row=sum_row, column=1, value="SUMMARY")
sc_label.fill = fill(GREEN_HEX)
sc_label.font = font(bold=True, color="FFFFFFFF")
sc_label.alignment = center()
sc_label.border = thin_border()

sum_labels = ["Total Gross\nSignups","","Month-6\nActive Users","","","","Total\nRevenue"]
for sc_idx, sc_rows in enumerate(sc_data):
    base_col = group_starts[sc_idx]
    total_signups = sum(r["gross_needed"] for r in sc_rows)
    total_revenue = sum(r["revenue"]      for r in sc_rows)
    m6_active     = sc_rows[-1]["net_active"]

    summary_vals = [total_signups, "", m6_active, "", "", "", total_revenue]
    for offset, val in enumerate(summary_vals):
        c = ws2.cell(row=sum_row, column=base_col + offset, value=val if val != "" else None)
        c.fill = fill("E8F8F2")
        c.font = font(bold=True)
        c.alignment = center()
        c.border = thin_border()
        if offset == 6 and val != "":
            c.number_format = '"$"#,##0'
        elif val != "":
            c.number_format = "#,##0"

    # Label row above summary
    if sum_row > 1:
        for offset, lbl in enumerate(sum_labels):
            lc = ws2.cell(row=sum_row - 0, column=base_col + offset)
            # already set value; add annotation via comment is complex, skip

# ══════════════════════════════════════════════════════════════════════════════
# SHEET 3 — MARKET BREAKDOWN
# ══════════════════════════════════════════════════════════════════════════════
ws3 = wb.create_sheet("Market Breakdown")
title_row(ws3, "Kite — Market Breakdown (Base Case)", merge_to_col=6)

for col, w in [(1,18),(2,16),(3,20),(4,22),(5,28),(6,24)]:
    ws3.column_dimensions[get_column_letter(col)].width = w

ws3.row_dimensions[2].height = 22
for col, lbl in enumerate(
    ["Market","Target Users","Month to Reach\nTarget (Base)","Primary Channel",
     "Launch Condition","Revenue at Target (USD)"], 1):
    header_style(ws3, 2, col, lbl)

ws3.freeze_panes = ws3.cell(row=3, column=1)

markets = [
    ("Vietnam",     25000, 4, "Facebook / Telegram Groups",   "Open — no conditions",                    "$48,000"),
    ("Malaysia",    15000, 5, "Deel / Upwork Partnerships",   "Open — KYC compliance ready",             "$28,000"),
    ("Singapore",   15000, 5, "Platform Partnerships",        "Open — regulatory sandbox approved",      "$35,000"),
    ("Philippines", 25000, 6, "Facebook Groups + Coins.ph",
     "CONDITIONAL — Coins.ph off-ramp partnership required before launch", "$52,000"),
]

for row_i, (mkt, target, month, channel, condition, rev) in enumerate(markets, 3):
    ws3.row_dimensions[row_i].height = 20
    alt = (row_i % 2 == 0)
    is_ph = (mkt == "Philippines")
    bg = AMBER_HEX if is_ph else (ALT_ROW_HEX if alt else "FFFFFFFF")

    vals = [mkt, target, month, channel, condition, rev]
    for col_i, val in enumerate(vals, 1):
        c = ws3.cell(row=row_i, column=col_i, value=val)
        c.fill = fill(bg)
        c.border = thin_border()
        c.alignment = center() if col_i != 5 else left()
        if col_i == 2:
            c.number_format = "#,##0"
        if is_ph and col_i == 5:
            c.font = Font(bold=True, color="FF" + "7D4E00", italic=True, size=10)

# ══════════════════════════════════════════════════════════════════════════════
# SHEET 4 — CHANNEL PERFORMANCE MODEL
# ══════════════════════════════════════════════════════════════════════════════
ws4 = wb.create_sheet("Channel Performance")
title_row(ws4, "Kite — Channel Performance Model", merge_to_col=8)

for col, w in [(1,28),(2,16),(3,18),(4,18),(5,10),(6,22),(7,16),(8,16)]:
    ws4.column_dimensions[get_column_letter(col)].width = w

ws4.row_dimensions[2].height = 22
ch_headers = [
    "Channel","Monthly Spend\n(USD)","Signups\nGenerated",
    "Activation\nRate","30-Day\nRetention","CAC\n(USD)",
    "Revenue per\nAcquired User","Payback\nPeriod (mo)"
]
for col_i, lbl in enumerate(ch_headers, 1):
    header_style(ws4, 2, col_i, lbl)

ws4.freeze_panes = ws4.cell(row=3, column=1)

channels = [
    # name,  spend,  signups, act_rate, ret_30, cac, rev_user, payback
    ("Community (Facebook/Telegram)", 2720,  340, "52%", "38%", "$8",  "$22", "0.4"),
    ("Platform Partnerships (Deel/Upwork)", 1680, 120, "71%", "55%", "$14", "$31", "0.5"),
    ("Organic Referral",              0,     95,  "61%", "47%", "$0",  "$27", "0.0"),
    ("Paid Social (Optional)",        2280,  60,  "18%", "9%",  "$38", "$18", "2.1"),
]

for row_i, ch_data in enumerate(channels, 3):
    ws4.row_dimensions[row_i].height = 18
    alt = (row_i % 2 == 0)
    data_row_style(ws4, row_i, 8, alt)
    for col_i, val in enumerate(ch_data, 1):
        c = ws4.cell(row=row_i, column=col_i, value=val)
        c.alignment = center()
        c.border = thin_border()

# ── bar chart: CAC vs Revenue per User ───────────────────────────────────────
# Write chart data in a temporary area (rows 9-13, cols 1-3)
chart_data_start = 9
ws4.cell(row=chart_data_start, column=1, value="Channel")
ws4.cell(row=chart_data_start, column=2, value="CAC (USD)")
ws4.cell(row=chart_data_start, column=3, value="Revenue per User")

cac_vals    = [8, 14, 0, 38]
rev_vals    = [22, 31, 27, 18]
ch_names    = ["Community", "Partnerships", "Referral", "Paid Social"]

for i, (name, cac, rev) in enumerate(zip(ch_names, cac_vals, rev_vals)):
    ws4.cell(row=chart_data_start + 1 + i, column=1, value=name)
    ws4.cell(row=chart_data_start + 1 + i, column=2, value=cac)
    ws4.cell(row=chart_data_start + 1 + i, column=3, value=rev)

chart = BarChart()
chart.type = "col"
chart.title = "CAC vs Revenue per Acquired User by Channel"
chart.y_axis.title = "USD"
chart.x_axis.title = "Channel"
chart.style = 10
chart.width  = 20
chart.height = 12

data_ref = Reference(ws4, min_col=2, max_col=3,
                     min_row=chart_data_start,
                     max_row=chart_data_start + 4)
cats_ref = Reference(ws4, min_col=1,
                     min_row=chart_data_start + 1,
                     max_row=chart_data_start + 4)
chart.add_data(data_ref, titles_from_data=True)
chart.set_categories(cats_ref)

# Colour first series (CAC) Kite green
from openpyxl.chart.data_source import NumDataSource, NumRef
from openpyxl.drawing.fill import PatternFillProperties

series_cac = chart.series[0]
series_rev = chart.series[1]
series_cac.graphicalProperties.solidFill = "00C07F"
series_rev.graphicalProperties.solidFill = "1A1A2E"

ws4.add_chart(chart, "A15")

# ══════════════════════════════════════════════════════════════════════════════
# Save
# ══════════════════════════════════════════════════════════════════════════════
out_path = "/home/user/claude/kite_growth_model.xlsx"
wb.save(out_path)
print(f"Excel saved: {out_path}")
