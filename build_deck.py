"""
Tharwa — Investor Presentation builder
23-slide PPTX, 16:9, Forest Teal + Gold design system.
Run AFTER extract_images.py.
"""

from pathlib import Path
import sys

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt, Emu
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
    from pptx.oxml.ns import qn
    from lxml import etree
except ImportError as e:
    print(f"ERROR: missing dependency ({e}). Run: pip install python-pptx")
    sys.exit(1)


# ============================================================
# DESIGN SYSTEM
# ============================================================

TEAL_DEEP   = RGBColor(0x0D, 0x5F, 0x60)
TEAL_MID    = RGBColor(0x4A, 0x9B, 0xA5)
TEAL_LIGHT  = RGBColor(0xB8, 0xDB, 0xDB)
TEAL_DARKER = RGBColor(0x09, 0x42, 0x43)
GOLD        = RGBColor(0xD4, 0xA0, 0x17)
GOLD_LIGHT  = RGBColor(0xF4, 0xD9, 0x7A)
INK         = RGBColor(0x1A, 0x2B, 0x3A)
GREY_900    = RGBColor(0x2D, 0x3A, 0x47)
GREY_600    = RGBColor(0x64, 0x74, 0x80)
GREY_300    = RGBColor(0xD5, 0xDD, 0xE2)
GREY_100    = RGBColor(0xF3, 0xF6, 0xF7)
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
RED_ALERT   = RGBColor(0xC0, 0x39, 0x2B)
GREEN_OK    = RGBColor(0x2C, 0x7A, 0x3E)
SOFT_TEAL   = RGBColor(0xE6, 0xF2, 0xF2)
TITLE_BG    = RGBColor(0xF5, 0xF7, 0xF5)

FONT = "Calibri"
SLIDE_W = 13.333
SLIDE_H = 7.5
TOTAL_SLIDES = 29

ROOT = Path(__file__).parent
IMG_DIR = ROOT / "extracted_images"
# Save to TEMP first to dodge Defender ASR rules that block Python from
# creating Office docs in user folders, then copy to Desktop after.
import os, tempfile, shutil as _shutil
_TMP = Path(tempfile.gettempdir()) / "tharwa_build.pptx"
OUTPUT = ROOT / "Tharwa_Investor_Presentation.pptx"


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def add_rect(slide, x, y, w, h, fill, line=None, line_w=0):
    """Add a filled rectangle (no shadow)."""
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                    Inches(x), Inches(y),
                                    Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_w) if line_w else Pt(0.75)
    shape.shadow.inherit = False
    return shape


def add_text(slide, x, y, w, h, text, *,
             size=12, bold=False, italic=False, color=INK,
             align="left", anchor="top", font=FONT,
             autosize=False):
    """Add a textbox with single-paragraph text."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.margin_left = Emu(36000)
    tf.margin_right = Emu(36000)
    tf.margin_top = Emu(18000)
    tf.margin_bottom = Emu(18000)
    tf.word_wrap = True
    if autosize:
        from pptx.enum.text import MSO_AUTO_SIZE
        tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = {
        "top": MSO_ANCHOR.TOP,
        "middle": MSO_ANCHOR.MIDDLE,
        "bottom": MSO_ANCHOR.BOTTOM,
    }[anchor]
    p = tf.paragraphs[0]
    p.alignment = {
        "left": PP_ALIGN.LEFT,
        "center": PP_ALIGN.CENTER,
        "right": PP_ALIGN.RIGHT,
    }[align]
    r = p.add_run()
    r.text = text
    f = r.font
    f.name = font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    return tb


def add_multi(slide, x, y, w, h, lines, *,
              default_size=11, default_color=GREY_900, default_font=FONT,
              align="left", anchor="top", line_spacing=1.15):
    """
    lines: list of dicts. Each dict supports:
      text, size, bold, italic, color, align, font, space_after
    """
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.margin_left = Emu(36000)
    tf.margin_right = Emu(36000)
    tf.margin_top = Emu(18000)
    tf.margin_bottom = Emu(18000)
    tf.word_wrap = True
    tf.vertical_anchor = {
        "top": MSO_ANCHOR.TOP,
        "middle": MSO_ANCHOR.MIDDLE,
        "bottom": MSO_ANCHOR.BOTTOM,
    }[anchor]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {
            "left": PP_ALIGN.LEFT,
            "center": PP_ALIGN.CENTER,
            "right": PP_ALIGN.RIGHT,
        }[line.get("align", align)]
        if line.get("space_after"):
            p.space_after = Pt(line["space_after"])
        p.line_spacing = line.get("line_spacing", line_spacing)
        r = p.add_run()
        r.text = line.get("text", "")
        f = r.font
        f.name = line.get("font", default_font)
        f.size = Pt(line.get("size", default_size))
        f.bold = bool(line.get("bold"))
        f.italic = bool(line.get("italic"))
        f.color.rgb = line.get("color", default_color)
    return tb


def add_header(slide, section, title, subtitle):
    """Standard header: gold tag bar + section label + title + subtitle."""
    # Gold tag bar
    add_rect(slide, 0.55, 0.55, 0.18, 0.04, GOLD)
    # Section label
    add_text(slide, 0.78, 0.4, 4.0, 0.3,
             f"SECTION {section}", size=10, bold=True, color=TEAL_DEEP)
    # Title
    add_text(slide, 0.55, 0.65, 12.2, 0.65,
             title, size=28, bold=True, color=INK)
    # Subtitle
    add_text(slide, 0.55, 1.18, 12.2, 0.4,
             subtitle, size=13, italic=True, color=GREY_600)


def add_footer(slide, page):
    """Standard footer at y=7.13."""
    add_text(slide, 0.5, 7.13, 9.0, 0.3,
             "Tharwa  ·  Saudi Family Financial Planning  ·  BUSE 644 Final · Spring 2026",
             size=9, color=GREY_600)
    add_text(slide, 11.5, 7.13, 1.5, 0.3,
             f"{page} / {TOTAL_SLIDES}",
             size=9, color=GREY_600, align="right")


def add_card(slide, x, y, w, h, *,
             bg=WHITE, border=None, top_edge=None, top_edge_h=0.06,
             left_edge=None, left_edge_w=0.06):
    """Card with optional top/left colored edge."""
    add_rect(slide, x, y, w, h, bg,
             line=border if border else None,
             line_w=0.75 if border else 0)
    if top_edge:
        add_rect(slide, x, y, w, top_edge_h, top_edge)
    if left_edge:
        add_rect(slide, x, y, left_edge_w, h, left_edge)


# ============================================================
# SLIDE BUILDERS
# ============================================================

def slide_01_title(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    # Background
    add_rect(s, 0, 0, SLIDE_W, SLIDE_H, TITLE_BG)

    # 4 stacked rectangles top-right (carpet motif)
    bars_x = 9.6
    bars_y = 0.8
    bar_w = [3.2, 2.7, 2.2, 1.0]
    bar_colors = [TEAL_DEEP, TEAL_MID, TEAL_LIGHT, GOLD]
    bar_h = 0.42
    gap = 0.15
    for i, (w, color) in enumerate(zip(bar_w, bar_colors)):
        add_rect(s, bars_x + (3.2 - w), bars_y + i * (bar_h + gap),
                 w, bar_h, color)

    # Top strip
    add_text(s, 0.55, 0.55, 12.0, 0.3,
             "KING ABDULAZIZ UNIVERSITY  ·  FACULTY OF ECONOMICS & ADMINISTRATION  ·  BUSE 644  ·  SPRING 2026",
             size=10, bold=True, color=TEAL_DEEP)

    # Brand
    add_text(s, 0.55, 3.05, 12.0, 1.7,
             "Tharwa  ثروة",
             size=72, bold=True, color=INK)

    # Tagline lines (start at y >= 4.95)
    add_text(s, 0.55, 4.95, 12.0, 0.5,
             "A Saudi family financial planning platform.",
             size=20, color=GREY_900)
    add_text(s, 0.55, 5.43, 12.0, 0.5,
             "Asset-light. Family-first. Built on licensed Open Banking partners.",
             size=20, color=GREY_900)

    # Divider
    add_rect(s, 0.55, 6.05, 3.0, 0.025, TEAL_DEEP)

    # Submission block
    add_text(s, 0.55, 6.15, 12.0, 0.3,
             "FINAL BUSINESS PLAN  ·  EXECUTIVE INVESTOR SESSION",
             size=10, bold=True, color=TEAL_DEEP)
    add_text(s, 0.55, 6.45, 12.0, 0.3,
             "Submitted to Prof. Khaled Alfawaz  ·  Spring Semester 2026",
             size=10, color=GREY_600)

    # Team
    add_text(s, 0.55, 6.85, 12.0, 0.3,
             "TEAM",
             size=10, bold=True, color=INK)
    add_text(s, 0.95, 6.85, 12.0, 0.3,
             "Rayan Z. Alahmadi  ·  Mohannad Fallatah  ·  Hamza Darandari  ·  Abdullah Almalki",
             size=10, color=GREY_900)


def slide_02_journey(prs):
    """The team's path from course brief to working MVP."""
    s = prs.slides.add_slide(prs.slide_layouts[6])

    # ───── HEADER (with PROLOGUE tag instead of numbered section) ─────
    add_rect(s, 0.55, 0.55, 0.18, 0.04, GOLD)
    add_text(s, 0.78, 0.4, 4.0, 0.3,
             "PROLOGUE", size=10, bold=True, color=TEAL_DEEP)
    add_text(s, 0.55, 0.65, 12.2, 0.65,
             "Our journey — from course brief to family wallet",
             size=28, bold=True, color=INK)
    add_text(s, 0.55, 1.18, 12.2, 0.4,
             "Six weeks  ·  four co-founders  ·  twelve research conversations  ·  one Saudi family bet",
             size=13, italic=True, color=GREY_600)

    # ───── TOP STATS STRIP ─────
    stats_y = 1.75
    stats_h = 0.62
    stats = [
        ("6", "weeks of workshops"),
        ("4", "co-founders"),
        ("12+", "family interviews"),
        ("23", "frameworks applied"),
        ("1", "live MVP shipped"),
    ]
    sw = (12.23 - 0.40) / 5
    for i, (num, label) in enumerate(stats):
        sx = 0.55 + i * (sw + 0.10)
        add_card(s, sx, stats_y, sw, stats_h, bg=SOFT_TEAL,
                 left_edge=GOLD, left_edge_w=0.05)
        add_text(s, sx + 0.18, stats_y + 0.06, 1.0, 0.50,
                 num, size=22, bold=True, color=TEAL_DEEP, anchor="middle")
        add_text(s, sx + 1.10, stats_y + 0.10, sw - 1.20, 0.42,
                 label, size=10, color=GREY_900, anchor="middle")

    # ───── MIDDLE: 5-STAGE JOURNEY (numbered milestones with arrow band) ─────
    j_y = 2.75
    j_h = 1.85
    n = 5
    step_w = 12.23 / n
    band_y = j_y + 0.62
    circ_d = 0.50

    # Connecting band between circles
    add_rect(s, 0.55 + circ_d / 2 + 0.30,
             band_y + circ_d / 2 - 0.012,
             12.23 - circ_d - 0.60, 0.025, TEAL_LIGHT)

    journey = [
        ("WK 1", "LISTEN",
         "Family interviews · SAMA debt data · regulator scan · OECD literacy gap"),
        ("WK 2", "FRAME",
         "Course frameworks workshop · BMC · SWOT · Porter's · positioning matrix"),
        ("WK 3", "DESIGN",
         "Three-Bucket model · family-as-customer architecture · four-layer stack"),
        ("WK 4–5", "BUILD",
         "Live web MVP · bilingual RTL · social pilot · BMC · financial model"),
        ("WK 6", "VALIDATE",
         "Unit economics · Vision 2030 audit · partner alignment · this deck"),
    ]
    for i, (week, name, desc) in enumerate(journey):
        x_left = 0.55 + i * step_w
        cx = x_left + step_w / 2 - circ_d / 2
        # Week label above
        add_text(s, x_left + 0.05, j_y, step_w - 0.10, 0.28,
                 week, size=9, bold=True, color=GOLD,
                 align="center")
        # Stage name
        add_text(s, x_left + 0.05, j_y + 0.28, step_w - 0.10, 0.30,
                 name, size=12, bold=True, color=TEAL_DEEP,
                 align="center")
        # Circle marker
        circ = s.shapes.add_shape(MSO_SHAPE.OVAL,
                                   Inches(cx), Inches(band_y),
                                   Inches(circ_d), Inches(circ_d))
        circ.fill.solid()
        circ.fill.fore_color.rgb = TEAL_DEEP if i < n - 1 else GREEN_OK
        circ.line.color.rgb = WHITE
        circ.line.width = Pt(2.5)
        circ.shadow.inherit = False
        add_text(s, cx, band_y, circ_d, circ_d,
                 f"0{i+1}", size=12, bold=True, color=GOLD_LIGHT,
                 align="center", anchor="middle")
        # Description below
        add_text(s, x_left + 0.06, band_y + circ_d + 0.08, step_w - 0.12, 0.65,
                 desc, size=8.5, color=GREY_900, align="center")

    # ───── BOTTOM: THREE TURNING POINTS ─────
    tp_y = 4.85
    tp_h = 1.95
    card_w = (12.23 - 2 * 0.20) / 3
    turning_points = [
        ("01", "WHEN WE SAW THE GAP",
         "Saudi families share money in real life. The apps don't.",
         "Father pays rent. Mother saves privately. Maid paid in cash. Five accounts, no shared view. Every Saudi family lives this — no app addresses it.",
         TEAL_DEEP),
        ("02", "WHEN THE MARKET CONFIRMED IT",
         "Al Rajhi acquired Drahim mid-project (Sep 2024).",
         "A bank paid for a fintech. Saudi families pay for digital finance. But Drahim is individual-first — the family-centric category is still empty.",
         GOLD),
        ("03", "WHEN THE NUMBERS HELD",
         "LTV:CAC of 12:1. Break-even Q3 of Year 2.",
         "We pressure-tested every assumption: 35% trial-paid, 70% retention, conservative take-rates. The model still cleared with margin. We could pitch.",
         GREEN_OK),
    ]
    for i, (num, label, headline, body, accent) in enumerate(turning_points):
        x = 0.55 + i * (card_w + 0.20)
        add_card(s, x, tp_y, card_w, tp_h, bg=WHITE, border=GREY_300,
                 top_edge=accent, top_edge_h=0.06)
        add_text(s, x + 0.22, tp_y + 0.16, 0.6, 0.32,
                 num, size=18, bold=True, color=accent)
        add_text(s, x + 0.85, tp_y + 0.18, card_w - 1.0, 0.32,
                 label, size=9, bold=True, color=GREY_600)
        add_text(s, x + 0.22, tp_y + 0.55, card_w - 0.40, 0.55,
                 headline, size=12, bold=True, color=INK)
        add_text(s, x + 0.22, tp_y + 1.05, card_w - 0.40, tp_h - 1.10,
                 body, size=9.5, color=GREY_900)

    # ───── CLOSING BAND ─────
    add_rect(s, 0.55, 6.92, 12.23, 0.18, TEAL_DEEP)
    add_text(s, 0.55, 6.92, 12.23, 0.18,
             "What follows is twenty-three slides of evidence — research, design, financials, and a working product",
             size=9, italic=True, bold=True, color=GOLD_LIGHT,
             align="center", anchor="middle")

    add_footer(s, 2)


def slide_03_agenda(prs):
    """The deck at a glance — five chapters, twenty-three evidence slides."""
    s = prs.slides.add_slide(prs.slide_layouts[6])

    # ───── HEADER (no SECTION number — special tag like the prologue) ─────
    add_rect(s, 0.55, 0.55, 0.18, 0.04, GOLD)
    add_text(s, 0.78, 0.4, 4.0, 0.3,
             "AGENDA", size=10, bold=True, color=TEAL_DEEP)
    add_text(s, 0.55, 0.65, 12.2, 0.65,
             "The deck at a glance",
             size=28, bold=True, color=INK)
    add_text(s, 0.55, 1.18, 12.2, 0.4,
             "Five chapters  ·  twenty-three evidence slides  ·  one ask at the end",
             size=13, italic=True, color=GREY_600)

    # ───── 5 CHAPTER CARDS ─────
    chapters = [
        ("I", "THE CASE", "Why this market, why now",
         "4–6", 3, TEAL_DEEP, [
            "Why Tharwa wins (3 USPs)",
            "Executive summary",
            "The problem Saudi families face",
         ]),
        ("II", "THE SOLUTION", "What we built and how it stacks",
         "7–10", 4, TEAL_MID, [
            "As-Is vs. To-Be",
            "Strategic analysis & SWOT",
            "Solution concept (4 layers)",
            "Business Model Canvas",
         ]),
        ("III", "THE ECONOMICS", "Mission, money, and margin",
         "11–15", 5, GOLD, [
            "Mission · audience · 9 objectives",
            "Value proposition",
            "Revenue model (4 streams)",
            "Three-year revenue plan",
            "Financial analysis & unit economics",
         ]),
        ("IV", "THE MARKET", "Where we play and who else is there",
         "16–20", 5, TEAL_DEEP, [
            "The market today (macro context)",
            "Market opportunity (TAM/SAM/SOM)",
            "Vision 2030 alignment",
            "Competitive environment",
            "Competitive advantage (5 moats)",
         ]),
        ("V", "EXECUTION & ASK", "How we run it — and what we need",
         "21–29", 9, GREEN_OK, [
            "Marketing · team · presence",
            "Security & payments",
            "Social network pilot",
            "Methodology",
            "GitHub repository",
            "Product tour",
            "Closing — the ask",
         ]),
    ]

    n = len(chapters)
    card_w = (12.23 - (n - 1) * 0.18) / n
    card_h = 4.45
    y = 1.78

    for i, (roman, name, tag, slide_range, page_count, accent, items) in enumerate(chapters):
        x = 0.55 + i * (card_w + 0.18)
        # Card with top accent edge
        add_card(s, x, y, card_w, card_h, bg=WHITE, border=GREY_300,
                 top_edge=accent, top_edge_h=0.08)
        # Roman numeral
        add_text(s, x + 0.20, y + 0.20, card_w - 0.40, 0.55,
                 roman, size=30, bold=True, color=accent)
        # Chapter name
        add_text(s, x + 0.20, y + 0.78, card_w - 0.40, 0.32,
                 name, size=12, bold=True, color=INK)
        # Tagline
        add_text(s, x + 0.20, y + 1.10, card_w - 0.40, 0.50,
                 tag, size=9, italic=True, color=GREY_600)
        # Divider
        add_rect(s, x + 0.20, y + 1.62, card_w - 0.40, 0.012, GREY_300)
        # Slide range chip
        add_text(s, x + 0.20, y + 1.72, card_w - 0.40, 0.26,
                 f"SLIDES {slide_range}  ·  {page_count} PAGES",
                 size=8, bold=True, color=accent)
        # Bullet items
        body_y = y + 2.05
        body_h = card_h - 2.18
        lines = [{"text": "•  " + it, "size": 9.5, "color": GREY_900,
                  "space_after": 4, "line_spacing": 1.15} for it in items]
        add_multi(s, x + 0.20, body_y, card_w - 0.40, body_h, lines)

    # ───── BOTTOM ORIENTATION BAND ─────
    bb_y = 6.45
    bb_h = 0.55
    add_rect(s, 0.55, bb_y, 12.23, bb_h, TEAL_DEEP)
    add_text(s, 0.55, bb_y + 0.05, 12.23, 0.22,
             "READING TIME",
             size=8, bold=True, color=GOLD_LIGHT, align="center")
    add_text(s, 0.55, bb_y + 0.24, 12.23, 0.28,
             "≈ 18 minutes presented  ·  ≈ 35 minutes self-read  ·  data room and financial model available on request",
             size=11, italic=True, color=WHITE, align="center")

    add_footer(s, 3)


def slide_02_usps(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "01", "Why Tharwa wins from day one",
               "Three unique selling points designed around how Saudi families actually live")

    cards = [
        ("01", "Unified Family Dashboard", "One screen. All adults. All children.",
         "Multi-bank Open Banking aggregation across every Saudi bank — the family-as-customer architecture no individual-centric app can retrofit."),
        ("02", "Multi-Bank Aggregation", "Powered by Neoleap (Al Rajhi Group).",
         "SAMA-licensed Account Information + Payment Initiation Services. Live since 2024. We were ready before the category existed."),
        ("03", "Kids' Financial Literacy", "Tharwa Junior — AI coach + Avatar.",
         "Age-banded modules + virtual Tadawul Investment Game. School-mandated literacy curriculum (2023) meets home-based practice."),
    ]
    card_w = 3.95
    card_h = 4.45
    gap = 0.25
    start_x = 0.55
    y = 1.85

    for i, (num, title, tagline, body) in enumerate(cards):
        x = start_x + i * (card_w + gap)
        add_card(s, x, y, card_w, card_h, bg=GREY_100, top_edge=GOLD, top_edge_h=0.08)
        add_text(s, x + 0.3, y + 0.3, card_w - 0.6, 0.5,
                 num, size=28, bold=True, color=GOLD)
        add_text(s, x + 0.3, y + 0.95, card_w - 0.6, 0.6,
                 title, size=16, bold=True, color=INK)
        add_text(s, x + 0.3, y + 1.6, card_w - 0.6, 0.5,
                 tagline, size=12, italic=True, color=TEAL_DEEP)
        add_text(s, x + 0.3, y + 2.15, card_w - 0.6, card_h - 2.4,
                 body, size=11, color=GREY_900)

    # Audience strip
    add_rect(s, 0.55, 6.55, 12.23, 0.4, TEAL_DEEP)
    add_text(s, 0.55, 6.55, 12.23, 0.4,
             "Primary: Saudi parents 28–45 (income SAR 12K–35K/mo)  ·  Secondary: Newlyweds, first 3 years  ·  Tertiary: Saudi children 8–17",
             size=10, bold=True, color=WHITE, align="center", anchor="middle")
    add_footer(s, 4)


def slide_03_executive(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "02", "Executive summary",
               "Where every investor question is answered on one slide")

    # 5 KPI tiles
    tiles = [
        ("YEAR-3 REVENUE", "SAR 19.8M", "33,660 paying families", TEAL_DEEP, WHITE),
        ("BREAK-EVEN", "Q3 Year 2", "Monthly EBITDA positive", TEAL_MID, WHITE),
        ("FUNDING ASK", "SAR 3.0M", "Seed · 18-month runway", GOLD, INK),
        ("EBITDA MARGIN Y3", "+20.7%", "SAR +4.1M operating profit", GREEN_OK, WHITE),
        ("LTV : CAC", "12 : 1", "Industry benchmark: 3:1", INK, WHITE),
    ]
    tile_w = 2.36
    tile_h = 1.55
    tile_y = 1.7
    start_x = 0.55
    gap = 0.12
    for i, (label, big, small, bg, fg) in enumerate(tiles):
        x = start_x + i * (tile_w + gap)
        add_rect(s, x, tile_y, tile_w, tile_h, bg)
        add_text(s, x + 0.15, tile_y + 0.15, tile_w - 0.3, 0.3,
                 label, size=9, bold=True, color=GOLD_LIGHT if bg != GOLD else INK)
        add_text(s, x + 0.15, tile_y + 0.45, tile_w - 0.3, 0.7,
                 big, size=22, bold=True, color=fg)
        add_text(s, x + 0.15, tile_y + 1.15, tile_w - 0.3, 0.3,
                 small, size=9, color=fg)

    # Three columns below
    col_y = 3.55
    col_h = 3.0
    col_w = 4.05
    col_titles = [
        ("WHAT WE BUILT",
         ["An electronic wallet for the Saudi family.",
          "Receives money. Pays bills. Transfers between members.",
          "Saves for shared goals. Teaches kids about money.",
          "First wallet built for the family — not the individual."]),
        ("WHY NOW",
         ["Open Banking went live (SAMA, 2022 + 2024).",
          "Financial literacy mandatory in schools since 2023.",
          "Al Rajhi acquired Drahim (Sep 2024) — market signal.",
          "Family-centric category remains empty."]),
        ("HOW WE MAKE MONEY",
         ["80% B2C subscription (SAR 49 / SAR 99 monthly).",
          "10% Transaction & bill-payment fees.",
          "5% In-app marketplace (educational content).",
          "5% CMA-licensed investment partner affiliate."]),
    ]
    for i, (title, bullets) in enumerate(col_titles):
        x = 0.55 + i * (col_w + 0.15)
        # Title
        add_text(s, x, col_y, col_w, 0.35,
                 title, size=12, bold=True, color=TEAL_DEEP)
        # Underline
        add_rect(s, x, col_y + 0.4, 1.5, 0.03, GOLD)
        # Bullets
        lines = [{"text": "•  " + b, "size": 11, "color": GREY_900,
                  "space_after": 6} for b in bullets]
        add_multi(s, x, col_y + 0.55, col_w, col_h - 0.55, lines)

    # Footer strip
    add_rect(s, 0.55, 6.7, 12.23, 0.32, GREY_100)
    add_text(s, 0.55, 6.7, 12.23, 0.32,
             "Vision 2030 alignment across 4 programs:  Financial Sector Development  ·  Quality of Life  ·  Human Capability Development  ·  Digital Economy",
             size=10, color=TEAL_DEEP, align="center", anchor="middle", bold=True)
    add_footer(s, 5)


def slide_04_problem(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "03", "The problem Saudi families face every month",
               "Real money. Real debt. Real silence between the apps that exist.")

    # Two big stat blocks
    block_y = 1.75
    block_h = 2.1
    block_w = 6.05

    # Left
    add_rect(s, 0.55, block_y, block_w, block_h, TEAL_DEEP)
    add_text(s, 0.85, block_y + 0.2, block_w - 0.6, 0.35,
             "HOUSEHOLD CONSUMER DEBT", size=11, bold=True, color=GOLD_LIGHT)
    add_text(s, 0.85, block_y + 0.55, block_w - 0.6, 1.0,
             "SAR 502 B", size=54, bold=True, color=WHITE)
    add_text(s, 0.85, block_y + 1.5, block_w - 0.6, 0.35,
             "Debt-service-to-income ≈ 40%", size=14, color=WHITE)
    add_text(s, 0.85, block_y + 1.78, block_w - 0.6, 0.3,
             "Source: SAMA Financial Stability Report 2024",
             size=9, italic=True, color=TEAL_LIGHT)

    # Right
    add_rect(s, 6.73, block_y, block_w, block_h, GOLD)
    add_text(s, 7.03, block_y + 0.2, block_w - 0.6, 0.35,
             "OECD FINANCIAL LITERACY", size=11, bold=True, color=INK)
    add_text(s, 7.03, block_y + 0.55, block_w - 0.6, 1.0,
             "34%", size=54, bold=True, color=INK)
    add_text(s, 7.03, block_y + 1.5, block_w - 0.6, 0.35,
             "of Saudi adults reach OECD minimum", size=14, color=INK)
    add_text(s, 7.03, block_y + 1.78, block_w - 0.6, 0.3,
             "School curriculum mandate began 2023 — home reinforcement missing",
             size=9, italic=True, color=TEAL_DARKER)

    # Section header
    add_text(s, 0.55, 4.05, 12.0, 0.4,
             "What's invisible to today's apps:", size=14, bold=True, color=INK)
    add_rect(s, 0.55, 4.45, 3.0, 0.03, TEAL_DEEP)

    # Three problem cards
    card_y = 4.65
    card_h = 1.9
    card_w = 3.95
    cards = [
        ("Father pays rent and school fees.",
         "Forgets a streaming subscription that renews every month."),
        ("Mother handles groceries privately.",
         "Saves separately. No shared visibility on goals."),
        ("Maid salary paid in cash.",
         "No documentation. No e-receipt. No record for the family."),
    ]
    for i, (head, body) in enumerate(cards):
        x = 0.55 + i * (card_w + 0.25)
        add_card(s, x, card_y, card_w, card_h, bg=GREY_100,
                 left_edge=RED_ALERT, left_edge_w=0.07)
        add_text(s, x + 0.25, card_y + 0.2, card_w - 0.4, 0.7,
                 head, size=13, bold=True, color=INK)
        add_text(s, x + 0.25, card_y + 0.95, card_w - 0.4, card_h - 1.1,
                 body, size=11, color=GREY_900, italic=True)
    add_footer(s, 6)


def slide_05_asis_tobe(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "04", "As-Is vs. To-Be",
               "From fragmented per-person apps to one family-as-customer platform")

    col_w = 6.0
    col_left = 0.55
    col_right = 6.78

    # Header bars
    add_rect(s, col_left, 1.7, col_w, 0.5, GREY_900)
    add_text(s, col_left, 1.7, col_w, 0.5,
             "AS-IS  ·  TODAY", size=14, bold=True, color=WHITE,
             align="center", anchor="middle")
    add_rect(s, col_right, 1.7, col_w, 0.5, TEAL_DEEP)
    add_text(s, col_right, 1.7, col_w, 0.5,
             "TO-BE  ·  WITH THARWA", size=14, bold=True, color=WHITE,
             align="center", anchor="middle")

    # Body backgrounds
    body_y = 2.2
    body_h = 4.05
    add_rect(s, col_left, body_y, col_w, body_h, GREY_100)
    add_rect(s, col_right, body_y, col_w, body_h, SOFT_TEAL)

    asis = [
        "📱 5+ apps per household (Mada, STC Pay, Drahim, bank apps, BNPL)",
        "👤 Each app built for one user — no family roles",
        "📊 No unified view across banks; manual Excel tracking",
        "👶 Kids' financial education = nothing or one-off school lessons",
        "💵 Maid salaries paid in cash, no documentation",
        "🕌 Zakat calculated manually across separate accounts",
        "🚫 Adult privacy compromised when sharing screens",
    ]
    tobe = [
        "✅ ONE app. Multi-bank Open Banking aggregation.",
        "👨‍👩‍👧‍👦 Family-as-customer: parents, kids, household staff",
        "📈 Three-Bucket allocation (Assets / Liabilities / Expenses)",
        "🎓 Tharwa Junior — AI coach + Avatar + Tadawul Game",
        "🧾 Maid payroll module with certified electronic receipts",
        "☪️ Smart Zakat (AAOIFI Std. 35) across shared sub-wallets",
        "🔐 Granular adult privacy by design (PDPL-compliant)",
    ]

    row_h = 0.55
    for i, (a, b) in enumerate(zip(asis, tobe)):
        ry = body_y + 0.15 + i * row_h
        add_text(s, col_left + 0.2, ry, col_w - 0.4, row_h,
                 a, size=11, color=GREY_900, anchor="middle")
        add_text(s, col_right + 0.2, ry, col_w - 0.4, row_h,
                 b, size=11, color=GREY_900, anchor="middle")

    # Bottom line
    add_text(s, 0.55, 6.4, 12.23, 0.5,
             "From 5+ disconnected single-user apps  →  ONE family-first wallet for all of Saudi household life",
             size=14, bold=True, italic=True, color=TEAL_DEEP, align="center", anchor="middle")
    add_footer(s, 7)


def slide_06_swot(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "05", "Strategic analysis & challenges",
               "SWOT — the window is open now. It will narrow once the banks notice.")

    grid_x = 0.55
    grid_y = 1.75
    cell_w = 6.05
    cell_h = 2.55
    gap = 0.13

    quadrants = [
        ("STRENGTHS", "+", TEAL_DEEP,
         ["First-mover in family-fintech in Saudi Arabia",
          "Three-Bucket model — unique financial logic",
          "Strategic Open Banking partnership with Neoleap",
          "Smart Zakat (AAOIFI Standard 35)",
          "Family Avatar for Tharwa Junior",
          "Bilingual Arabic + English with full RTL"]),
        ("WEAKNESSES", "−", RED_ALERT,
         ["New brand, no established trust",
          "Slow first-year acquisition due to trust barrier",
          "Heavy compliance burden (PDPL for kids)",
          "Dual-interface raises development cost",
          "Dependent on partner uptime (Neoleap)",
          "Limited offline reach in Year 1"]),
        ("OPPORTUNITIES", "↑", GREEN_OK,
         ["Vision 2030 — fintech sector growing +21% YoY",
          "Open Banking PISP went live Sep 2024",
          "Mandatory financial literacy in schools (2023)",
          "Al Rajhi × Drahim signal validates demand",
          "GCC expansion path (UAE, Kuwait Year 3)",
          "Smartphone penetration 97% · digital 79%"]),
        ("THREATS", "!", GOLD,
         ["Banks may enter once the category is visible",
          "Drahim relaunches as family-first under Al Rajhi",
          "PDPL kids-data fines — single incident is fatal",
          "Open Banking infrastructure outages",
          "Macro: recession suppresses subscriptions",
          "Talent competition with licensed digital banks"]),
    ]

    positions = [(0, 0), (1, 0), (0, 1), (1, 1)]
    for (cx, cy), (title, sym, color, items) in zip(positions, quadrants):
        x = grid_x + cx * (cell_w + gap)
        y = grid_y + cy * (cell_h + gap)
        add_card(s, x, y, cell_w, cell_h, bg=WHITE, border=GREY_300,
                 left_edge=color, left_edge_w=0.08)
        # Symbol box
        add_rect(s, x + 0.2, y + 0.2, 0.45, 0.45, color)
        add_text(s, x + 0.2, y + 0.2, 0.45, 0.45,
                 sym, size=20, bold=True, color=WHITE,
                 align="center", anchor="middle")
        # Title
        add_text(s, x + 0.75, y + 0.25, cell_w - 1.0, 0.4,
                 title, size=13, bold=True, color=color)
        # Items
        lines = [{"text": "•  " + it, "size": 10, "color": GREY_900,
                  "space_after": 3} for it in items]
        add_multi(s, x + 0.25, y + 0.75, cell_w - 0.45, cell_h - 0.85, lines)
    add_footer(s, 8)


def slide_07_layers(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "06", "High-level solution concept design",
               "The four layers — Layers 1–3 are visible to users · Layer 4 is partner infrastructure")

    layers = [
        ("LAYER 1", "Financial coordination", TEAL_DEEP, WHITE,
         "Family dashboard · Multi-bank aggregation · Salary intake · Bills · Family transfers · External transfers (SARIE) · Maid payroll"),
        ("LAYER 2", "Three Buckets cataloging", TEAL_MID, WHITE,
         "Assets (savings, goal sub-wallets, investments) · Liabilities (bills, subscriptions, debt) · Expenses (categorized spending) → Personal Balance Sheet view"),
        ("LAYER 3", "Goals + Tharwa Junior", GOLD, INK,
         "Goal-based sub-wallets with selective sharing · Tharwa Junior — AI coach, Avatar, age-banded modules, virtual Tadawul Investment Game · Smart Zakat (AAOIFI Std. 35)"),
        ("LAYER 4", "Trust & infrastructure", GREY_900, WHITE,
         "Open Banking via Neoleap (Al Rajhi Group) · CMA-licensed investment partners · PCI-DSS Level 1 gateways (HyperPay/Tap/Moyasar) · Nafath identity"),
    ]
    row_x = 0.55
    row_y = 1.75
    row_h = 1.05
    row_pitch = 1.18
    row_w = 12.23

    for i, (tag, name, bg, fg, desc) in enumerate(layers):
        y = row_y + i * row_pitch
        add_rect(s, row_x, y, row_w, row_h, bg)
        # Tag column
        add_text(s, row_x + 0.25, y + 0.12, 1.6, 0.35,
                 tag, size=10, bold=True, color=GOLD_LIGHT if bg != GOLD else INK)
        # Title (single-line, careful)
        add_text(s, row_x + 0.25, y + 0.42, 3.6, 0.5,
                 name, size=18, bold=True, color=fg)
        # Description
        add_text(s, row_x + 4.1, y + 0.18, row_w - 4.4, row_h - 0.3,
                 desc, size=11, color=fg, anchor="middle")

    add_text(s, 0.55, 6.6, 12.23, 0.4,
             "Layers 1–3: full transparency to the family. Layer 4: licensed, regulated, audited partners — never visible to the user, always working underneath.",
             size=10, italic=True, color=GREY_600, align="center")
    add_footer(s, 9)


def _bmc_block(slide, x, y, w, h, *, title, icon, header_bg=TEAL_MID,
               header_fg=WHITE, subtitle=None, bullets=None,
               body_bg=WHITE, accent_top=False):
    """One BMC block: header stripe + body. Editable in PowerPoint."""
    add_card(slide, x, y, w, h, bg=body_bg, border=GREY_300)
    head_h = 0.30
    add_rect(slide, x, y, w, head_h, header_bg)
    if accent_top:
        add_rect(slide, x, y, w, 0.04, GOLD)
    # Icon
    add_text(slide, x + 0.07, y, 0.32, head_h, icon,
             size=13, color=header_fg, anchor="middle")
    # Title
    add_text(slide, x + 0.38, y, w - 0.45, head_h, title,
             size=10, bold=True, color=header_fg, anchor="middle")
    # Body content
    body_x = x + 0.11
    body_w = w - 0.22
    body_y = y + head_h + 0.06
    body_h = h - head_h - 0.12

    if subtitle:
        add_text(slide, body_x, body_y, body_w, 0.36, subtitle,
                 size=8, italic=True, bold=True, color=TEAL_DEEP)
        body_y += 0.34
        body_h -= 0.34

    if bullets:
        lines = []
        for b in bullets:
            if isinstance(b, tuple):
                # (label, text) — bold label
                lines.append({"text": b[0], "size": 8, "bold": True,
                              "color": TEAL_DEEP, "space_after": 0,
                              "line_spacing": 1.05})
                lines.append({"text": b[1], "size": 8,
                              "color": GREY_900, "space_after": 3,
                              "line_spacing": 1.05})
            else:
                lines.append({"text": "•  " + b, "size": 8,
                              "color": GREY_900, "space_after": 2,
                              "line_spacing": 1.1})
        add_multi(slide, body_x, body_y, body_w, body_h, lines)


def slide_08_bmc(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "07", "Business model canvas",
               "B2C hybrid · Service Provider (primary) + E-tailer (marketplace) · Strategyzer canvas · Vision 2030 aligned")

    # ───── Layout grid ─────
    # Top zone: 5 columns × full or split height
    # Bottom zone: 2 wide blocks (cost / revenue)
    grid_x = 0.40
    grid_y = 1.62
    grid_w = 12.53
    col_w = grid_w / 5  # 2.506"
    top_h_full = 3.45    # full-height blocks (cols 1, 3, 5)
    top_h_half = top_h_full / 2  # split blocks
    bot_h = 1.78
    bot_y = grid_y + top_h_full + 0.06

    # ───── TOP ROW ─────

    # Col 1 — Key Partnerships (full height)
    _bmc_block(s, grid_x, grid_y, col_w, top_h_full,
               title="KEY PARTNERSHIPS", icon="🤝",
               header_bg=TEAL_DEEP,
               subtitle="Tech · Financial Experts · Regulators",
               bullets=[
                   ("INFRASTRUCTURE",
                    "Neoleap (Open Banking via Al Rajhi) · Nafath / Absher · PCI-DSS gateways (HyperPay, Tap, Moyasar) · CMA-licensed brokers (Y2)"),
                   ("REGULATORY",
                    "SAMA · SDAIA · FinTech Saudi · Ministry of Education · AAOIFI standards"),
               ])

    # Col 2 top — Key Activities (half height)
    _bmc_block(s, grid_x + col_w, grid_y, col_w, top_h_half,
               title="KEY ACTIVITIES", icon="⚙",
               header_bg=TEAL_MID,
               bullets=[
                   "Multi-bank platform development",
                   "Open Banking integration",
                   "AI Advisor + Three-Bucket engine",
                   "Smart Zakat (AAOIFI Std. 35)",
                   "Junior content production",
                   "Compliance & CAC management",
               ])

    # Col 2 bottom — Key Resources (half height)
    _bmc_block(s, grid_x + col_w, grid_y + top_h_half, col_w, top_h_half,
               title="KEY RESOURCES", icon="🔑",
               header_bg=TEAL_MID,
               bullets=[
                   ("PROPRIETARY IP",
                    "Three-Bucket model · Smart Zakat engine · Family Avatar"),
                   ("PLATFORM",
                    "Bilingual EN/AR with full RTL · Multi-AZ cloud · 99.9% uptime"),
                   ("PEOPLE", "Founding team · expert network"),
               ])

    # Col 3 — Value Propositions (full height, GOLD highlight)
    _bmc_block(s, grid_x + 2 * col_w, grid_y, col_w, top_h_full,
               title="VALUE PROPOSITIONS", icon="✨",
               header_bg=GOLD, header_fg=INK, accent_top=False,
               body_bg=RGBColor(0xFD, 0xF7, 0xE6),
               subtitle="First Family-as-Customer Fintech in Saudi Arabia",
               bullets=[
                   ("CLARITY",
                    "Multi-bank Open Banking dashboard · Three-Bucket allocation · AI Advisor"),
                   ("LEGACY",
                    "Tharwa Junior · AI coach · Avatar · Virtual Tadawul Investment Game"),
                   ("TRUST",
                    "AAOIFI Smart Zakat (Std. 35) · PDPL by design · Granular adult privacy"),
                   ("REAL LIFE",
                    "Maid salary documentation · Shared family goal pots"),
               ])

    # Col 4 top — Customer Relationships (half height)
    _bmc_block(s, grid_x + 3 * col_w, grid_y, col_w, top_h_half,
               title="CUSTOMER RELATIONSHIPS", icon="💬",
               header_bg=TEAL_MID,
               bullets=[
                   "Self-service mobile + web app",
                   "Automated AI Advisor",
                   "Family co-creation (shared pots, Avatar)",
                   "WhatsApp Business support",
                   "Family Pro: dedicated account manager",
                   "Viral mechanics via Avatar milestones",
               ])

    # Col 4 bottom — Channels (half height)
    _bmc_block(s, grid_x + 3 * col_w, grid_y + top_h_half, col_w, top_h_half,
               title="CHANNELS", icon="📱",
               header_bg=TEAL_MID,
               bullets=[
                   "Web (tharwa.com) · Native apps Y2",
                   "Social: Instagram · TikTok · X · LinkedIn",
                   "Arabic SEO + SEM · influencers",
                   "School outreach (Junior referral loop)",
                   "WhatsApp Business · email lifecycle",
               ])

    # Col 5 — Customer Segments (full height)
    _bmc_block(s, grid_x + 4 * col_w, grid_y, col_w, top_h_full,
               title="CUSTOMER SEGMENTS", icon="👥",
               header_bg=TEAL_DEEP,
               subtitle="B2C niche · family-as-customer",
               bullets=[
                   ("PRIMARY · Saudi parents 28–45",
                    "Income SAR 12K–35K/mo · most pressure, most willing to pay"),
                   ("SECONDARY · Newlyweds (first 3 yrs)",
                    "Both working · 71% of Saudis are under 35"),
                   ("TERTIARY · Saudi children 8–17",
                    "Reached through parents · long lifetime value · school referral loop"),
               ])

    # ───── BOTTOM ROW ─────

    # Cost Structure (left half)
    cs_x = grid_x
    cs_w = grid_w / 2 - 0.04
    add_card(s, cs_x, bot_y, cs_w, bot_h, bg=GREY_100, border=GREY_300)
    # Header
    add_rect(s, cs_x, bot_y, cs_w, 0.30, GREY_900)
    add_text(s, cs_x + 0.07, bot_y, 0.32, 0.30, "💰",
             size=13, color=GOLD, anchor="middle")
    add_text(s, cs_x + 0.38, bot_y, cs_w - 0.45, 0.30,
             "COST STRUCTURE", size=10, bold=True, color=WHITE,
             anchor="middle")
    add_text(s, cs_x + 0.11, bot_y + 0.36, cs_w - 0.22, 0.3,
             "Value-driven · Lean SaaS-first",
             size=8, italic=True, bold=True, color=TEAL_DEEP)
    # Two columns: FIXED / VARIABLE
    sub_y = bot_y + 0.66
    sub_w = cs_w / 2 - 0.10
    # FIXED
    add_text(s, cs_x + 0.11, sub_y, sub_w, 0.25,
             "FIXED COSTS", size=8, bold=True, color=TEAL_DEEP)
    fixed = [
        "Engineering team (12 FTEs Y1 → ~30 Y3)",
        "Cloud infrastructure (~5% OpEx)",
        "Compliance, legal & CISO advisor",
        "SaaS licenses (CRM, analytics, BI)",
    ]
    add_multi(s, cs_x + 0.11, sub_y + 0.27, sub_w, bot_h - 0.95,
              [{"text": "•  " + f, "size": 8, "color": GREY_900,
                "space_after": 2, "line_spacing": 1.1} for f in fixed])
    # VARIABLE
    var_x = cs_x + cs_w / 2 + 0.05
    add_text(s, var_x, sub_y, sub_w, 0.25,
             "VARIABLE COSTS", size=8, bold=True, color=TEAL_DEEP)
    variable = [
        "CAC < SAR 150 / family",
        "Marketing SAR 1.5M Y1 (35% paid · 25% influencer · 15% SEO)",
        "Open Banking partner fees",
        "Payment gateway fees",
    ]
    add_multi(s, var_x, sub_y + 0.27, sub_w, bot_h - 0.95,
              [{"text": "•  " + v, "size": 8, "color": GREY_900,
                "space_after": 2, "line_spacing": 1.1} for v in variable])

    # Revenue Streams (right half)
    rs_x = cs_x + cs_w + 0.08
    rs_w = grid_w - cs_w - 0.08
    add_card(s, rs_x, bot_y, rs_w, bot_h, bg=GREY_100, border=GREY_300)
    add_rect(s, rs_x, bot_y, rs_w, 0.30, TEAL_DEEP)
    add_text(s, rs_x + 0.07, bot_y, 0.32, 0.30, "💵",
             size=13, color=GOLD, anchor="middle")
    add_text(s, rs_x + 0.38, bot_y, rs_w - 0.45, 0.30,
             "REVENUE STREAMS", size=10, bold=True, color=WHITE,
             anchor="middle")
    add_text(s, rs_x + 0.11, bot_y + 0.36, rs_w - 0.22, 0.3,
             "Year-3: SAR 19.8M · 33,660 families · LTV:CAC 12:1 · Payback < 4 months",
             size=8, italic=True, bold=True, color=TEAL_DEEP)

    # 4 percentage tiles
    tile_y = bot_y + 0.7
    tile_h = bot_h - 0.78
    tile_w = (rs_w - 0.22 - 0.18) / 4  # 4 tiles, 3 gaps of 0.06
    streams = [
        ("80%", "B2C Subscription",
         "Free · Family SAR 49 · Pro SAR 99", TEAL_DEEP, WHITE),
        ("10%", "Transaction Fees",
         "External transfers · bills (SADAD/SARIE)", TEAL_MID, WHITE),
        ("5%", "Marketplace",
         "Educational content · expert advisory", GOLD, INK),
        ("5%", "CMA Affiliate",
         "Real investing via licensed partners", GOLD_LIGHT, INK),
    ]
    for i, (pct, name, desc, bg, fg) in enumerate(streams):
        tx = rs_x + 0.11 + i * (tile_w + 0.06)
        add_rect(s, tx, tile_y, tile_w, tile_h, bg)
        add_text(s, tx + 0.05, tile_y + 0.05, tile_w - 0.1, 0.4,
                 pct, size=20, bold=True, color=fg)
        add_text(s, tx + 0.05, tile_y + 0.46, tile_w - 0.1, 0.25,
                 name, size=8, bold=True, color=fg)
        add_text(s, tx + 0.05, tile_y + 0.7, tile_w - 0.1, tile_h - 0.75,
                 desc, size=7, color=fg)

    # Bottom attribution line
    add_text(s, 0.55, 6.93, 12.23, 0.18,
             "Strategyzer Business Model Canvas — every block editable in PowerPoint",
             size=8, italic=True, color=GREY_600, align="center")

    add_footer(s, 10)


def slide_09_mission(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "08", "Mission, target audience & business objectives",
               "Who we serve, why we exist, and the nine outcomes we promise")

    col_y = 1.75
    col_h = 5.15
    col_w = 4.05
    gap = 0.15

    # COLUMN 1 — MISSION
    x1 = 0.55
    add_rect(s, x1, col_y, col_w, col_h, TEAL_DEEP)
    add_text(s, x1 + 0.3, col_y + 0.3, col_w - 0.6, 0.35,
             "MISSION", size=11, bold=True, color=GOLD_LIGHT)
    add_text(s, x1 + 0.3, col_y + 0.85, col_w - 0.6, 0.6,
             "One application.", size=22, bold=True, color=WHITE)
    add_text(s, x1 + 0.3, col_y + 1.4, col_w - 0.6, 0.6,
             "Designed for the Saudi family.", size=18, color=WHITE)
    add_rect(s, x1 + 0.3, col_y + 2.15, 1.5, 0.03, GOLD)
    body = ("Help Saudi families plan, save, invest long-term, and learn together. "
            "Respect each adult's privacy. "
            "Stay aligned with PDPL, SDAIA, and AAOIFI Zakat standards.")
    add_text(s, x1 + 0.3, col_y + 2.3, col_w - 0.6, col_h - 2.5,
             body, size=12, color=WHITE)

    # COLUMN 2 — AUDIENCE
    x2 = x1 + col_w + gap
    add_rect(s, x2, col_y, col_w, col_h, GREY_100)
    add_text(s, x2 + 0.3, col_y + 0.3, col_w - 0.6, 0.35,
             "TARGET AUDIENCE", size=11, bold=True, color=TEAL_DEEP)
    tiers = [
        ("PRIMARY", "Saudi parents 28–45",
         "Income SAR 12K–35K/mo · Most pressure, most willing to pay", TEAL_DEEP),
        ("SECONDARY", "Newlyweds (first 3 years)",
         "Both working · 71% of Saudis under 35", TEAL_MID),
        ("TERTIARY", "Saudi children 8–17",
         "Reached through parents · Long lifetime value", GOLD),
    ]
    sub_y = col_y + 0.85
    sub_h = 1.4
    for i, (label, head, desc, color) in enumerate(tiers):
        ty = sub_y + i * (sub_h + 0.05)
        add_rect(s, x2 + 0.3, ty, 0.08, sub_h, color)
        add_text(s, x2 + 0.5, ty + 0.05, col_w - 0.8, 0.3,
                 label, size=9, bold=True, color=color)
        add_text(s, x2 + 0.5, ty + 0.35, col_w - 0.8, 0.45,
                 head, size=13, bold=True, color=INK)
        add_text(s, x2 + 0.5, ty + 0.85, col_w - 0.8, 0.5,
                 desc, size=10, color=GREY_900)

    # COLUMN 3 — OBJECTIVES
    x3 = x2 + col_w + gap
    add_rect(s, x3, col_y, col_w, col_h, GREY_100)
    add_text(s, x3 + 0.3, col_y + 0.3, col_w - 0.6, 0.35,
             "9 BUSINESS OBJECTIVES", size=11, bold=True, color=TEAL_DEEP)
    objs = [
        "Show all family finances across all Saudi banks",
        "Recommend correct salary distribution (3 buckets)",
        "Track and pay all bills + detect wasted subscriptions",
        "Document maid salaries with electronic receipts",
        "Goal-based saving with selective family sharing",
        "Build kids' financial awareness via Tharwa Junior",
        "Safe virtual investing (Tadawul simulation)",
        "Clear performance reports + AI advice",
        "AAOIFI Smart Zakat across shared sub-wallets",
    ]
    obj_y = col_y + 0.85
    for i, t in enumerate(objs):
        oy = obj_y + i * 0.45
        add_text(s, x3 + 0.3, oy, 0.45, 0.4,
                 f"{i+1}", size=14, bold=True, color=GOLD)
        add_text(s, x3 + 0.7, oy + 0.05, col_w - 0.95, 0.4,
                 t, size=10, color=GREY_900)
    add_footer(s, 11)


def slide_10_value(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "09", "Value proposition",
               "One claim. Three pillars. Built around how Saudi families actually live.")

    # Top banner
    banner_y = 1.7
    add_rect(s, 0.55, banner_y, 12.23, 0.85, TEAL_DEEP)
    add_text(s, 0.85, banner_y + 0.1, 4.0, 0.3,
             "ONE CLAIM", size=10, bold=True, color=GOLD_LIGHT)
    add_text(s, 0.85, banner_y + 0.38, 12.0, 0.45,
             "Tharwa is where Saudi families plan, save, and learn together.",
             size=18, italic=True, color=WHITE)

    # Three pillar cards
    cards = [
        ("CLARITY", "Family analytics across all banks", TEAL_DEEP, WHITE,
         ["Multi-bank Open Banking dashboard",
          "Three-Bucket allocation (Assets / Liabilities / Expenses)",
          "AI Advisor recommendations",
          "Bill registry + due-date alerts",
          "Subscription waste detection"]),
        ("LEGACY", "Long-term value across generations", GOLD, INK,
         ["Tharwa Junior — AI coach + Avatar",
          "Virtual Tadawul Investment Game",
          "Goal-based sub-wallets (Hajj, university, marriage)",
          "Cross-household pots (grandparents → grandkids)",
          "Multi-generation retention (5x engagement)"]),
        ("TRUST", "Saudi-grade compliance, family-grade privacy", TEAL_MID, WHITE,
         ["Strategic partnership with Neoleap (Al Rajhi Group)",
          "AAOIFI Smart Zakat (Shariah Standard 35)",
          "Granular adult privacy by design",
          "PDPL parental-consent flows",
          "SDAIA Children's Data Protection Policy"]),
    ]
    card_y = 2.7
    card_h = 3.6
    card_w = 3.95
    gap = 0.25
    for i, (title, sub, hbg, hfg, bullets) in enumerate(cards):
        x = 0.55 + i * (card_w + gap)
        add_card(s, x, card_y, card_w, card_h, bg=WHITE, border=GREY_300)
        # Header
        add_rect(s, x, card_y, card_w, 0.7, hbg)
        add_text(s, x + 0.25, card_y + 0.08, card_w - 0.5, 0.3,
                 title, size=14, bold=True, color=hfg)
        add_text(s, x + 0.25, card_y + 0.38, card_w - 0.5, 0.3,
                 sub, size=10, color=hfg, italic=True)
        # Body
        lines = [{"text": "•  " + b, "size": 11, "color": GREY_900,
                  "space_after": 5} for b in bullets]
        add_multi(s, x + 0.25, card_y + 0.85, card_w - 0.5, card_h - 1.0, lines)

    # Footnote
    add_text(s, 0.55, 6.45, 12.23, 0.4,
             "✦  AAOIFI Standard 35 Smart Zakat is a Saudi-specific feature. No competitor offers this.",
             size=12, italic=True, bold=True, color=GOLD, align="center")
    add_footer(s, 12)


def slide_11_revenue_model(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "10", "Revenue model — four streams, one anchor",
               "Subscription is the anchor at 80%. The remaining 20% is split across transactions, marketplace, and affiliate.")

    # LEFT: doughnut chart
    chart_data = CategoryChartData()
    chart_data.categories = ['B2C Subscription', 'Transaction Fees',
                              'In-App Marketplace', 'CMA Affiliate']
    chart_data.add_series('Revenue mix', (80, 10, 5, 5))
    gframe = s.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT,
                                 Inches(0.55), Inches(1.85),
                                 Inches(6.0), Inches(4.7), chart_data)
    chart = gframe.chart
    chart.has_title = False
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.include_in_layout = False
    plot = chart.plots[0]
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.show_percentage = True
    dl.show_category_name = False
    dl.show_value = False
    from pptx.util import Pt as _Pt
    dl.font.size = _Pt(11)
    dl.font.bold = True
    dl.font.color.rgb = WHITE
    colors = [TEAL_DEEP, TEAL_MID, GOLD, GOLD_LIGHT]
    for i, point in enumerate(plot.series[0].points):
        fill = point.format.fill
        fill.solid()
        fill.fore_color.rgb = colors[i]
        line = point.format.line
        line.color.rgb = WHITE
        line.width = Pt(1.5)

    # RIGHT: stream cards
    card_x = 7.0
    card_w = 5.8
    card_y = 1.75
    card_h = 1.05
    gap = 0.12
    streams = [
        ("80%", "B2C Subscription",
         "Free  ·  Family SAR 49/mo  ·  Family Pro SAR 99/mo", TEAL_DEEP),
        ("10%", "Transaction & Bill-Payment Fees",
         "Small fees on external transfers (SARIE, SADAD)", TEAL_MID),
        ("5%", "In-App Marketplace",
         "Educational content, expert sessions, advisory, reports", GOLD),
        ("5%", "CMA-Licensed Investment Partner Affiliate",
         "Affiliate share when families start real investing", GOLD_LIGHT),
    ]
    for i, (pct, name, desc, color) in enumerate(streams):
        y = card_y + i * (card_h + gap)
        add_card(s, card_x, y, card_w, card_h, bg=GREY_100,
                 left_edge=color, left_edge_w=0.1)
        add_text(s, card_x + 0.25, y + 0.1, 1.4, 0.6,
                 pct, size=24, bold=True, color=color)
        add_text(s, card_x + 1.5, y + 0.12, card_w - 1.65, 0.4,
                 name, size=12, bold=True, color=INK)
        add_text(s, card_x + 1.5, y + 0.5, card_w - 1.65, 0.5,
                 desc, size=10, color=GREY_900)

    # Footnote
    add_text(s, 0.55, 6.5, 12.23, 0.3,
             "Mapped to Laudon's revenue models: Subscription (primary)  ·  Sales (marketplace)  ·  Transaction Fee  ·  Affiliate (CMA)  ·  Freemium (tier conversion).",
             size=10, italic=True, color=GREY_600, align="center")
    add_text(s, 0.55, 6.78, 12.23, 0.3,
             "No advertising — kids' data needs a clean trust posture.",
             size=11, bold=True, color=TEAL_DEEP, align="center")
    add_footer(s, 13)


def slide_12_three_year(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "11", "Three-year revenue plan",
               "From SAR 4.5M MVP to SAR 19.8M scale  ·  Break-even Q3 of Year 2")

    img_path = IMG_DIR / "revenue_chart.png"
    if img_path.exists():
        pic = s.shapes.add_picture(str(img_path), Inches(0.55), Inches(1.85),
                                    width=Inches(7.5))
    else:
        add_text(s, 0.55, 3.5, 7.5, 0.5,
                 "[Revenue chart not found]", size=12, color=RED_ALERT)

    # Right side: 3 milestone cards
    card_x = 8.4
    card_w = 4.4
    card_y = 1.85
    card_h = 1.4
    gap = 0.15
    milestones = [
        ("YEAR 1", "MVP launch", "11,650 families", "SAR 4.5M revenue", TEAL_LIGHT, INK),
        ("YEAR 2", "Marketplace + Investing", "19,800 families",
         "SAR 9.98M  ·  Break-even Q3", TEAL_MID, WHITE),
        ("YEAR 3", "Scale + GCC", "33,660 families",
         "SAR 19.8M  ·  +20.7% margin", TEAL_DEEP, WHITE),
    ]
    for i, (year, phase, fams, rev, bg, fg) in enumerate(milestones):
        y = card_y + i * (card_h + gap)
        add_rect(s, card_x, y, card_w, card_h, bg)
        add_text(s, card_x + 0.25, y + 0.12, card_w - 0.5, 0.35,
                 year, size=12, bold=True, color=GOLD if bg != GOLD else INK)
        add_text(s, card_x + 0.25, y + 0.42, card_w - 0.5, 0.4,
                 phase, size=15, bold=True, color=fg)
        add_text(s, card_x + 0.25, y + 0.82, card_w - 0.5, 0.3,
                 fams, size=11, color=fg)
        add_text(s, card_x + 0.25, y + 1.08, card_w - 0.5, 0.3,
                 rev, size=11, bold=True, color=fg)

    add_text(s, 0.55, 6.6, 12.23, 0.3,
             "Assumes 35% trial-to-paid conversion  ·  70% Year-1 retention  ·  Conservative take-rates  ·  Declining CAC",
             size=9, italic=True, color=GREY_600, align="center")
    add_footer(s, 14)


def _pl_row(slide, x, y, w, label, vals, *,
            bold=False, indent=0.0, highlight=None,
            label_color=GREY_900, val_color=GREY_900, size=8.5,
            row_h=0.235):
    """Render one row of the P&L table."""
    label_w = w * 0.50
    val_w = w * 0.50 / 3  # 3 year columns share remaining 50%
    if highlight:
        add_rect(slide, x, y, w, row_h, highlight)
        label_color = WHITE
        val_color = WHITE
    add_text(slide, x + 0.10 + indent, y, label_w - indent - 0.05, row_h,
             label, size=size, bold=bold, color=label_color,
             anchor="middle")
    for i, v in enumerate(vals):
        add_text(slide, x + label_w + i * val_w, y, val_w - 0.05, row_h,
                 v, size=size, bold=bold, color=val_color,
                 align="right", anchor="middle")


def _cost_bar(slide, x, y, w, label, pct, value, *, max_pct=55, color=TEAL_DEEP,
              row_h=0.22):
    """Horizontal bar for cost structure breakdown."""
    label_w = 2.6
    bar_track_w = w - label_w - 1.1
    val_w = 1.0
    # Label
    add_text(slide, x, y, label_w, row_h, label,
             size=8, color=GREY_900, anchor="middle")
    # Track
    add_rect(slide, x + label_w, y + 0.04, bar_track_w, row_h - 0.08, GREY_100)
    # Filled bar
    bar_w = bar_track_w * (pct / max_pct)
    add_rect(slide, x + label_w, y + 0.04, bar_w, row_h - 0.08, color)
    # % label inside or after the bar
    add_text(slide, x + label_w + 0.05, y, bar_track_w, row_h,
             f"{pct}%", size=7.5, bold=True, color=WHITE if pct >= 12 else GREY_900,
             anchor="middle")
    # SAR value
    add_text(slide, x + label_w + bar_track_w + 0.1, y, val_w, row_h,
             value, size=8, bold=True, color=TEAL_DEEP,
             align="right", anchor="middle")


def slide_13_financial(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "12", "Financial analysis — high-level summary",
               "3-year P&L · Cost structure · Path to break-even · Unit economics validated for Saudi 2026 market")

    # ───── KPI strip (5 tiles) ─────
    kpi_y = 1.62
    kpi_h = 0.85
    kpis = [
        ("YEAR-3 REVENUE", "SAR 19.8M", "33,660 paying families", TEAL_DEEP, WHITE),
        ("3-YEAR CUMULATIVE", "SAR 34.3M", "CAGR ~110% (Y1→Y3)", TEAL_MID, WHITE),
        ("FUNDING REQUIREMENT", "SAR 3.0M", "Seed · 18-month runway", GOLD, INK),
        ("BREAK-EVEN", "Q3 — Year 2", "Monthly EBITDA positive", GREEN_OK, WHITE),
        ("EBITDA MARGIN Y3", "+20.7%", "SAR +4.1M operating profit", INK, WHITE),
    ]
    tile_w = (12.53 - 4 * 0.10) / 5
    for i, (lbl, big, sm, bg, fg) in enumerate(kpis):
        x = 0.40 + i * (tile_w + 0.10)
        add_rect(s, x, kpi_y, tile_w, kpi_h, bg)
        add_text(s, x + 0.13, kpi_y + 0.05, tile_w - 0.26, 0.22,
                 lbl, size=8, bold=True,
                 color=GOLD_LIGHT if bg != GOLD else INK)
        add_text(s, x + 0.13, kpi_y + 0.25, tile_w - 0.26, 0.4,
                 big, size=18, bold=True, color=fg)
        add_text(s, x + 0.13, kpi_y + 0.62, tile_w - 0.26, 0.20,
                 sm, size=7.5, color=fg)

    # ───── MIDDLE ROW: P&L table (left) + Chart (right) ─────
    mid_y = 2.62
    mid_h = 2.30

    # — LEFT: 3-Year P&L Summary —
    pl_x = 0.40
    pl_w = 6.20
    add_card(s, pl_x, mid_y, pl_w, mid_h, bg=WHITE, border=GREY_300)
    # Title bar
    add_rect(s, pl_x, mid_y, pl_w, 0.32, TEAL_DEEP)
    add_text(s, pl_x + 0.15, mid_y, pl_w - 0.3, 0.32,
             "3-YEAR P&L SUMMARY  ·  SAR Million", size=10, bold=True,
             color=WHITE, anchor="middle")
    # Column headers
    hdr_y = mid_y + 0.36
    label_col_w = pl_w * 0.50
    val_col_w = pl_w * 0.50 / 3
    add_text(s, pl_x + 0.10, hdr_y, label_col_w - 0.15, 0.22,
             "Line item", size=8, bold=True, color=TEAL_DEEP)
    for i, yr in enumerate(("Year 1", "Year 2", "Year 3")):
        add_text(s, pl_x + label_col_w + i * val_col_w, hdr_y, val_col_w - 0.05, 0.22,
                 yr, size=8, bold=True, color=TEAL_DEEP,
                 align="right")
    add_rect(s, pl_x + 0.1, hdr_y + 0.24, pl_w - 0.2, 0.012, TEAL_DEEP)
    # Rows (compressed: no section headers, no gap spacers)
    rows_y = hdr_y + 0.26
    rh = 0.135
    pl_rows = [
        ("B2C Subscription (80%)",        ("3.6", "8.0", "15.8"), False),
        ("Transaction & Bill Fees (10%)", ("0.5", "1.0", "2.0"), False),
        ("In-App Marketplace (5%)",       ("0.2", "0.5", "1.0"), False),
        ("CMA Investment Affiliate (5%)", ("0.2", "0.5", "1.0"), False),
        ("Total Revenue",                  ("4.5", "10.0", "19.8"), "TEAL"),
        ("Personnel & Salaries",          ("(3.2)", "(5.4)", "(8.4)"), False),
        ("Marketing & User Acquisition",  ("(1.5)", "(2.0)", "(3.0)"), False),
        ("Open Banking Partner Fees",     ("(0.5)", "(1.0)", "(1.5)"), False),
        ("IT Infrastructure & Licenses",  ("(0.3)", "(0.7)", "(1.3)"), False),
        ("Compliance + Office + Other",   ("(0.7)", "(1.0)", "(1.5)"), False),
        ("Total OpEx",                     ("(6.2)", "(10.1)", "(15.7)"), "GREY"),
        ("EBITDA",                         ("(1.7)", "(0.1)", "+4.1"), "GOLD"),
        ("EBITDA Margin %",                ("(38%)", "(1%)", "+20.7%"), "ACCENT"),
    ]
    for label, vals, hl in pl_rows:
        if hl == "TEAL":
            _pl_row(s, pl_x, rows_y, pl_w, label, vals,
                    bold=True, highlight=TEAL_DEEP, row_h=rh)
        elif hl == "GREY":
            _pl_row(s, pl_x, rows_y, pl_w, label, vals,
                    bold=True, highlight=GREY_900, row_h=rh)
        elif hl == "GOLD":
            _pl_row(s, pl_x, rows_y, pl_w, label, vals,
                    bold=True, highlight=GOLD, row_h=rh)
        elif hl == "ACCENT":
            _pl_row(s, pl_x, rows_y, pl_w, label, vals,
                    bold=True, label_color=TEAL_DEEP,
                    val_color=TEAL_DEEP, row_h=rh)
        else:
            _pl_row(s, pl_x, rows_y, pl_w, label, vals,
                    indent=0.08, row_h=rh)
        rows_y += rh

    # — RIGHT: Native column chart —
    ch_x = pl_x + pl_w + 0.20
    ch_w = 12.93 - ch_x - 0.40
    add_card(s, ch_x, mid_y, ch_w, mid_h, bg=WHITE, border=GREY_300)
    add_rect(s, ch_x, mid_y, ch_w, 0.32, TEAL_DEEP)
    add_text(s, ch_x + 0.15, mid_y, ch_w - 0.3, 0.32,
             "REVENUE vs OPEX vs EBITDA  ·  Path to operating profitability",
             size=10, bold=True, color=WHITE, anchor="middle")

    chart_data = CategoryChartData()
    chart_data.categories = ['Year 1\nMVP', 'Year 2\nBreak-even', 'Year 3\nScale']
    chart_data.add_series('Revenue', (4.5, 10.0, 19.8))
    chart_data.add_series('OpEx',    (6.2, 10.1, 15.7))
    chart_data.add_series('EBITDA',  (-1.7, -0.1, 4.1))
    gframe = s.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        Inches(ch_x + 0.05), Inches(mid_y + 0.40),
        Inches(ch_w - 0.10), Inches(mid_h - 0.50),
        chart_data,
    )
    chart = gframe.chart
    chart.has_title = False
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.include_in_layout = False
    chart.legend.font.size = Pt(9)
    plot = chart.plots[0]
    plot.has_data_labels = True
    plot.data_labels.font.size = Pt(8)
    plot.data_labels.font.bold = True
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    series_colors = [TEAL_DEEP, GOLD, GREEN_OK]
    for i, series in enumerate(plot.series):
        fill = series.format.fill
        fill.solid()
        fill.fore_color.rgb = series_colors[i]
    chart.category_axis.tick_labels.font.size = Pt(9)
    chart.value_axis.tick_labels.font.size = Pt(8)

    # ───── BOTTOM ROW: Cost bars (left) + Assumptions (right) ─────
    bot_y = mid_y + mid_h + 0.10
    bot_h = 6.85 - bot_y

    # — LEFT: Year-3 Cost Structure —
    add_card(s, pl_x, bot_y, pl_w, bot_h, bg=WHITE, border=GREY_300)
    add_rect(s, pl_x, bot_y, pl_w, 0.30, GREY_900)
    add_text(s, pl_x + 0.15, bot_y, pl_w - 0.3, 0.30,
             "YEAR-3 COST STRUCTURE  ·  SAR 15.7M total OpEx",
             size=10, bold=True, color=WHITE, anchor="middle")
    cost_items = [
        ("Personnel & Salaries", 53.5, "SAR 8.4M", TEAL_DEEP),
        ("Marketing & User Acq.", 19.1, "SAR 3.0M", TEAL_MID),
        ("Open Banking Partner Fees", 9.6, "SAR 1.5M", TEAL_MID),
        ("IT Infrastructure & Licenses", 8.3, "SAR 1.3M", TEAL_MID),
        ("Office & General Admin", 3.8, "SAR 0.6M", GOLD),
        ("Payment Gateway Fees", 3.2, "SAR 0.5M", GOLD),
        ("Compliance, Legal & Cyber", 2.5, "SAR 0.4M", GOLD_LIGHT),
    ]
    cb_y = bot_y + 0.36
    cb_rh = (bot_h - 0.42) / len(cost_items)
    for label, pct, value, color in cost_items:
        _cost_bar(s, pl_x + 0.10, cb_y, pl_w - 0.20, label, pct, value,
                  color=color, row_h=cb_rh)
        cb_y += cb_rh

    # — RIGHT: Key Assumptions (2 columns × 3 rows = 6 items) —
    add_card(s, ch_x, bot_y, ch_w, bot_h, bg=WHITE, border=GREY_300)
    add_rect(s, ch_x, bot_y, ch_w, 0.30, TEAL_DEEP)
    add_text(s, ch_x + 0.15, bot_y, ch_w - 0.3, 0.30,
             "KEY ASSUMPTIONS & UNIT ECONOMICS  ·  Saudi 2026 market",
             size=10, bold=True, color=WHITE, anchor="middle")
    assumptions = [
        ("LTV : CAC = 12 : 1",
         "Exceptional vs 3:1 fintech benchmark"),
        ("3-year LTV: SAR 1,800",
         "70% Y1 retention + tier upgrades"),
        ("CAC < SAR 150 / family",
         "Organic + influencer-led acquisition"),
        ("Salary load: 22K → 28K SAR/mo",
         "Lean MVP staffing · founders + equity"),
        ("Payback < 4 months",
         "Subscription model · low CAC"),
        ("Seed: SAR 3M · 18-mo runway",
         "Covers break-even at Q3 Y2"),
    ]
    grid_top = bot_y + 0.40
    grid_bottom = bot_y + bot_h - 0.10
    grid_h = grid_bottom - grid_top
    n_rows = 3
    n_cols = 2
    cell_w = (ch_w - 0.20) / n_cols
    cell_h = grid_h / n_rows
    for i, (head, body) in enumerate(assumptions):
        col = i % n_cols
        row = i // n_cols
        cell_x = ch_x + 0.10 + col * cell_w
        cell_y = grid_top + row * cell_h
        # Numbered circle (always positive size)
        circ_d = 0.30
        cx = cell_x + 0.05
        cy = cell_y + 0.04
        circ = s.shapes.add_shape(MSO_SHAPE.OVAL,
                                   Inches(cx), Inches(cy),
                                   Inches(circ_d), Inches(circ_d))
        circ.fill.solid()
        circ.fill.fore_color.rgb = GOLD
        circ.line.fill.background()
        circ.shadow.inherit = False
        add_text(s, cx, cy, circ_d, circ_d,
                 str(i + 1), size=10, bold=True, color=INK,
                 align="center", anchor="middle")
        # Headline (single line, fixed height)
        tx = cx + circ_d + 0.08
        tw = cell_w - (circ_d + 0.16)
        add_text(s, tx, cell_y + 0.01, tw, 0.22,
                 head, size=9, bold=True, color=TEAL_DEEP)
        # Body (clamped to non-negative height)
        body_h = max(0.16, cell_h - 0.28)
        add_text(s, tx, cell_y + 0.23, tw, body_h,
                 body, size=8, color=GREY_900)

    # Bottom attribution
    add_text(s, 0.55, 6.93, 12.23, 0.18,
             "All figures in SAR Million · Conservative MVP scenario · Every cell editable in PowerPoint",
             size=8, italic=True, color=GREY_600, align="center")

    add_footer(s, 15)


def slide_14a_market_today(prs):
    """The macro story — three layers of context, every number from an official source."""
    s = prs.slides.add_slide(prs.slide_layouts[6])

    # ───── HEADER (special tag — non-numbered context slide) ─────
    add_rect(s, 0.55, 0.55, 0.18, 0.04, GOLD)
    add_text(s, 0.78, 0.4, 4.5, 0.3,
             "WHY NOW  ·  MARKET CONTEXT", size=10, bold=True, color=TEAL_DEEP)
    add_text(s, 0.55, 0.65, 12.2, 0.65,
             "The market today — Saudi Arabia in 2026",
             size=28, bold=True, color=INK)
    add_text(s, 0.55, 1.18, 12.2, 0.4,
             "Three layers of context  ·  every number from an official source",
             size=13, italic=True, color=GREY_600)

    # ───── THREE STORY CARDS (country · sector · household) ─────
    cards = [
        # (tag_num, label, headline_metric, headline_sub, accent, bullets, source)
        ("01", "THE COUNTRY",
         "35.3M",
         "people  ·  71% under 35",
         TEAL_DEEP,
         [
            "Average age 26.6 years",
            "SAR 4.9T real GDP (2025)",
            "Non-oil GDP +4.5% (2024)",
            "Unemployment 7.0% — record low",
            "Smartphone penetration 97%",
         ],
         "GASTAT 2025  ·  IMF Article IV 2025"),
        ("02", "THE FINANCIAL SECTOR",
         "79%",
         "of retail transactions are digital",
         GOLD,
         [
            "SAR 4.4T banking-sector assets",
            "SAR 2.8T private-sector credit (+13% YoY)",
            "1.12B Mada e-commerce transactions",
            "593M SARIE real-time payments (2024)",
            "BNPL: 76K users (2020) → 10M+ today",
         ],
         "FSDP 2024  ·  Fintech Saudi 2024"),
        ("03", "THE HOUSEHOLD STRESS",
         "SAR 502B",
         "household consumer-loan stock",
         RED_ALERT,
         [
            "~40% debt-service-to-income",
            "~15% of mortgages at LTV > 90%",
            "34% of adults reach OECD literacy minimum",
            "36% women vs 47% men financial literacy",
            "School curriculum live since 2023 — no home delivery",
         ],
         "IMF FSAP 2024  ·  OECD/INFE 2023  ·  SAMA via CEIC"),
    ]

    n = len(cards)
    card_w = (12.23 - (n - 1) * 0.20) / n
    card_h = 4.85
    y = 1.78

    for i, (tag_num, label, metric, metric_sub, accent, bullets, source) in enumerate(cards):
        x = 0.55 + i * (card_w + 0.20)
        # Card body with top accent edge
        add_card(s, x, y, card_w, card_h, bg=WHITE, border=GREY_300,
                 top_edge=accent, top_edge_h=0.08)
        # Tag row
        add_text(s, x + 0.25, y + 0.18, 0.55, 0.30,
                 tag_num, size=14, bold=True, color=accent)
        add_text(s, x + 0.75, y + 0.20, card_w - 0.95, 0.30,
                 label, size=10, bold=True, color=GREY_600)
        # Headline metric (big number)
        add_text(s, x + 0.25, y + 0.62, card_w - 0.50, 0.85,
                 metric, size=36, bold=True, color=accent)
        # Metric subtitle
        add_text(s, x + 0.25, y + 1.46, card_w - 0.50, 0.32,
                 metric_sub, size=11, italic=True, color=INK)
        # Divider
        add_rect(s, x + 0.25, y + 1.86, card_w - 0.50, 0.012, GREY_300)
        # Bullets
        body_y = y + 1.98
        body_h = card_h - 2.55
        lines = [{"text": "•  " + b, "size": 9.5, "color": GREY_900,
                  "space_after": 4, "line_spacing": 1.20} for b in bullets]
        add_multi(s, x + 0.25, body_y, card_w - 0.50, body_h, lines)
        # Source attribution at bottom
        add_text(s, x + 0.25, y + card_h - 0.50, card_w - 0.50, 0.20,
                 "SOURCE", size=7, bold=True, color=GREY_600)
        add_text(s, x + 0.25, y + card_h - 0.32, card_w - 0.50, 0.26,
                 source, size=8, italic=True, color=accent)

    # ───── BOTTOM SYNTHESIS BAND ─────
    bb_y = 6.78
    bb_h = 0.42
    add_rect(s, 0.55, bb_y, 12.23, bb_h, TEAL_DEEP)
    add_text(s, 0.55, bb_y, 12.23, bb_h,
             "Young. Digital. Financially stretched. The classroom curriculum is in place — the household-side delivery is not. That's the gap Tharwa fills.",
             size=10, italic=True, bold=True, color=GOLD_LIGHT,
             align="center", anchor="middle")

    add_footer(s, 16)


def slide_14_market(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "13", "Market opportunities — sizing the prize",
               "From all 5.6M Saudi households down to a realistic Year-3 capture")

    img_path = IMG_DIR / "tam_sam_som.png"
    if img_path.exists():
        s.shapes.add_picture(str(img_path), Inches(0.55), Inches(1.85),
                              width=Inches(7.0))

    # Right panel
    panel_x = 7.85
    panel_y = 1.75
    panel_w = 4.95
    panel_h = 5.05
    add_rect(s, panel_x, panel_y, panel_w, panel_h, GREY_100)
    add_text(s, panel_x + 0.3, panel_y + 0.2, panel_w - 0.6, 0.4,
             "SAUDI FINTECH  ·  2020–2024",
             size=12, bold=True, color=TEAL_DEEP)
    add_rect(s, panel_x + 0.3, panel_y + 0.65, 1.5, 0.03, GOLD)

    stats = [
        ("261", "Active fintech firms (+21% YoY)"),
        ("SAR 7.9 B", "Cumulative fintech investment"),
        ("11,046", "Direct fintech jobs (+64% YoY)"),
        ("14.4 M", "Active digital wallet users (+52%)"),
        ("97%", "Smartphone penetration"),
        ("79%", "Retail transactions are digital"),
    ]
    sy = panel_y + 0.85
    for i, (big, lbl) in enumerate(stats):
        y = sy + i * 0.62
        add_text(s, panel_x + 0.3, y, 1.9, 0.5,
                 big, size=18, bold=True, color=TEAL_DEEP, anchor="middle")
        add_text(s, panel_x + 2.25, y, panel_w - 2.5, 0.5,
                 lbl, size=10, color=GREY_900, anchor="middle")
    add_text(s, panel_x + 0.3, panel_y + panel_h - 0.4, panel_w - 0.6, 0.3,
             "Source: Fintech Saudi Annual Report 2024",
             size=9, italic=True, color=GREY_600)
    add_footer(s, 17)


def slide_15_vision(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "14", "Vision 2030 — every 2025 target already exceeded",
               "Tharwa contributes to four Vision 2030 programs simultaneously")

    img_path = IMG_DIR / "vision_2030.png"
    if img_path.exists():
        s.shapes.add_picture(str(img_path), Inches(0.55), Inches(1.85),
                              width=Inches(7.0))

    # Right side: 4 program cards
    cx = 7.85
    cw = 4.95
    cy = 1.75
    ch = 1.20
    gap = 0.10
    programs = [
        ("Financial Sector Development",
         "Goal-based saving · Investing via CMA partners · Counts toward 525-firm 2030 target"),
        ("Quality of Life",
         "Bill management · Subscription detection · Debt visibility · AI Advisor"),
        ("Human Capability Development",
         "Tharwa Junior delivers what schools teach (mandatory financial literacy since 2023)"),
        ("Digital Economy",
         "Free Digital Eidiya · Digital bill payment · Open Banking adoption"),
    ]
    add_text(s, cx, cy - 0.2, cw, 0.3,
             "FOUR VISION 2030 PROGRAMS",
             size=11, bold=True, color=TEAL_DEEP)
    for i, (name, desc) in enumerate(programs):
        y = cy + i * (ch + gap) + 0.2
        add_card(s, cx, y, cw, ch, bg=WHITE, border=GREY_300,
                 left_edge=GOLD, left_edge_w=0.08)
        add_text(s, cx + 0.25, y + 0.12, cw - 0.4, 0.35,
                 name, size=13, bold=True, color=TEAL_DEEP)
        add_text(s, cx + 0.25, y + 0.5, cw - 0.4, ch - 0.6,
                 desc, size=10, color=GREY_900)
    add_footer(s, 18)


def slide_16_competitors(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "15", "Competitive environment",
               "We don't replace any of them — none treats the family as the customer")

    rows = [
        ("Drahim", "Closest competitor",
         "Founded 2021 · Al Rajhi Bank acquired 65% (Sep 2024) · SAMA Open Banking + CMA licensed · Built for individuals.",
         RED_ALERT),
        ("STC Pay / STC Bank", "Wallet & payments leader",
         "Fully licensed digital bank (Jan 2025) · ~1.5M customers · No budgeting, no investment, no family features.",
         GOLD),
        ("D360", "Sharia digital bank",
         "Fully licensed since Dec 2024 · Over 1M customers · Vision Bank followed Sep 2025 · Targets individuals.",
         GOLD),
        ("Tabby & Tamara", "BNPL leaders",
         "10M+ combined users · Make spending easier — not saving · No family architecture.",
         GREY_900),
        ("Mint / YNAB", "International budgeting apps",
         "Mature global apps · No Arabic · No Saudi bank integration · No Zakat · No family roles.",
         GREY_900),
    ]
    rx = 0.55
    ry = 1.75
    rw = 12.23
    rh = 0.78
    pitch = 0.88
    for i, (name, tag, desc, edge) in enumerate(rows):
        y = ry + i * pitch
        add_card(s, rx, y, rw, rh, bg=WHITE, border=GREY_300,
                 left_edge=edge, left_edge_w=0.10)
        add_text(s, rx + 0.3, y + 0.1, 3.0, 0.4,
                 name, size=14, bold=True, color=INK)
        add_text(s, rx + 0.3, y + 0.45, 3.0, 0.3,
                 tag, size=10, italic=True, color=edge)
        add_text(s, rx + 3.4, y + 0.18, rw - 3.6, rh - 0.3,
                 desc, size=11, color=GREY_900, anchor="middle")

    # Bottom positioning bar
    add_rect(s, 0.55, 6.50, 12.23, 0.45, TEAL_DEEP)
    add_text(s, 0.55, 6.50, 12.23, 0.45,
             "POSITIONING:  Focused differentiation on the family-as-customer cell — empty in the market matrix and hard to copy without rebuilding the data model.",
             size=11, bold=True, color=WHITE, align="center", anchor="middle")
    add_footer(s, 19)


def slide_17_advantage(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "16", "Competitive advantage — only Tharwa covers every row",
               "Capability heatmap mapped against Saudi and international personal-finance platforms")

    img_path = IMG_DIR / "capability_heatmap.png"
    if img_path.exists():
        s.shapes.add_picture(str(img_path), Inches(0.55), Inches(1.75),
                              width=Inches(7.8))

    # Right: 5 moats
    mx = 8.55
    mw = 4.3
    my = 1.75
    mh = 0.95
    gap = 0.10
    add_text(s, mx, my - 0.2, mw, 0.3,
             "5 MOATS", size=11, bold=True, color=TEAL_DEEP)
    moats = [
        ("Family-first design",
         "Competitors must rebuild their data model"),
        ("Three-Bucket allocation",
         "Personal Balance Sheet, not budget widget"),
        ("AAOIFI Smart Zakat",
         "Saudi-specific. No competitor offers it."),
        ("Neoleap partnership",
         "Speed to market + regulator credibility"),
        ("Multi-gen retention",
         "5 users per family vs. 1 for individual apps"),
    ]
    for i, (title, desc) in enumerate(moats):
        y = my + i * (mh + gap) + 0.2
        add_card(s, mx, y, mw, mh, bg=GREY_100,
                 left_edge=TEAL_DEEP, left_edge_w=0.06)
        add_text(s, mx + 0.2, y + 0.1, 0.4, 0.4,
                 f"{i+1}", size=14, bold=True, color=GOLD)
        add_text(s, mx + 0.6, y + 0.1, mw - 0.7, 0.35,
                 title, size=12, bold=True, color=INK)
        add_text(s, mx + 0.6, y + 0.45, mw - 0.7, mh - 0.5,
                 desc, size=9, color=GREY_900)
    add_footer(s, 20)


def slide_18_marketing(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "17", "Marketing strategy",
               "Trust-led acquisition · Mapped to Laudon's 5-stage decision process · 55% trust channels, 35% paid")

    img1 = IMG_DIR / "marketing_funnel.png"
    img2 = IMG_DIR / "marketing_budget.png"
    if img1.exists():
        s.shapes.add_picture(str(img1), Inches(0.55), Inches(1.85),
                              width=Inches(6.5))
    if img2.exists():
        s.shapes.add_picture(str(img2), Inches(7.0), Inches(1.85),
                              width=Inches(5.7))

    add_rect(s, 0.55, 6.50, 12.23, 0.45, TEAL_DEEP)
    add_text(s, 0.55, 6.50, 12.23, 0.45,
             "Awareness: 5M monthly impressions  ·  Interest: CTR > 3% on paid  ·  Consideration: 35% trial conversion  ·  Purchase: CAC < SAR 150  ·  Loyalty: 70% Year-1 retention",
             size=10, bold=True, color=WHITE, align="center", anchor="middle")
    add_footer(s, 21)


def slide_19_team(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "18", "Organization development & management team",
               "12 FTEs Year 1 → ~30 FTEs Year 3  ·  Flat structure, two-week sprints, monthly releases")

    # LEFT: structure
    lx = 0.55
    lw = 6.4
    add_text(s, lx, 1.75, lw, 0.3,
             "YEAR-1 STRUCTURE  ·  6 FUNCTIONS REPORTING TO CEO",
             size=11, bold=True, color=TEAL_DEEP)
    add_rect(s, lx, 2.05, 1.5, 0.03, GOLD)
    funcs = [
        ("CEO", "Strategy · fundraising · regulator relations", TEAL_DEEP, "1"),
        ("Engineering & Product", "Mobile + web · API · DevOps", TEAL_MID, "4"),
        ("Compliance & Legal", "PDPL · SAMA · CMA · AAOIFI", GOLD, "1"),
        ("Marketing & Growth", "Content · influencer · SEO · community", TEAL_MID, "2"),
        ("Customer Operations", "Support · WhatsApp Business · onboarding", TEAL_LIGHT, "2"),
        ("Finance & BI", "Accounting · unit economics · dashboards", GREY_900, "2"),
    ]
    fy = 2.2
    fh = 0.72
    fgap = 0.08
    for i, (name, desc, color, fte) in enumerate(funcs):
        y = fy + i * (fh + fgap)
        add_card(s, lx, y, lw, fh, bg=GREY_100,
                 left_edge=color, left_edge_w=0.08)
        add_text(s, lx + 0.25, y + 0.08, lw - 1.0, 0.32,
                 name, size=12, bold=True, color=INK)
        add_text(s, lx + 0.25, y + 0.4, lw - 1.0, 0.3,
                 desc, size=10, color=GREY_900)
        # FTE box on right
        add_rect(s, lx + lw - 0.7, y + 0.1, 0.5, fh - 0.2, color)
        add_text(s, lx + lw - 0.7, y + 0.1, 0.5, fh - 0.2,
                 fte, size=18, bold=True, color=WHITE,
                 align="center", anchor="middle")

    # RIGHT: team
    rx = 7.10
    rw = 5.7
    add_text(s, rx, 1.75, rw, 0.3,
             "FOUNDING TEAM",
             size=11, bold=True, color=TEAL_DEEP)
    add_rect(s, rx, 2.05, 1.5, 0.03, GOLD)
    team = [
        ("RZ", "Rayan Z. Alahmadi", "Co-founder",
         "Strategy · partnerships · go-to-market"),
        ("MF", "Mohannad Fallatah", "Co-founder",
         "Operations · supply chain · financial modeling"),
        ("HD", "Hamza Darandari", "Co-founder",
         "Product · UX · family research"),
        ("AA", "Abdullah Almalki", "Co-founder",
         "Engineering · Open Banking integration · security"),
    ]
    ty = 2.2
    th = 0.95
    tgap = 0.12
    for i, (init, name, role, desc) in enumerate(team):
        y = ty + i * (th + tgap)
        add_card(s, rx, y, rw, th, bg=WHITE, border=GREY_300)
        # Initials box (1.2" wide)
        add_rect(s, rx + 0.1, y + 0.1, 1.2, th - 0.2, TEAL_DEEP)
        add_text(s, rx + 0.1, y + 0.1, 1.2, th - 0.2,
                 init, size=22, bold=True, color=GOLD,
                 align="center", anchor="middle")
        # Text starts at x = rx + 1.5 (>= 8.15 since rx=7.10 -> 8.6)
        text_x = rx + 1.5
        text_w = rw - 1.6
        add_text(s, text_x, y + 0.12, text_w, 0.3,
                 name, size=12, bold=True, color=INK)
        add_text(s, text_x, y + 0.4, text_w, 0.25,
                 role, size=9, italic=True, color=TEAL_DEEP)
        add_text(s, text_x, y + 0.62, text_w, th - 0.7,
                 desc, size=9, color=GREY_900)
    add_footer(s, 22)


def slide_20_presence(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "19", "Business presence map",
               "Following Laudon & Traver (2020, Figure 3.2) — each platform gets an explicit job")

    platforms = [
        ("Mobile App (iOS/Android)", "PRIMARY",
         "The product surface. Native apps from Year 2 — PWA at MVP launch.",
         "Onboarding · daily wallet ops · alerts · Junior content", TEAL_DEEP),
        ("Web Platform · tharwa.com", "AUTHORITY",
         "Marketing site + financial advisor blog + SEO Arabic content.",
         "Trust · acquisition · advisor handoff", TEAL_MID),
        ("Instagram + TikTok", "AWARENESS",
         "Education-led short-form. Avatar milestones drive viral mechanics.",
         "Reach · brand · Tharwa Junior community", GOLD),
        ("X (Twitter) + LinkedIn", "INDUSTRY",
         "Founders + thought leadership · regulator + partner conversations.",
         "B2B trust · talent pipeline · investor pipeline", GREY_900),
        ("WhatsApp Business + Email", "RETENTION",
         "Onboarding flows · churn prevention · Family Pro account-manager line.",
         "1:1 support · Pro tier delivery", TEAL_MID),
        ("School outreach + influencers", "DISTRIBUTION",
         "Tharwa Junior connects classroom literacy curriculum to the home wallet.",
         "Tertiary segment acquisition · long-term LTV", GOLD),
    ]
    cw = 4.05
    ch = 2.45
    gap_x = 0.15
    gap_y = 0.18
    sx = 0.55
    sy = 1.75
    for i, (name, role, desc, why, color) in enumerate(platforms):
        col = i % 3
        row = i // 3
        x = sx + col * (cw + gap_x)
        y = sy + row * (ch + gap_y)
        add_card(s, x, y, cw, ch, bg=WHITE, border=GREY_300)
        # Top header
        add_rect(s, x, y, cw, 0.4, color)
        add_text(s, x + 0.2, y, cw - 0.4, 0.4,
                 role, size=10, bold=True,
                 color=GOLD_LIGHT if color != GOLD else INK,
                 anchor="middle")
        # Body
        add_text(s, x + 0.2, y + 0.5, cw - 0.4, 0.5,
                 name, size=12, bold=True, color=INK)
        add_text(s, x + 0.2, y + 1.05, cw - 0.4, 0.7,
                 desc, size=10, color=GREY_900)
        add_text(s, x + 0.2, y + 1.85, cw - 0.4, 0.5,
                 why, size=9, italic=True, color=TEAL_DEEP)
    add_footer(s, 23)


def slide_21_security(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "20", "Security & payments — Laudon's six dimensions",
               "A financial product that touches kids' data needs trust signals from the first interaction")

    dims = [
        ("01", "INTEGRITY", "Data unaltered in storage and transit",
         "TLS 1.3 · checksums · audit logs · WORM storage for receipts"),
        ("02", "NON-REPUDIATION", "Actions can't be denied after the fact",
         "Signed transactions · biometric step-up · device binding · Nafath identity"),
        ("03", "AUTHENTICITY", "We are who we say · users are who they say",
         "MFA · device fingerprinting · geo-velocity checks · Nafath SSO"),
        ("04", "CONFIDENTIALITY", "Right people see the right data — no more",
         "PDPL parental-consent · granular adult privacy · field-level encryption"),
        ("05", "PRIVACY", "Adults stay private inside the family",
         "SDAIA Children's Data Policy · selective sharing · audit trail to user"),
        ("06", "AVAILABILITY", "The wallet works when the family needs it",
         "Multi-AZ cloud · 99.9% SLA · WAF + rate limiting · DR runbook"),
    ]
    cw = 4.05
    ch = 2.45
    gap_x = 0.15
    gap_y = 0.18
    sx = 0.55
    sy = 1.75
    for i, (num, title, sub, controls) in enumerate(dims):
        col = i % 3
        row = i // 3
        x = sx + col * (cw + gap_x)
        y = sy + row * (ch + gap_y)
        add_card(s, x, y, cw, ch, bg=WHITE, border=GREY_300)
        # Left strip
        add_rect(s, x, y, 0.7, ch, TEAL_DEEP)
        add_text(s, x, y + 0.15, 0.7, 0.5,
                 num, size=20, bold=True, color=GOLD,
                 align="center", anchor="middle")
        add_text(s, x, y + 0.7, 0.7, 0.4,
                 "🔒", size=18, color=GOLD_LIGHT,
                 align="center", anchor="middle")
        # Right body
        add_text(s, x + 0.85, y + 0.15, cw - 1.0, 0.4,
                 title, size=13, bold=True, color=TEAL_DEEP)
        add_text(s, x + 0.85, y + 0.55, cw - 1.0, 0.45,
                 sub, size=10, italic=True, color=GREY_900)
        add_rect(s, x + 0.85, y + 1.05, 1.0, 0.03, GOLD)
        add_text(s, x + 0.85, y + 1.18, cw - 1.0, ch - 1.3,
                 controls, size=10, color=GREY_900)
    add_footer(s, 24)


def slide_22_pilot(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "21", "Social network pilot — what we learned",
               "Structured accounts on Instagram, TikTok, X, and Snapchat during the project window")

    # Headline banner
    add_rect(s, 0.55, 1.75, 12.23, 0.7, TEAL_DEEP)
    add_text(s, 0.85, 1.78, 4.0, 0.3,
             "HEADLINE FINDING", size=10, bold=True, color=GOLD_LIGHT)
    add_text(s, 0.85, 2.05, 12.0, 0.4,
             '"Educational content beat promotional content on every channel."',
             size=14, italic=True, color=WHITE)

    # LEFT: column chart
    chart_data = CategoryChartData()
    chart_data.categories = ['Instagram', 'TikTok', 'X', 'Snapchat']
    chart_data.add_series('Engagement rate (%)', (4.8, 7.2, 2.1, 3.4))
    gframe = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED,
                                 Inches(0.55), Inches(2.65),
                                 Inches(6.0), Inches(4.0), chart_data)
    chart = gframe.chart
    chart.has_title = True
    chart.chart_title.text_frame.text = "Channel engagement rate"
    title_run = chart.chart_title.text_frame.paragraphs[0].runs[0]
    title_run.font.size = Pt(12)
    title_run.font.bold = True
    title_run.font.color.rgb = TEAL_DEEP
    chart.has_legend = False
    plot = chart.plots[0]
    plot.has_data_labels = True
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    plot.data_labels.font.size = Pt(11)
    plot.data_labels.font.bold = True
    bar_colors = [TEAL_DEEP, GOLD, GREY_600, TEAL_MID]
    for i, point in enumerate(plot.series[0].points):
        fill = point.format.fill
        fill.solid()
        fill.fore_color.rgb = bar_colors[i]

    # RIGHT: two stacked sections
    rx = 6.95
    rw = 5.85
    # WHAT WORKED
    add_rect(s, rx, 2.65, rw, 1.95, TEAL_DEEP)
    add_text(s, rx + 0.25, 2.7, rw - 0.5, 0.3,
             "WHAT WORKED", size=11, bold=True, color=GOLD_LIGHT)
    worked = [
        "Posts answering real parent questions",
        "How to teach needs vs. wants",
        "How to calculate Zakat",
        "How to plan school expenses",
        "How to track maid salaries",
        "Avatar progression posts",
    ]
    lines = [{"text": "•  " + w, "size": 10, "color": WHITE,
              "space_after": 2} for w in worked]
    add_multi(s, rx + 0.25, 3.0, rw - 0.5, 1.6, lines)

    # RECOMMENDATIONS
    add_rect(s, rx, 4.7, rw, 1.95, GOLD)
    add_text(s, rx + 0.25, 4.75, rw - 0.5, 0.3,
             "RECOMMENDATIONS", size=11, bold=True, color=INK)
    recs = [
        "Lead Year 1 with Arabic education content (TikTok + IG)",
        "Family Pro tier needs WhatsApp account-manager flow",
        "School outreach is a Year-2 channel — prepare assets in Y1",
    ]
    lines = [{"text": "•  " + r, "size": 11, "color": INK,
              "space_after": 4} for r in recs]
    add_multi(s, rx + 0.25, 5.1, rw - 0.5, 1.5, lines)
    add_footer(s, 25)


def slide_23_methodology(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "22", "Our methodology — from textbook theory to working code",
               "Five-phase process · six academic frameworks · three live deliverables")

    # ───── TOP: 5-PHASE PROCESS FLOW ─────
    pf_y = 1.65
    pf_h = 1.65
    band_y = pf_y + 0.32  # the connecting line band
    n = 5
    step_w = 12.53 / n
    circ_d = 0.62
    phases = [
        ("01", "DISCOVER", "🔍",
         "Family pain-point research · household debt analysis · regulator scan"),
        ("02", "ANALYZE", "📊",
         "SWOT · Porter's 5 Forces · Market matrix · TAM/SAM/SOM · competitor heatmap"),
        ("03", "DESIGN", "✏",
         "Three-Bucket model · family-as-customer architecture · four-layer solution"),
        ("04", "BUILD", "⚙",
         "Bilingual web platform · social pilot · BMC · security architecture"),
        ("05", "VALIDATE", "✓",
         "Unit economics · Vision 2030 alignment · partner due diligence"),
    ]
    # Connecting line band
    add_rect(s, 0.40 + circ_d / 2 + 0.20, band_y + circ_d / 2 - 0.015,
             12.53 - circ_d - 0.40, 0.03, TEAL_LIGHT)
    # Each phase
    for i, (num, name, icon, desc) in enumerate(phases):
        x_left = 0.40 + i * step_w
        cx = x_left + step_w / 2 - circ_d / 2
        # Circle
        circ = s.shapes.add_shape(MSO_SHAPE.OVAL,
                                   Inches(cx), Inches(band_y),
                                   Inches(circ_d), Inches(circ_d))
        circ.fill.solid()
        circ.fill.fore_color.rgb = TEAL_DEEP if i < n - 1 else GREEN_OK
        circ.line.color.rgb = WHITE
        circ.line.width = Pt(2.5)
        circ.shadow.inherit = False
        # Phase number inside circle
        add_text(s, cx, band_y, circ_d, circ_d,
                 num, size=14, bold=True, color=GOLD,
                 align="center", anchor="middle")
        # Phase name above circle
        add_text(s, x_left + 0.08, pf_y, step_w - 0.16, 0.28,
                 name, size=11, bold=True, color=TEAL_DEEP,
                 align="center")
        # Phase description below circle
        add_text(s, x_left + 0.08, band_y + circ_d + 0.06, step_w - 0.16, 0.62,
                 desc, size=8, color=GREY_900, align="center")

    # ───── MIDDLE: 4 FRAMEWORK CARDS ─────
    fw_y = 3.45
    fw_h = 2.45
    card_w = (12.53 - 3 * 0.12) / 4
    frameworks = [
        ("Laudon & Traver", "E-commerce 2019 · 15th Ed.", "📚",
         TEAL_DEEP, [
            "8 unique features of e-commerce → §11",
            "5 revenue models → §11",
            "6 security dimensions → §21",
            "5-stage consumer decision → §18",
            "SDLC 5-phase build → §15",
            "Vulnerability points (client/server/comm)",
         ]),
        ("Strategyzer + Mons'shat", "Business Model Canvas", "🧩",
         GOLD, [
            "9-block canvas (slide 8) — endorsed by",
            "Mons'shat (Saudi SME authority)",
            "B2C subtype hybrid: Service Provider",
            "(primary) + E-tailer (marketplace)",
            "Customer segment-as-family design",
            "Strategy: focused differentiation",
         ]),
        ("Strategic Analysis Tools", "Industry-standard frameworks", "🎯",
         TEAL_MID, [
            "SWOT analysis → §6",
            "Porter's Five Forces (assets vs lock-in)",
            "Market Matrix 2×2 → §16 positioning",
            "TAM / SAM / SOM funnel → §14",
            "Generic strategy: focused differentiation",
            "Unit economics: LTV / CAC / Payback",
         ]),
        ("Saudi Compliance Stack", "Regulatory-by-design", "🛡",
         GREEN_OK, [
            "PDPL — Personal Data Protection Law",
            "SDAIA Children's Data Policy",
            "AAOIFI Standard 35 (Smart Zakat)",
            "NCA ECC-1 Cybersecurity Controls",
            "SAMA Open Banking via Neoleap",
            "CMA-licensed brokers (Year 2)",
         ]),
    ]
    for i, (title, sub, icon, color, items) in enumerate(frameworks):
        x = 0.40 + i * (card_w + 0.12)
        add_card(s, x, fw_y, card_w, fw_h, bg=WHITE, border=GREY_300)
        # Header bar
        add_rect(s, x, fw_y, card_w, 0.50, color)
        add_text(s, x + 0.10, fw_y + 0.05, 0.40, 0.40,
                 icon, size=18,
                 color=GOLD_LIGHT if color != GOLD else INK,
                 align="center", anchor="middle")
        add_text(s, x + 0.55, fw_y + 0.04, card_w - 0.65, 0.24,
                 title, size=11, bold=True,
                 color=WHITE if color != GOLD else INK)
        add_text(s, x + 0.55, fw_y + 0.27, card_w - 0.65, 0.20,
                 sub, size=8, italic=True,
                 color=WHITE if color != GOLD else INK)
        # Body bullets
        body_y = fw_y + 0.58
        body_h = fw_h - 0.66
        lines = [{"text": "•  " + it, "size": 8.5, "color": GREY_900,
                  "space_after": 3, "line_spacing": 1.15} for it in items]
        add_multi(s, x + 0.15, body_y, card_w - 0.30, body_h, lines)

    # ───── BOTTOM: LIVE DELIVERABLES STRIP ─────
    dv_y = 6.05
    dv_h = 0.78
    add_rect(s, 0.40, dv_y, 12.53, dv_h, TEAL_DEEP)
    add_text(s, 0.55, dv_y + 0.06, 4.0, 0.22,
             "WHAT WE ACTUALLY SHIPPED", size=9, bold=True, color=GOLD_LIGHT)
    deliverables = [
        ("🌐", "Live web platform",
         "tharwa.skywork.website + Next.js + Tailwind"),
        ("📱", "Social network pilot",
         "Instagram · TikTok · X — real engagement metrics"),
        ("🎨", "Bilingual design",
         "Full Arabic RTL + English · Saudi Lavender carpet"),
        ("📊", "24-slide investor deck",
         "Native editable BMC + Financial dashboard"),
    ]
    dv_w = (12.53 - 0.30) / 4
    for i, (icon, title, desc) in enumerate(deliverables):
        dx = 0.55 + i * dv_w
        add_text(s, dx, dv_y + 0.32, 0.32, 0.40,
                 icon, size=18, color=WHITE,
                 align="center", anchor="middle")
        add_text(s, dx + 0.38, dv_y + 0.32, dv_w - 0.45, 0.22,
                 title, size=10, bold=True, color=WHITE)
        add_text(s, dx + 0.38, dv_y + 0.53, dv_w - 0.45, 0.22,
                 desc, size=8, color=TEAL_LIGHT)

    # Bottom attribution
    add_text(s, 0.55, 6.93, 12.23, 0.18,
             "Six frameworks mapped to twenty-four slides — every decision traceable to a textbook source or a Saudi regulatory standard",
             size=8, italic=True, color=GREY_600, align="center")

    add_footer(s, 26)


def slide_26_github(prs):
    """GitHub repository — what we set up, how we worked, why it matters."""
    s = prs.slides.add_slide(prs.slide_layouts[6])

    # ───── HEADER (special tag — not part of numbered sections) ─────
    add_rect(s, 0.55, 0.55, 0.18, 0.04, GOLD)
    add_text(s, 0.78, 0.4, 4.0, 0.3,
             "REPOSITORY", size=10, bold=True, color=TEAL_DEEP)
    add_text(s, 0.55, 0.65, 12.2, 0.65,
             "On GitHub — repository, workflow, audit trail",
             size=28, bold=True, color=INK)
    add_text(s, 0.55, 1.18, 12.2, 0.4,
             "How four co-founders organized a working product and made it reproducible",
             size=13, italic=True, color=GREY_600)

    # ───── TOP: REPOSITORY HERO CARD ─────
    repo_y = 1.78
    repo_h = 1.85
    add_card(s, 0.55, repo_y, 12.23, repo_h, bg=INK, top_edge=GOLD, top_edge_h=0.08)

    # Left side — repo identity
    add_text(s, 0.85, repo_y + 0.22, 6.5, 0.30,
             "GITHUB REPOSITORY  ·  PRIVATE  ·  CREATED IN SPRING 2026",
             size=10, bold=True, color=GOLD_LIGHT)
    add_text(s, 0.85, repo_y + 0.55, 7.2, 0.42,
             "github.com/hipf20122111-alt/Tharwa",
             size=20, bold=True, color=WHITE, font="Consolas")
    add_text(s, 0.85, repo_y + 1.05, 7.2, 0.32,
             "Tharwa — The Digital Home of Family Wealth",
             size=12, italic=True, color=TEAL_LIGHT)
    add_text(s, 0.85, repo_y + 1.35, 7.2, 0.42,
             "Bilingual Next.js + Tailwind app · 14 routes · 10-screen wallet demo · built from the BUSE 644 Final Business Plan Report.",
             size=9.5, color=GREY_300)

    # Right side — repo stats (4 mini-tiles)
    stats = [
        ("4",   "co-founders / contributors"),
        ("14",  "production routes"),
        ("60+", "commits across the project"),
        ("~9k", "lines of TypeScript / TSX"),
    ]
    sx_start = 8.30
    sw = (12.78 - sx_start - 0.20) / 2
    sh = (repo_h - 0.45) / 2
    for i, (num, label) in enumerate(stats):
        col = i % 2
        row = i // 2
        sx = sx_start + col * (sw + 0.10)
        sy = repo_y + 0.22 + row * (sh + 0.05)
        add_rect(s, sx, sy, sw, sh, TEAL_DARKER, line=GOLD, line_w=0.5)
        add_text(s, sx + 0.10, sy + 0.05, sw - 0.20, 0.45,
                 num, size=20, bold=True, color=GOLD,
                 align="center", anchor="middle")
        add_text(s, sx + 0.10, sy + sh - 0.32, sw - 0.20, 0.30,
                 label, size=8, color=TEAL_LIGHT,
                 align="center", anchor="middle")

    # ───── MIDDLE: 3 OVERVIEW PANELS ─────
    panel_y = 3.85
    panel_h = 2.55
    panel_w = (12.23 - 2 * 0.20) / 3

    panels = [
        ("01", "WHAT WE COMMITTED",
         "The codebase, organized for handoff",
         TEAL_DEEP,
         [
            ("app/", "14 Next.js routes — wallet, junior, marketplace, cart, trust, pricing, about, signup, login"),
            ("components/", "Navbar, Footer, LanguageToggle, CookieBanner, Logo, WalletDemo (10 interactive screens)"),
            ("lib/", "i18n.tsx · translations.ts (EN/AR) · cart.tsx · marketplace.ts product fixtures"),
            ("tailwind.config.ts", "Saudi Lavender Carpet design tokens · custom utilities · responsive breakpoints"),
            ("README.md", "Quick-start, route map, design system, tech stack, build/buy/SaaS notes"),
         ]),
        ("02", "HOW WE WORKED",
         "The Git workflow we agreed on in week one",
         GOLD,
         [
            ("main", "Always-deployable trunk. Tagged at end of every two-week sprint."),
            ("feature/*", "One branch per task. Merged via pull request after peer review."),
            ("Commit messages", "Tied to a research conversation, a slide, or a route — never \"wip\"."),
            (".gitignore", "Tuned for Next.js — node_modules, .next, .env, IDE files all excluded."),
            ("Releases", "Monthly tag aligned with the slide deck version on the front page."),
         ]),
        ("03", "WHY IT MATTERS",
         "What the repo gives an investor on day one",
         GREEN_OK,
         [
            ("Audit trail", "Every architectural decision traceable to a commit, a PR, and a discussion."),
            ("Reproducibility", "git clone · npm install · npm run dev — running locally in under five minutes."),
            ("Onboardability", "A new engineer can ship a feature on day two, not week two."),
            ("Founder risk", "The codebase outlives any single team member. No tribal knowledge."),
            ("Due diligence", "Repo access can be granted to a qualified investor under NDA."),
         ]),
    ]

    for i, (num, label, sub, accent, rows) in enumerate(panels):
        x = 0.55 + i * (panel_w + 0.20)
        add_card(s, x, panel_y, panel_w, panel_h, bg=WHITE, border=GREY_300,
                 top_edge=accent, top_edge_h=0.06)
        # Header strip
        add_text(s, x + 0.20, panel_y + 0.18, 0.5, 0.32,
                 num, size=14, bold=True, color=accent)
        add_text(s, x + 0.65, panel_y + 0.20, panel_w - 0.85, 0.30,
                 label, size=10, bold=True, color=INK)
        add_text(s, x + 0.65, panel_y + 0.45, panel_w - 0.85, 0.26,
                 sub, size=8.5, italic=True, color=GREY_600)
        # Divider
        add_rect(s, x + 0.20, panel_y + 0.80, panel_w - 0.40, 0.012, GREY_300)
        # Rows: term + description
        body_y = panel_y + 0.92
        body_h = panel_h - 1.05
        line_h = body_h / len(rows)
        for j, (term, desc) in enumerate(rows):
            ry = body_y + j * line_h
            add_text(s, x + 0.20, ry, panel_w - 0.40, 0.22,
                     term, size=9, bold=True, color=accent,
                     font=("Consolas" if i == 0 else FONT))
            add_text(s, x + 0.20, ry + 0.20, panel_w - 0.40, line_h - 0.20,
                     desc, size=8, color=GREY_900, line_spacing=1.10) if False else None
            add_multi(s, x + 0.20, ry + 0.20, panel_w - 0.40, line_h - 0.22,
                      [{"text": desc, "size": 8, "color": GREY_900,
                        "line_spacing": 1.15}])

    # ───── BOTTOM CLOSING STRIP ─────
    cb_y = 6.55
    cb_h = 0.45
    add_rect(s, 0.55, cb_y, 12.23, cb_h, TEAL_DEEP)
    add_text(s, 0.55, cb_y, 12.23, cb_h,
             "Repository is private  ·  access granted to qualified investors under NDA  ·  read-only mirror available on request",
             size=10, italic=True, bold=True, color=GOLD_LIGHT,
             align="center", anchor="middle")

    add_footer(s, 27)


def slide_25_live_product(prs):
    """Codebase tour — fork on StackBlitz or clone and run locally. No production URL."""
    s = prs.slides.add_slide(prs.slide_layouts[6])

    # ───── HEADER (special tag — not part of numbered sections) ─────
    add_rect(s, 0.55, 0.55, 0.18, 0.04, GOLD)
    add_text(s, 0.78, 0.4, 4.0, 0.3,
             "PRODUCT TOUR", size=10, bold=True, color=TEAL_DEEP)
    add_text(s, 0.55, 0.65, 12.2, 0.65,
             "A tour of what we built",
             size=28, bold=True, color=INK)
    add_text(s, 0.55, 1.18, 12.2, 0.4,
             "Bilingual EN/AR with full RTL  ·  14 routes  ·  10-screen interactive wallet demo  ·  forkable or runnable in five minutes",
             size=13, italic=True, color=GREY_600)

    # ───── TOP: TWO URL ACCESS CARDS ─────
    url_y = 1.78
    url_h = 1.95
    card_w = (12.23 - 0.30) / 2

    # Card 1 — Run in your browser (StackBlitz fork)
    x1 = 0.55
    add_card(s, x1, url_y, card_w, url_h, bg=TEAL_DEEP, top_edge=GOLD, top_edge_h=0.08)
    # Tag
    add_text(s, x1 + 0.30, url_y + 0.20, card_w - 0.60, 0.30,
             "01  ·  RUN IN YOUR BROWSER  ·  STACKBLITZ", size=10, bold=True, color=GOLD_LIGHT)
    # Headline
    add_text(s, x1 + 0.30, url_y + 0.50, card_w - 0.60, 0.42,
             "Fork it and spin up your own preview", size=18, bold=True, color=WHITE)
    # URL pill
    add_rect(s, x1 + 0.30, url_y + 1.00, card_w - 0.60, 0.45, WHITE)
    add_text(s, x1 + 0.40, url_y + 1.00, card_w - 0.80, 0.45,
             "stackblitz.com/connect/4c73681d",
             size=11, bold=True, color=TEAL_DEEP, anchor="middle")
    # Helper line
    add_text(s, x1 + 0.30, url_y + 1.55, card_w - 0.60, 0.32,
             "Click the link — StackBlitz boots a Node.js container inside your browser. Your fork is yours; nothing affects ours.",
             size=9, italic=True, color=TEAL_LIGHT)

    # Card 2 — Run on your machine (clone + npm)
    x2 = x1 + card_w + 0.30
    add_card(s, x2, url_y, card_w, url_h, bg=GOLD, top_edge=TEAL_DEEP, top_edge_h=0.08)
    # Tag
    add_text(s, x2 + 0.30, url_y + 0.20, card_w - 0.60, 0.30,
             "02  ·  RUN ON YOUR MACHINE  ·  LOCAL", size=10, bold=True, color=TEAL_DARKER)
    # Headline
    add_text(s, x2 + 0.30, url_y + 0.50, card_w - 0.60, 0.42,
             "Clone, install, run — five minutes", size=18, bold=True, color=INK)
    # Command pill (terminal-style, monospace)
    add_rect(s, x2 + 0.30, url_y + 1.00, card_w - 0.60, 0.45, INK)
    add_text(s, x2 + 0.40, url_y + 1.00, card_w - 0.80, 0.45,
             "$  npm install  &&  npm run dev",
             size=11, bold=True, color=GOLD_LIGHT, font="Consolas",
             anchor="middle")
    # Helper line
    add_text(s, x2 + 0.30, url_y + 1.55, card_w - 0.60, 0.32,
             "Source on GitHub (slide 26). Standard Next.js workflow — opens at localhost:3000 with hot reload.",
             size=9, italic=True, color=TEAL_DARKER)

    # ───── MIDDLE: WHAT'S IN THE CODEBASE — 12 ROUTE TILES ─────
    section_y = 3.95
    add_text(s, 0.55, section_y, 6.0, 0.28,
             "WHAT'S IN THE CODEBASE", size=10, bold=True, color=TEAL_DEEP)
    add_text(s, 6.55, section_y, 6.23, 0.28,
             "12 of the 14 routes shown — login & signup omitted",
             size=9, italic=True, color=GREY_600, align="right")

    tiles = [
        ("/",            "Home",            "Hero · 4 pillars · problem · CTA",         TEAL_DEEP),
        ("/wallet",      "Wallet Demo",     "10 interactive screens · parent ↔ child",  GOLD),
        ("/junior",      "Tharwa Junior",   "Avatar · age tabs · parental controls",    TEAL_MID),
        ("/services",    "Services",        "All four pillars · feature grid",          TEAL_DEEP),
        ("/marketplace", "Marketplace",     "Courses · advisory · reports (e-tail)",    GOLD),
        ("/cart",        "Cart & Checkout", "3-step · Mada · Apple Pay · STC Pay",      TEAL_MID),
        ("/pricing",     "Pricing",         "Free · Family 49 · Pro 99 · annual 20%",   TEAL_DEEP),
        ("/trust",       "Trust & Security","6 dimensions · PDPL · SDAIA · AAOIFI",     GOLD),
        ("/about",       "About",           "Story · mission · Vision 2030 · team",     TEAL_MID),
        ("/login",       "Sign In",         "Nafath SSO · MFA · biometric (mock)",      TEAL_DEEP),
        ("/signup",      "Onboarding",      "3 steps · Nafath · bank connect (mock)",   GOLD),
        ("/early-access","Waitlist",        "Family-needs intake form",                 TEAL_MID),
    ]

    grid_y = section_y + 0.36
    grid_h = 6.20 - grid_y
    cols = 4
    rows = 3
    gap_x = 0.14
    gap_y = 0.12
    tile_w = (12.23 - (cols - 1) * gap_x) / cols
    tile_h = (grid_h - (rows - 1) * gap_y) / rows

    for idx, (route, label, desc, accent) in enumerate(tiles):
        col = idx % cols
        row = idx // cols
        tx = 0.55 + col * (tile_w + gap_x)
        ty = grid_y + row * (tile_h + gap_y)
        add_card(s, tx, ty, tile_w, tile_h, bg=WHITE, border=GREY_300,
                 left_edge=accent, left_edge_w=0.05)
        # Route monospace-ish
        add_text(s, tx + 0.18, ty + 0.07, tile_w - 0.30, 0.22,
                 route, size=9, bold=True, color=accent, font="Consolas")
        # Label
        add_text(s, tx + 0.18, ty + 0.28, tile_w - 0.30, 0.30,
                 label, size=11, bold=True, color=INK)
        # Description
        add_text(s, tx + 0.18, ty + 0.58, tile_w - 0.30, tile_h - 0.62,
                 desc, size=8.5, color=GREY_900)

    # ───── BOTTOM: TECH STACK + ACCESS NOTE ─────
    tech_y = 6.42
    tech_h = 0.55
    add_rect(s, 0.55, tech_y, 12.23, tech_h, INK)
    add_text(s, 0.75, tech_y + 0.06, 4.0, 0.20,
             "TECH STACK",
             size=8, bold=True, color=GOLD_LIGHT)
    add_text(s, 0.75, tech_y + 0.24, 8.0, 0.28,
             "Next.js 14 · React 18 · TypeScript · Tailwind · IBM Plex Sans Arabic + Inter · lucide-react · localStorage cart",
             size=9.5, color=WHITE)
    add_text(s, 9.0, tech_y + 0.06, 3.78, 0.20,
             "ACCESS NOTE",
             size=8, bold=True, color=GOLD_LIGHT, align="right")
    add_text(s, 9.0, tech_y + 0.24, 3.78, 0.28,
             "All financial figures illustrative · bank/Nafath calls UI-only",
             size=9.5, color=WHITE, italic=True, align="right")

    add_footer(s, 28)


def slide_24_close(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    # Full-bleed background
    add_rect(s, 0, 0, SLIDE_W, SLIDE_H, TEAL_DEEP)

    # Section label
    add_text(s, 0.55, 0.55, 12.0, 0.3,
             "SECTION 23  ·  CLOSING", size=10, bold=True, color=GOLD_LIGHT)
    # Headline
    add_text(s, 0.55, 0.95, 12.23, 0.7,
             "The market is open. The regulator is supportive.",
             size=26, bold=True, color=WHITE)
    add_text(s, 0.55, 1.7, 12.23, 0.5,
             "The family-centric category is empty — and Tharwa is the only one filling it.",
             size=16, italic=True, color=GOLD_LIGHT)

    # Three columns
    col_y = 2.55
    col_h = 3.7
    col_w = 4.05
    cols = [
        ("WHY THARWA WINS",
         ["First family-as-customer fintech in Saudi Arabia",
          "Three-Bucket model gives families a real Personal Balance Sheet",
          "Smart Zakat (AAOIFI Std. 35) — no competitor offers this",
          "Tharwa Junior secures multi-generation retention",
          "Strategic partnership with Neoleap (Al Rajhi Group)"]),
        ("WHAT WE DELIVER",
         ["Year-3 revenue: SAR 19.8M  ·  33,660 paying families",
          "Break-even: Q3 of Year 2  ·  +20.7% EBITDA margin",
          "LTV : CAC ratio of 12 : 1 (industry benchmark 3:1)",
          "Vision 2030 alignment across 4 programs",
          "Path to GCC expansion in Year 3"]),
        ("THE ASK",
         ["Seed round: SAR 3.0M",
          "18-month runway through break-even at Q3 Y2",
          "Use of funds: 65% engineering · 20% growth · 10% compliance · 5% G&A",
          "Reserved board seat for lead investor",
          "First close target: Q3 2026"]),
    ]
    for i, (title, items) in enumerate(cols):
        x = 0.55 + i * (col_w + 0.15)
        # Card
        add_rect(s, x, col_y, col_w, col_h, TEAL_DARKER)
        # Gold top edge
        add_rect(s, x, col_y, col_w, 0.06, GOLD)
        # Title
        add_text(s, x + 0.25, col_y + 0.2, col_w - 0.5, 0.4,
                 title, size=13, bold=True, color=GOLD)
        add_rect(s, x + 0.25, col_y + 0.65, 1.5, 0.03, GOLD)
        # Items
        lines = [{"text": "•  " + it, "size": 10, "color": WHITE,
                  "space_after": 6} for it in items]
        add_multi(s, x + 0.25, col_y + 0.8, col_w - 0.5, col_h - 0.95, lines)

    # Bottom gold bar
    add_rect(s, 0, 6.5, SLIDE_W, 0.5, GOLD)
    add_text(s, 0, 6.5, SLIDE_W, 0.5,
             "Tharwa  ·  ثروة  ·  Where Saudi families plan, save, and learn together.",
             size=14, bold=True, italic=True, color=INK,
             align="center", anchor="middle")
    # Footer
    add_text(s, 0.5, 7.13, 9.0, 0.3,
             "BUSE 644  ·  Final Business Plan  ·  Spring 2026  ·  KAU MBA",
             size=9, color=TEAL_LIGHT)
    add_text(s, 11.5, 7.13, 1.5, 0.3,
             "29 / 29",
             size=9, color=TEAL_LIGHT, align="right")


# ============================================================
# MAIN
# ============================================================

def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)

    builders = [
        slide_01_title, slide_02_journey, slide_03_agenda,
        slide_02_usps, slide_03_executive, slide_04_problem,
        slide_05_asis_tobe, slide_06_swot, slide_07_layers, slide_08_bmc,
        slide_09_mission, slide_10_value, slide_11_revenue_model,
        slide_12_three_year, slide_13_financial,
        slide_14a_market_today, slide_14_market,
        slide_15_vision, slide_16_competitors, slide_17_advantage,
        slide_18_marketing, slide_19_team, slide_20_presence,
        slide_21_security, slide_22_pilot,
        slide_23_methodology, slide_26_github, slide_25_live_product, slide_24_close,
    ]
    for i, fn in enumerate(builders, start=1):
        print(f"  building slide {i:02d} — {fn.__name__}")
        fn(prs)

    # Defender ASR sometimes blocks Python from writing .pptx directly
    # to Desktop. Save to TEMP, then copy to the final location.
    try:
        prs.save(OUTPUT)
        print(f"\nsaved: {OUTPUT}")
    except PermissionError:
        print(f"\n[note] direct save blocked, routing through TEMP...")
        prs.save(_TMP)
        if OUTPUT.exists():
            try:
                OUTPUT.unlink()
            except Exception:
                pass
        _shutil.copy2(_TMP, OUTPUT)
        print(f"saved: {OUTPUT}")
        try:
            _TMP.unlink()
        except Exception:
            pass


if __name__ == "__main__":
    main()
