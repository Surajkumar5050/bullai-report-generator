from io import BytesIO

from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, FrameBreak, NextPageTemplate,
    Table, TableStyle, Paragraph, Spacer,
    Image, PageBreak, HRFlowable,
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.lib.colors import HexColor, Color

PAGE_W, PAGE_H = A4
LM = RM = 12
UW      = PAGE_W - LM - RM
LEFT_W  = 190
GAP_W   = 6
RIGHT_W = UW - LEFT_W - GAP_W

HDR_H  = 72
MINI_H = 26
ACCENT = 3
FTR_H  = 18

P1_CH  = PAGE_H - HDR_H - ACCENT - 4 - FTR_H
P23_CH = PAGE_H - MINI_H - ACCENT - 4 - FTR_H

NAVY       = HexColor("#1B3A6B")
NAVY_MID   = HexColor("#2D5A9E")
NAVY_LIGHT = HexColor("#EEF2F8")
PALE_ROW   = HexColor("#F4F7FB")
ORANGE_ACC = HexColor("#F97316")
AMBER      = HexColor("#D97706")
BUY_GREEN  = HexColor("#15803D")
SELL_RED   = HexColor("#B91C1C")
HOLD_AMBER = HexColor("#B45309")
DARK_TEXT  = HexColor("#111827")
MID_TEXT   = HexColor("#374151")
MUTED      = HexColor("#6B7280")
BORDER     = HexColor("#D1D5DB")
LIGHT_BG   = HexColor("#F9FAFB")
WHITE      = colors.white


def sv(val, default="N/A") -> str:
    if val is None or val == "" or (isinstance(val, str) and val.lower() in ("null", "none", "")):
        return default
    return str(val)


def sf(val, dec=1, default="N/A") -> str:
    if val is None or val == "":
        return default
    if isinstance(val, str) and val.lower() in ("null", "none", "n/a", ""):
        return default
    try:
        return f"{float(str(val).replace(',', '')):,.{dec}f}"
    except Exception:
        return str(val)


def rating_color(r) -> Color:
    s = str(r or "").upper()
    if "BUY"    in s: return BUY_GREEN
    if "SELL"   in s: return SELL_RED
    if "REDUCE" in s: return SELL_RED
    return HOLD_AMBER


def PS(name, font="Helvetica", size=7, color=DARK_TEXT,
       align=TA_LEFT, bold=False, leading=None,
       sb=0, sa=0, lw=0, ls=0, lc=None) -> ParagraphStyle:
    return ParagraphStyle(
        name,
        fontName="Helvetica-Bold" if bold else font,
        fontSize=size, textColor=color,
        alignment=align,
        leading=leading or max(size * 1.28, size + 1.5),
        spaceBefore=sb, spaceAfter=sa,
        borderWidth=lw, borderColor=lc or BORDER, borderPadding=ls,
    )


HDR_CO   = PS("HDR_CO",  size=7,   color=HexColor("#93C5FD"), align=TA_LEFT)
SEC_HDR  = PS("SEC_HDR", size=7.5, color=WHITE, bold=True)
HEADLINE = PS("HEADLINE", size=9.5, color=NAVY, bold=True, leading=12.5)
BODY     = PS("BODY",    size=7.2, color=MID_TEXT, align=TA_JUSTIFY, leading=10)
BULLET   = PS("BULLET",  size=7.2, color=MID_TEXT, align=TA_LEFT, leading=10, sa=1)
OUTLOOK_H = PS("OLH",   size=8,   color=NAVY, bold=True, sb=3)
SMALL    = PS("SMALL",   size=6,   color=MUTED)
DISC     = PS("DISC",    size=5.5, color=MUTED, align=TA_JUSTIFY, leading=7)
P2H      = PS("P2H",     size=9,   color=NAVY, bold=True, sb=0, sa=4)
P3H      = PS("P3H",     size=8,   color=NAVY, bold=True, sb=4, sa=2)
TBL_HDR  = PS("THDR",   size=6.5, color=WHITE, bold=True)
TBL_CELL = PS("TCELL",  size=6.5, color=MID_TEXT)
TBL_LABL = PS("TLABL",  size=6.5, color=MID_TEXT, bold=False)


def _para(text, bold=False, align=TA_LEFT, color=MID_TEXT, size=6.5) -> Paragraph:
    s = ParagraphStyle(
        "auto", fontName="Helvetica-Bold" if bold else "Helvetica",
        fontSize=size, textColor=color,
        alignment=align, leading=max(size * 1.28, size + 1.5),
    )
    return Paragraph(sv(text), s)


def make_table(rows, col_w, hdr_rows=1, alt=True,
               hdr_bg=NAVY, hdr_fg=WHITE, fs=6.5,
               right_from=1, bold_col0=False) -> Table:
    def cell(txt, is_hdr, col):
        align = TA_RIGHT if col >= right_from else TA_LEFT
        fg    = hdr_fg if is_hdr else MID_TEXT
        bold  = is_hdr or (bold_col0 and col == 0 and not is_hdr)
        return _para(sv(txt), bold=bold, align=align, color=fg, size=fs)

    styled = [
        [cell(c, ri < hdr_rows, ci) for ci, c in enumerate(row)]
        for ri, row in enumerate(rows)
    ]
    t = Table(styled, colWidths=col_w, repeatRows=hdr_rows)
    cmds = [
        ("TOPPADDING",    (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("LEFTPADDING",   (0, 0), (-1, -1), 4),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 4),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("BACKGROUND",    (0, 0), (-1, hdr_rows - 1), hdr_bg),
        ("BOX",           (0, 0), (-1, -1), 0.4, BORDER),
        ("INNERGRID",     (0, 0), (-1, -1), 0.3, BORDER),
    ]
    if alt:
        for i in range(hdr_rows, len(rows)):
            if (i - hdr_rows) % 2 == 1:
                cmds.append(("BACKGROUND", (0, i), (-1, i), PALE_ROW))
    t.setStyle(TableStyle(cmds))
    return t


def section_banner(text: str, width: float) -> Table:
    t = Table([[_para(text, bold=True, color=WHITE, size=7)]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), NAVY),
        ("TOPPADDING",    (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING",   (0, 0), (-1, -1), 5),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 5),
    ]))
    return t


def col_wrap(items, width: float) -> Table:
    rows = [[Spacer(1, item) if isinstance(item, (int, float)) else item] for item in items]
    t = Table(rows, colWidths=[width])
    t.setStyle(TableStyle([
        ("LEFTPADDING",   (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 0),
        ("TOPPADDING",    (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def _draw_header_footer(canvas, doc, data: dict, is_page1: bool):
    canvas.saveState()
    w, h = PAGE_W, PAGE_H

    if is_page1:
        canvas.setFillColor(NAVY)
        canvas.rect(0, h - HDR_H, w, HDR_H, fill=1, stroke=0)

        canvas.setFillColor(ORANGE_ACC)
        canvas.rect(0, h - HDR_H - ACCENT, w, ACCENT, fill=1, stroke=0)

        canvas.setFillColor(HexColor("#93C5FD"))
        canvas.setFont("Helvetica", 6.5)
        canvas.drawString(LM, h - 16, "Retail Equity Research")

        canvas.setFillColor(WHITE)
        canvas.setFont("Helvetica-Bold", 15)
        canvas.drawString(LM, h - 35, sv(data.get("company_name"), "Company Name"))

        canvas.setFillColor(HexColor("#93C5FD"))
        canvas.setFont("Helvetica", 7.5)
        canvas.drawString(LM, h - 50, f"Sector: {sv(data.get('sector'), 'N/A')}")

        qtr = sv(data.get("quarter"), "")
        if qtr and qtr != "N/A":
            tag_w = canvas.stringWidth(qtr, "Helvetica-Bold", 7) + 12
            tx, ty = LM, h - 66
            canvas.setFillColor(HexColor("#1E3A5F"))
            canvas.roundRect(tx, ty, tag_w, 12, 3, fill=1, stroke=0)
            canvas.setFillColor(HexColor("#93C5FD"))
            canvas.setFont("Helvetica-Bold", 7)
            canvas.drawString(tx + 6, ty + 3, qtr)

        rating = sv(data.get("rating"), "HOLD")
        rc     = rating_color(data.get("rating"))
        bw, bh = 60, 24
        bx = w - RM - bw
        by = h - HDR_H / 2 - bh / 2
        canvas.setFillColor(rc)
        canvas.roundRect(bx, by, bw, bh, 5, fill=1, stroke=0)
        canvas.setFillColor(WHITE)
        canvas.setFont("Helvetica-Bold", 12)
        canvas.drawCentredString(bx + bw / 2, by + 7, rating)

        canvas.setFillColor(HexColor("#93C5FD"))
        canvas.setFont("Helvetica", 7)
        canvas.drawRightString(w - RM, h - 15, sv(data.get("report_date"), ""))

    else:
        canvas.setFillColor(NAVY)
        canvas.rect(0, h - MINI_H, w, MINI_H, fill=1, stroke=0)
        canvas.setFillColor(ORANGE_ACC)
        canvas.rect(0, h - MINI_H - ACCENT, w, ACCENT, fill=1, stroke=0)

        canvas.setFillColor(WHITE)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawString(LM, h - 17, sv(data.get("company_name"), ""))

        qtr = sv(data.get("quarter"), "")
        if qtr and qtr != "N/A":
            canvas.setFillColor(HexColor("#93C5FD"))
            canvas.setFont("Helvetica", 7)
            canvas.drawString(LM + 180, h - 17, qtr)

        canvas.setFillColor(HexColor("#93C5FD"))
        canvas.setFont("Helvetica", 7)
        canvas.drawRightString(w - RM, h - 17, "Retail Equity Research")

    canvas.setStrokeColor(HexColor("#E5E7EB"))
    canvas.setLineWidth(0.5)
    canvas.line(LM, FTR_H, w - RM, FTR_H)

    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 6)
    canvas.drawString(LM, FTR_H - 9, "For private circulation only. Not investment advice.")
    canvas.drawCentredString(w / 2, FTR_H - 9, f"Page {doc.page}")
    canvas.drawRightString(w - RM, FTR_H - 9, "www.bullai.in")

    canvas.restoreState()


def _build_sidebar(data: dict) -> list:
    items = []
    lw1 = 114
    lw2 = LEFT_W - lw1

    items.append(section_banner("KEY CHANGES", LEFT_W))
    kc = make_table(
        [["Target", "Rating", "Earnings"],
         [sv(data.get("target_price"), "-"), sv(data.get("rating"), "-"), "Updated"]],
        [lw1 - 10, 42, LEFT_W - lw1 - 32],
        hdr_bg=HexColor("#E8EDF5"), hdr_fg=MUTED, fs=6.5, right_from=0
    )
    items.append(kc)
    items.append(Spacer(1, 4))

    meta = [
        ["Stock Type",  sv(data.get("stock_type"))],
        ["Bloomberg",   sv(data.get("bloomberg_code"))],
        ["NSE Code",    sv(data.get("nse_code"))],
        ["BSE Code",    sv(data.get("bse_code"))],
        ["Time Frame",  "12 Months"],
    ]
    items.append(make_table(meta, [lw1, lw2], hdr_rows=0, fs=6.5))
    items.append(Spacer(1, 4))

    tgt, cmp_, ret_ = sv(data.get("target_price")), sv(data.get("cmp")), sv(data.get("expected_return"))
    px_data = [
        [_para("Target", size=6.5, color=MUTED),
         _para(f"Rs. {tgt}" if tgt != "N/A" else "N/A", bold=True, align=TA_RIGHT, color=NAVY, size=8)],
        [_para("CMP",    size=6.5, color=MUTED),
         _para(f"Rs. {cmp_}" if cmp_ != "N/A" else "N/A", bold=True, align=TA_RIGHT, color=DARK_TEXT, size=8)],
        [_para("Return", size=6.5, color=MUTED),
         _para(ret_, bold=True, align=TA_RIGHT, color=BUY_GREEN, size=8)],
    ]
    px_t = Table(px_data, colWidths=[lw1, lw2])
    px_t.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), HexColor("#EEF2F8")),
        ("TOPPADDING",    (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING",   (0, 0), (-1, -1), 5),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 5),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("BOX",           (0, 0), (-1, -1), 0.5, BORDER),
        ("INNERGRID",     (0, 0), (-1, -1), 0.3, BORDER),
    ]))
    items.append(px_t)
    items.append(Spacer(1, 4))

    items.append(section_banner("COMPANY DATA", LEFT_W))
    cd = [
        ["Market Cap (Rs.cr)",    sv(data.get("market_cap"))],
        ["52W High – Low (Rs.)",  sv(data.get("week_52_hl"))],
        ["Enterprise Value (cr)", sv(data.get("enterprise_value"))],
        ["Outstanding Shares",    sv(data.get("outstanding_shares"))],
        ["Free Float (%)",        sv(data.get("free_float_pct"))],
        ["Dividend Yield (%)",    sv(data.get("dividend_yield"))],
        ["6m Avg Volume",         sv(data.get("avg_volume_6m"))],
        ["Beta",                  sv(data.get("beta"))],
        ["Face Value (Rs.)",      sv(data.get("face_value"))],
    ]
    items.append(make_table(cd, [lw1, lw2], hdr_rows=0, fs=6.5))
    items.append(Spacer(1, 4))

    items.append(section_banner("SHAREHOLDING (%)", LEFT_W))
    sh   = data.get("shareholding") or {}
    qtrs = (sh.get("quarters") or [])[:3]
    _pad = lambda lst: [(lst or [None] * 3)[i] if i < len(lst or []) else None for i in range(3)]
    qw   = (LEFT_W - 68) / 3

    sh_hdr = [""] + [sv(q, "-") for q in qtrs]
    while len(sh_hdr) < 4:
        sh_hdr.append("-")

    def sh_row(lbl, key):
        return [lbl] + [sf(v) for v in _pad(sh.get(key))]

    sh_rows = [
        sh_hdr,
        sh_row("Promoters",  "promoters"),
        sh_row("FIIs",       "fii"),
        sh_row("MF/Inst.",   "mf_institutions"),
        sh_row("Public",     "public_others"),
        ["Pledge", sv(sh.get("pledge"), "Nil"), "", ""],
    ]
    items.append(make_table(sh_rows, [68, qw, qw, qw], fs=6))
    items.append(Spacer(1, 4))

    items.append(section_banner("PRICE PERFORMANCE", LEFT_W))
    pp      = data.get("price_perf") or {}
    periods = (pp.get("periods") or ["3M", "6M", "1Y"])[:3]
    _pp     = lambda k: _pad(pp.get(k))
    pw      = (LEFT_W - 60) / 3

    pp_hdr = [""] + [sv(p, "-") for p in periods]
    while len(pp_hdr) < 4:
        pp_hdr.append("-")

    def pp_row(lbl, key):
        return [lbl] + [f"{sf(v)}%" if v is not None else "N/A" for v in _pp(key)]

    pp_rows = [
        pp_hdr,
        pp_row("Abs. Return", "abs_return"),
        pp_row("Sensex",      "sensex"),
        pp_row("Rel. Return", "rel_return"),
    ]
    items.append(make_table(pp_rows, [60, pw, pw, pw], fs=6))
    return items


def _build_main(data: dict) -> list:
    items = []

    headline = sv(data.get("headline"), f"{sv(data.get('company_name'))} — Q Result Update")
    items.append(Paragraph(headline, HEADLINE))
    items.append(Spacer(1, 4))

    desc = sv(data.get("company_desc"), "The company operates across diversified business segments.")
    items.append(Paragraph(desc, BODY))
    items.append(Spacer(1, 6))

    for h in (data.get("highlights") or [])[:6]:
        items.append(Paragraph(f"\u2022\u2002{sv(h)}", BULLET))

    items.append(Spacer(1, 6))
    items.append(Paragraph("Outlook & Valuation", OUTLOOK_H))
    items.append(HRFlowable(width=RIGHT_W, thickness=0.5, color=NAVY, spaceAfter=3))

    outlook = sv(data.get("outlook"), "We maintain our rating with a revised target price.")
    for para in outlook.split("\n"):
        p = para.strip()
        if p:
            items.append(Paragraph(p, BODY))
            items.append(Spacer(1, 3))

    items.append(Spacer(1, 6))

    s   = data.get("summary") or {}
    yrs = s.get("years", ["FY25A", "FY26E", "FY27E"])
    cw3 = (RIGHT_W - 110) / 3

    def srow(label, field):
        vals = s.get(field) or [None, None, None]
        return [label] + [sf(v) for v in (vals + [None] * 3)[:3]]

    is_bank = any(k in str(data).lower() for k in ["nii", "nim", "casa", "npa", "advances", "deposits", "net interest"])
    s_label1 = "NII / Total Income" if is_bank else "Sales"
    s_label2 = "PPOP / Op. Profit"  if is_bank else "EBITDA"
    s_label3 = "NIM (%)"            if is_bank else "EBITDA Mgn (%)"

    s_hdr = ["Y.E March (Rs.cr)"] + [sv(y) for y in (yrs + ["-", "-"])[:3]]
    sum_rows = [
        s_hdr,
        srow(s_label1,         "sales"),
        srow("Growth (%)",     "sales_growth"),
        srow(s_label2,         "ebitda"),
        srow(s_label3,         "ebitda_pct"),
        srow("PAT Adjusted",   "pat"),
        srow("Growth (%)",     "pat_growth"),
        srow("Adj. EPS (Rs.)", "eps"),
        srow("P/E (x)",        "pe"),
        srow("P/B (x)",        "pb"),
        srow("EV/EBITDA (x)",  "ev_ebitda"),
        srow("ROE (%)",        "roe"),
        srow("D/E (x)",        "de"),
    ]
    items.append(make_table(sum_rows, [110, cw3, cw3, cw3], fs=6.5))
    items.append(Spacer(1, 5))

    q      = data.get("quarterly") or {}
    q_curr = sv(q.get("curr_q"),  "Q_Curr")
    q_py   = sv(q.get("prev_yq"), "Q_PY")
    q_seq  = sv(q.get("seq_q"),   "Q_Prev")
    qcw    = (RIGHT_W - 70) / 5

    def qrow(label, field):
        vals = q.get(field) or [None, None, None]
        vs   = (vals + [None] * 3)[:3]

        def pct(a, b):
            try:
                a, b = float(str(a).replace(",", "")), float(str(b).replace(",", ""))
                return f"{((a - b) / abs(b) * 100):+.1f}%"
            except Exception:
                return "N/A"

        return [label, sf(vs[0]), sf(vs[1]), pct(vs[0], vs[1]), sf(vs[2]), pct(vs[0], vs[2])]

    q_hdr  = ["Rs.cr", q_curr, q_py, "YoY (%)", q_seq, "QoQ (%)"]
    q_lbl1 = "NII / Income" if is_bank else "Sales"
    q_lbl2 = "PPOP"         if is_bank else "EBITDA"
    q_lbl3 = "NIM (%)"      if is_bank else "Margin (%)"
    q_rows = [
        q_hdr,
        qrow(q_lbl1,       "sales"),
        qrow(q_lbl2,       "ebitda"),
        qrow(q_lbl3,       "ebitda_pct"),
        qrow("EBIT",       "ebit"),
        qrow("PBT",        "pbt"),
        qrow("Rep. PAT",   "rep_pat"),
        qrow("Adj. PAT",   "adj_pat"),
        qrow("Adj. EPS",   "adj_eps"),
    ]
    items.append(Paragraph("Quarterly Financials (Consolidated)",
                            PS("qh", size=7.5, color=NAVY, bold=True, sb=0, sa=2)))
    items.append(make_table(q_rows, [70, qcw, qcw, qcw, qcw, qcw], fs=6.5))
    return items


def _build_page2(data: dict, charts: dict) -> list:
    items = []

    items.append(Paragraph("Key Highlights", P2H))
    items.append(HRFlowable(width=UW, thickness=0.5, color=NAVY, spaceAfter=4))

    ext = data.get("ext_highlights") or data.get("highlights") or []
    for h in ext[:8]:
        items.append(Paragraph(f"\u2022\u2002{sv(h)}", BULLET))

    items.append(Spacer(1, 10))

    cw = (UW - 8) / 2
    ch = cw * 0.64

    def _chart_img(key):
        png = charts.get(key)
        if not png:
            return Spacer(cw, ch)
        img = Image(BytesIO(png))
        img.drawWidth  = cw
        img.drawHeight = ch
        return img

    grid = Table(
        [[_chart_img("revenue"), _chart_img("ebitda")],
         [_chart_img("pat"),     _chart_img("segment")]],
        colWidths=[cw, cw],
    )
    grid.setStyle(TableStyle([
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING",   (0, 0), (-1, -1), 4),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 4),
        ("TOPPADDING",    (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("BOX",           (0, 0), (-1, -1), 0.5, BORDER),
        ("INNERGRID",     (0, 0), (-1, -1), 0.5, BORDER),
        ("BACKGROUND",    (0, 0), (-1, -1), LIGHT_BG),
    ]))
    items.append(grid)
    items.append(Spacer(1, 12))

    items.append(Paragraph("Change in Estimates", P2H))
    items.append(HRFlowable(width=UW, thickness=0.5, color=NAVY, spaceAfter=4))

    s   = data.get("summary") or {}
    yrs = s.get("years", ["FY25A", "FY26E", "FY27E"])

    def cie_row(label, key):
        vals = s.get(key) or [None] * 3
        row  = [label]
        for i in range(min(3, len(vals))):
            row.append(sf(vals[i]))
        while len(row) < 4:
            row.append("N/A")
        return row

    yr_hdr  = ["Year / Rs.cr"] + [sv(y) for y in (yrs + ["-", "-"])[:3]]
    cw3e    = (UW - 120) / 3
    ce_rows = [
        yr_hdr,
        cie_row("Revenue",  "sales"),
        cie_row("EBITDA",   "ebitda"),
        cie_row("Mgn (%)",  "ebitda_pct"),
        cie_row("Adj. PAT", "pat"),
        cie_row("EPS",      "eps"),
    ]
    items.append(make_table(ce_rows, [120, cw3e, cw3e, cw3e], fs=6.5))
    return items


def _build_page3(data: dict) -> list:
    items = []

    def r5(label, src, field):
        vals = src.get(field) or [None] * 5
        return [label] + [sf(v) for v in (vals + [None] * 5)[:5]]

    pnl = data.get("pnl") or {}
    bs  = data.get("balance_sheet") or {}
    cf  = data.get("cashflow") or {}
    rat = data.get("ratios") or {}

    yrs5 = pnl.get("years", ["FY23A", "FY24A", "FY25A", "FY26E", "FY27E"])
    hdr5 = ["Y.E March (Rs.cr)"] + [sv(y) for y in (yrs5 + ["-"] * 5)[:5]]
    cw5  = (UW - 120) / 5

    items.append(Paragraph("Profit & Loss Account", P3H))
    pnl_rows = [
        hdr5,
        r5("Sales",          pnl, "sales"),
        r5("EBITDA",         pnl, "ebitda"),
        r5("Depreciation",   pnl, "depreciation"),
        r5("EBIT",           pnl, "ebit"),
        r5("Interest",       pnl, "interest"),
        r5("Other Income",   pnl, "other_income"),
        r5("PBT",            pnl, "pbt"),
        r5("Tax",            pnl, "tax"),
        r5("Reported PAT",   pnl, "rep_pat"),
        r5("Adj. PAT",       pnl, "adj_pat"),
        r5("Adj. EPS (Rs.)", pnl, "adj_eps"),
    ]
    items.append(make_table(pnl_rows, [120] + [cw5] * 5, fs=6.5))
    items.append(Spacer(1, 8))

    items.append(Paragraph("Balance Sheet", P3H))
    bs_hdr  = ["Rs.cr"] + [sv(y) for y in ((bs.get("years") or yrs5) + ["-"] * 5)[:5]]
    bs_rows = [
        bs_hdr,
        r5("Cash & Equivalents",  bs, "cash"),
        r5("Receivables",         bs, "receivables"),
        r5("Inventories",         bs, "inventories"),
        r5("Investments",         bs, "investments"),
        r5("Net Fixed Assets",    bs, "net_fixed_assets"),
        r5("Total Assets",        bs, "total_assets"),
        r5("Current Liabilities", bs, "current_liab"),
        r5("Debt Funds",          bs, "debt"),
        r5("Equity Capital",      bs, "equity_capital"),
        r5("Reserves & Surplus",  bs, "reserves"),
        r5("Shareholder Funds",   bs, "shareholder_funds"),
    ]
    items.append(make_table(bs_rows, [120] + [cw5] * 5, fs=6.5))
    items.append(Spacer(1, 8))

    items.append(Paragraph("Cashflow Statement", P3H))
    cf_hdr  = ["Rs.cr"] + [sv(y) for y in ((cf.get("years") or yrs5) + ["-"] * 5)[:5]]
    cf_rows = [
        cf_hdr,
        r5("Operating CF", cf, "operating"),
        r5("Investing CF", cf, "investing"),
        r5("Financing CF", cf, "financing"),
        r5("Closing Cash", cf, "closing_cash"),
    ]
    items.append(make_table(cf_rows, [120] + [cw5] * 5, fs=6.5))
    items.append(Spacer(1, 8))

    items.append(Paragraph("Key Ratios", P3H))
    rt_hdr  = ["Ratios"] + [sv(y) for y in ((rat.get("years") or yrs5) + ["-"] * 5)[:5]]
    rt_rows = [
        rt_hdr,
        r5("EBITDA Margin (%)",     rat, "ebitda_pct"),
        r5("Net Profit Margin (%)", rat, "net_profit_pct"),
        r5("ROE (%)",               rat, "roe"),
        r5("ROCE (%)",              rat, "roce"),
        r5("EV/Sales (x)",          rat, "ev_sales"),
        r5("EV/EBITDA (x)",         rat, "ev_ebitda"),
        r5("P/E (x)",               rat, "pe"),
        r5("P/BV (x)",              rat, "pbv"),
    ]
    items.append(make_table(rt_rows, [120] + [cw5] * 5, fs=6.5))
    items.append(Spacer(1, 10))

    items.append(HRFlowable(width=UW, thickness=0.3, color=BORDER, spaceAfter=3))
    disc = (
        "DISCLAIMER: This report has been generated by an AI system (Bull AI) for informational "
        "and educational purposes only. It does not constitute investment advice, a solicitation, "
        "or a recommendation to buy or sell any security. Financial projections are AI-generated "
        "estimates based on publicly available data and may differ from actuals. Past performance "
        "is not indicative of future results. Investors should conduct their own due diligence and "
        "consult a SEBI-registered research analyst before making investment decisions. Investment "
        "in securities market are subject to market risks. Read all related documents carefully before investing."
    )
    items.append(Paragraph(disc, DISC))
    return items


class _ReportDoc(BaseDocTemplate):
    def __init__(self, buf, data: dict):
        self._rdata = data
        super().__init__(
            buf, pagesize=A4,
            leftMargin=LM, rightMargin=RM,
            topMargin=0, bottomMargin=0,
        )
        self._build_templates()

    def _build_templates(self):
        p1_top = PAGE_H - HDR_H - ACCENT - 4
        p1_h   = p1_top - FTR_H

        left_fr  = Frame(LM,              FTR_H, LEFT_W,  p1_h, id="sidebar", showBoundary=0)
        right_fr = Frame(LM + LEFT_W + GAP_W, FTR_H, RIGHT_W, p1_h, id="main", showBoundary=0)

        p1_tmpl = PageTemplate(
            id="cover",
            frames=[left_fr, right_fr],
            onPage=lambda c, d: _draw_header_footer(c, d, self._rdata, is_page1=True),
        )

        p23_h   = PAGE_H - MINI_H - ACCENT - 4 - FTR_H
        full_fr = Frame(LM, FTR_H, UW, p23_h, id="full", showBoundary=0)

        std_tmpl = PageTemplate(
            id="standard",
            frames=[full_fr],
            onPage=lambda c, d: _draw_header_footer(c, d, self._rdata, is_page1=False),
        )

        self.addPageTemplates([p1_tmpl, std_tmpl])


def generate_report_pdf(data: dict, charts: dict) -> bytes:
    buf = BytesIO()
    doc = _ReportDoc(buf, data)

    story = []
    story.extend(_build_sidebar(data))
    story.append(FrameBreak())
    story.extend(_build_main(data))

    story.append(NextPageTemplate("standard"))
    story.append(PageBreak())
    story.extend(_build_page2(data, charts))

    story.append(PageBreak())
    story.extend(_build_page3(data))

    doc.build(story)
    buf.seek(0)
    return buf.read()
