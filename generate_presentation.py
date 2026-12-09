"""Generate the Mini SOC: Attack Detection and Incident Response Lab PPTX deck."""

from __future__ import annotations

from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt


# --- Color Palette (Obsidian Black & Cyber Emerald) ---
BG_OBSIDIAN = RGBColor(0x09, 0x0D, 0x0B)
BG_CARD = RGBColor(0x10, 0x17, 0x14)
BG_CARD_ALT = RGBColor(0x0D, 0x14, 0x11)
BG_HEADER_ROW = RGBColor(0x14, 0x20, 0x1A)
BG_SOFT_GREEN = RGBColor(0x0D, 0x24, 0x19)
BG_SOFT_RED = RGBColor(0x26, 0x13, 0x15)

BORDER_SUBTLE = RGBColor(0x1E, 0x2B, 0x24)
BORDER_GREEN_SOFT = RGBColor(0x16, 0x5C, 0x3B)
BORDER_RED_SOFT = RGBColor(0x7F, 0x1D, 0x1D)

ACCENT_GREEN = RGBColor(0x00, 0xE6, 0x76)
ACCENT_MINT = RGBColor(0x10, 0xB9, 0x81)
ACCENT_RED = RGBColor(0xF8, 0x71, 0x71)

TEXT_WHITE = RGBColor(0xF3, 0xF6, 0xF4)
TEXT_BODY = RGBColor(0xD1, 0xD9, 0xD4)
TEXT_MUTED = RGBColor(0x8A, 0x99, 0x91)

FONT_SANS = "Segoe UI"
FONT_MONO = "Consolas"

TOTAL_SLIDES = 20
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"


def set_slide_bg(slide, color: RGBColor = BG_OBSIDIAN) -> None:
    """Set solid background color and add subtle minimalistic grid accents."""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

    # Subtle top-right geometric accent lines (minimalistic cyber aesthetic)
    line_top = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.04)
    )
    line_top.fill.solid()
    line_top.fill.fore_color.rgb = ACCENT_GREEN
    line_top.line.fill.background()


def add_rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor = BG_CARD,
    border_color: RGBColor | None = BORDER_SUBTLE,
    border_pt: float = 1.0,
    rounded: bool = True,
    dashed: bool = False,
):
    """Add a styled rectangle or rounded card."""
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(
        shape_type, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    if rounded:
        shp.adjustments[0] = 0.04
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
        if dashed:
            ln = shp.line._get_or_add_ln()
            prst_dash = etree.SubElement(
                ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}prstDash"
            )
            prst_dash.set("val", "dash")
    else:
        shp.line.fill.background()
    return shp


def add_textbox(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str = "",
    font_name: str = FONT_SANS,
    font_size: float = 12,
    color: RGBColor = TEXT_BODY,
    bold: bool = False,
    italic: bool = False,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    margin_lr: float = 0.04,
    margin_tb: float = 0.02,
    line_spacing: float = 1.18,
):
    """Add a cleanly formatted text box."""
    tb = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin_lr)
    tf.margin_right = Inches(margin_lr)
    tf.margin_top = Inches(margin_tb)
    tf.margin_bottom = Inches(margin_tb)

    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = text
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.color.rgb = color
        run.font.bold = bold
        run.font.italic = italic
    return tb


def add_paragraphs(
    tb,
    items: list[tuple[str, str | None]],
    font_size: float = 11.5,
    lead_color: RGBColor = ACCENT_GREEN,
    body_color: RGBColor = TEXT_BODY,
    space_after: float = 5,
    line_spacing: float = 1.15,
    lead_mono: bool = False,
) -> None:
    """Populate a text frame with readable paragraphs having optional bold lead-ins."""
    tf = tb.text_frame
    tf.clear()
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        if lead:
            r1 = p.add_run()
            r1.text = lead
            r1.font.name = FONT_MONO if lead_mono else FONT_SANS
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = lead_color
        if body:
            r2 = p.add_run()
            r2.text = body
            r2.font.name = FONT_SANS
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = body_color


def add_badge(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    is_add_slot: bool = False,
    font_size: float = 9.5,
):
    """Add a monospace pill badge or dashed [ADD: ...] placeholder slot."""
    fill = BG_SOFT_GREEN
    border = ACCENT_GREEN if is_add_slot else BORDER_GREEN_SOFT
    box = add_rect(
        slide,
        left,
        top,
        width,
        height,
        fill_color=fill,
        border_color=border,
        border_pt=1.0,
        rounded=True,
        dashed=is_add_slot,
    )
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_MONO
    r.font.size = Pt(font_size)
    r.font.bold = True
    r.font.color.rgb = ACCENT_GREEN
    return box


def add_header_footer(
    slide,
    slide_num: int,
    section_tag: str,
    title: str,
    right_badge: str | None = None,
    badge_is_add: bool = False,
    badge_width: float = 3.2,
) -> None:
    """Apply consistent header, divider, and footer across content slides."""
    set_slide_bg(slide)
    add_textbox(
        slide,
        0.6,
        0.26,
        8.5,
        0.28,
        section_tag.upper(),
        font_name=FONT_MONO,
        font_size=10,
        color=ACCENT_GREEN,
        bold=True,
    )
    title_width = (12.13 - badge_width - 0.25) if right_badge else 12.13
    add_textbox(
        slide,
        0.6,
        0.52,
        title_width,
        0.48,
        title,
        font_name=FONT_SANS,
        font_size=21,
        color=TEXT_WHITE,
        bold=True,
    )
    if right_badge:
        add_badge(
            slide,
            12.73 - badge_width,
            0.44,
            badge_width,
            0.38,
            right_badge,
            is_add_slot=badge_is_add,
            font_size=9.5,
        )

    # Header divider
    h_div = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.08), Inches(12.13), Inches(0.015)
    )
    h_div.fill.solid()
    h_div.fill.fore_color.rgb = BORDER_SUBTLE
    h_div.line.fill.background()

    # Footer divider
    f_div = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(7.02), Inches(12.13), Inches(0.015)
    )
    f_div.fill.solid()
    f_div.fill.fore_color.rgb = BORDER_SUBTLE
    f_div.line.fill.background()

    add_textbox(
        slide,
        0.6,
        7.08,
        8.0,
        0.3,
        "Mini SOC: Attack Detection and Incident Response Lab  |  Muhammed Farhan",
        font_name=FONT_SANS,
        font_size=9.5,
        color=TEXT_MUTED,
    )
    add_textbox(
        slide,
        11.2,
        7.08,
        1.53,
        0.3,
        f"{slide_num:02d} / {TOTAL_SLIDES:02d}",
        font_name=FONT_MONO,
        font_size=9.5,
        color=TEXT_MUTED,
        align=PP_ALIGN.RIGHT,
    )


def style_table(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    font_size: float = 10.5,
    header_font_size: float = 10.5,
    mono_cols: set[int] | None = None,
):
    """Create a dark-themed table with emerald headers and highlighted [ADD] cells."""
    mono_cols = mono_cols or set()
    n_rows = len(rows) + 1
    n_cols = len(headers)
    tbl_shape = slide.shapes.add_table(
        n_rows, n_cols, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    table = tbl_shape.table

    for idx, cw in enumerate(col_widths):
        table.columns[idx].width = Inches(cw)

    # Remove default PowerPoint table styling overlays so custom cell fills render cleanly
    tbl_pr = table._tbl.tblPr
    for child in list(tbl_pr):
        if child.tag.endswith("tableStyleId"):
            tbl_pr.remove(child)

    def set_cell_border(cell, color_hex: str = "1E2B24", width_emu: str = "12700"):
        tcPr = cell._tc.get_or_add_tcPr()
        for edge in ("lnL", "lnR", "lnT", "lnB"):
            for existing in tcPr.findall(f"{{http://schemas.openxmlformats.org/drawingml/2006/main}}{edge}"):
                tcPr.remove(existing)
            ln = etree.SubElement(
                tcPr, f"{{http://schemas.openxmlformats.org/drawingml/2006/main}}{edge}"
            )
            ln.set("w", width_emu)
            ln.set("cap", "flat")
            ln.set("cmpd", "sng")
            ln.set("algn", "ctr")
            sf = etree.SubElement(
                ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}solidFill"
            )
            srgb = etree.SubElement(
                sf, "{http://schemas.openxmlformats.org/drawingml/2006/main}srgbClr"
            )
            srgb.set("val", color_hex)

    # Header row
    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = BG_HEADER_ROW
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.1)
        cell.margin_right = Inches(0.1)
        cell.margin_top = Inches(0.05)
        cell.margin_bottom = Inches(0.05)
        set_cell_border(cell, "1E2B24")
        p = cell.text_frame.paragraphs[0]
        p.line_spacing = 1.1
        r = p.add_run()
        r.text = h_text
        r.font.name = FONT_MONO
        r.font.size = Pt(header_font_size)
        r.font.bold = True
        r.font.color.rgb = ACCENT_GREEN

    # Body rows
    for r_idx, row in enumerate(rows, start=1):
        row_bg = BG_CARD if r_idx % 2 == 1 else BG_CARD_ALT
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            is_add = "[ADD" in val
            cell.fill.solid()
            cell.fill.fore_color.rgb = BG_SOFT_GREEN if is_add else row_bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.1)
            cell.margin_right = Inches(0.1)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            set_cell_border(cell, "165C3B" if is_add else "1E2B24")

            p = cell.text_frame.paragraphs[0]
            p.line_spacing = 1.12
            r = p.add_run()
            r.text = val
            r.font.name = FONT_MONO if (is_add or c_idx in mono_cols) else FONT_SANS
            r.font.size = Pt(font_size)
            r.font.bold = is_add or (c_idx == 0 and len(headers) <= 3)
            r.font.color.rgb = ACCENT_GREEN if is_add else (TEXT_WHITE if c_idx == 0 else TEXT_BODY)

    return tbl_shape


def add_transition_and_animations(
    slide,
    animated_shapes: list,
    transition_type: str = "fade",
    speed: str = "med",
    stagger_ms: int = 130,
) -> None:
    """Attach valid OpenXML slide transitions and auto-start staggered fade animations."""
    sld = slide._element

    # Remove any existing transition/timing nodes
    for tag in ("transition", "timing"):
        existing = sld.find(qn(f"p:{tag}"))
        if existing is not None:
            sld.remove(existing)

    # Determine insertion index (before extLst, after cSld / clrMapOvr)
    ext_lst = sld.find(qn("p:extLst"))
    insert_idx = list(sld).index(ext_lst) if ext_lst is not None else len(sld)

    # 1. Slide Transition
    trans = etree.Element(f"{{{P_NS}}}transition")
    trans.set("spd", speed)
    if transition_type == "push":
        push = etree.SubElement(trans, f"{{{P_NS}}}push")
        push.set("dir", "l")
    elif transition_type == "cover":
        cov = etree.SubElement(trans, f"{{{P_NS}}}cover")
        cov.set("dir", "l")
    else:
        fade = etree.SubElement(trans, f"{{{P_NS}}}fade")
        fade.set("thruBlk", "0")
    sld.insert(insert_idx, trans)
    insert_idx += 1

    if not animated_shapes:
        return

    # 2. Staggered Entrance Animations (auto-play smoothly on slide load)
    timing = etree.Element(f"{{{P_NS}}}timing")
    tn_lst = etree.SubElement(timing, f"{{{P_NS}}}tnLst")
    root_par = etree.SubElement(tn_lst, f"{{{P_NS}}}par")
    root_ctn = etree.SubElement(
        root_par,
        f"{{{P_NS}}}cTn",
        id="1",
        dur="indefinite",
        restart="never",
        nodeType="tmRoot",
    )
    root_child = etree.SubElement(root_ctn, f"{{{P_NS}}}childTnLst")

    seq = etree.SubElement(root_child, f"{{{P_NS}}}seq", concurrent="1", nextAc="seek")
    seq_ctn = etree.SubElement(
        seq, f"{{{P_NS}}}cTn", id="2", dur="indefinite", nodeType="mainSeq"
    )
    seq_child = etree.SubElement(seq_ctn, f"{{{P_NS}}}childTnLst")

    outer_par = etree.SubElement(seq_child, f"{{{P_NS}}}par")
    outer_ctn = etree.SubElement(outer_par, f"{{{P_NS}}}cTn", id="3", fill="hold")
    outer_st = etree.SubElement(outer_ctn, f"{{{P_NS}}}stCondLst")
    etree.SubElement(outer_st, f"{{{P_NS}}}cond", delay="0")
    outer_child = etree.SubElement(outer_ctn, f"{{{P_NS}}}childTnLst")

    ctn_id = 4
    for idx, shp in enumerate(animated_shapes):
        spid = str(shp.shape_id)
        delay_ms = str(idx * stagger_ms)

        step_par = etree.SubElement(outer_child, f"{{{P_NS}}}par")
        step_ctn = etree.SubElement(step_par, f"{{{P_NS}}}cTn", id=str(ctn_id), fill="hold")
        ctn_id += 1
        step_st = etree.SubElement(step_ctn, f"{{{P_NS}}}stCondLst")
        etree.SubElement(step_st, f"{{{P_NS}}}cond", delay=delay_ms)
        step_child = etree.SubElement(step_ctn, f"{{{P_NS}}}childTnLst")

        eff_par = etree.SubElement(step_child, f"{{{P_NS}}}par")
        eff_ctn = etree.SubElement(
            eff_par,
            f"{{{P_NS}}}cTn",
            id=str(ctn_id),
            presetID="10",
            presetClass="entr",
            presetSubtype="0",
            fill="hold",
            grpId="0",
            nodeType="withEffect",
        )
        ctn_id += 1
        eff_st = etree.SubElement(eff_ctn, f"{{{P_NS}}}stCondLst")
        etree.SubElement(eff_st, f"{{{P_NS}}}cond", delay="0")
        eff_child = etree.SubElement(eff_ctn, f"{{{P_NS}}}childTnLst")

        # Set visibility
        p_set = etree.SubElement(eff_child, f"{{{P_NS}}}set")
        set_bhvr = etree.SubElement(p_set, f"{{{P_NS}}}cBhvr")
        set_ctn = etree.SubElement(
            set_bhvr, f"{{{P_NS}}}cTn", id=str(ctn_id), dur="1", fill="hold"
        )
        ctn_id += 1
        set_st = etree.SubElement(set_ctn, f"{{{P_NS}}}stCondLst")
        etree.SubElement(set_st, f"{{{P_NS}}}cond", delay="0")
        set_tgt = etree.SubElement(set_bhvr, f"{{{P_NS}}}tgtEl")
        etree.SubElement(set_tgt, f"{{{P_NS}}}spTgt", spid=spid)
        attr_lst = etree.SubElement(set_bhvr, f"{{{P_NS}}}attrNameLst")
        attr_name = etree.SubElement(attr_lst, f"{{{P_NS}}}attrName")
        attr_name.text = "style.visibility"
        p_to = etree.SubElement(p_set, f"{{{P_NS}}}to")
        etree.SubElement(p_to, f"{{{P_NS}}}strVal", val="visible")

        # Fade effect
        anim_eff = etree.SubElement(
            eff_child, f"{{{P_NS}}}animEffect", transition="in", filter="fade"
        )
        anim_bhvr = etree.SubElement(anim_eff, f"{{{P_NS}}}cBhvr")
        etree.SubElement(anim_bhvr, f"{{{P_NS}}}cTn", id=str(ctn_id), dur="420")
        ctn_id += 1
        anim_tgt = etree.SubElement(anim_bhvr, f"{{{P_NS}}}tgtEl")
        etree.SubElement(anim_tgt, f"{{{P_NS}}}spTgt", spid=spid)

    # Prev/Next conditions on seq
    prev_lst = etree.SubElement(seq, f"{{{P_NS}}}prevCondLst")
    p_cond = etree.SubElement(prev_lst, f"{{{P_NS}}}cond", evt="onPrev", delay="0")
    p_tgt = etree.SubElement(p_cond, f"{{{P_NS}}}tgtEl")
    etree.SubElement(p_tgt, f"{{{P_NS}}}sldTgt")

    next_lst = etree.SubElement(seq, f"{{{P_NS}}}nextCondLst")
    n_cond = etree.SubElement(next_lst, f"{{{P_NS}}}cond", evt="onNext", delay="0")
    n_tgt = etree.SubElement(n_cond, f"{{{P_NS}}}tgtEl")
    etree.SubElement(n_tgt, f"{{{P_NS}}}sldTgt")

    sld.insert(insert_idx, timing)


def build_deck(output_path: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: Title Slide
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1)
    b1 = add_badge(
        s1, 0.7, 0.55, 5.2, 0.36, "SOC LAB  //  PLANNING COMPLETE · IN PROGRESS", font_size=10
    )
    add_textbox(
        s1, 10.6, 0.57, 2.0, 0.32, "DECEMBER 2026",
        font_name=FONT_MONO, font_size=10.5, color=TEXT_MUTED, align=PP_ALIGN.RIGHT,
    )

    accent_bar = add_rect(s1, 0.7, 1.48, 1.0, 0.08, fill_color=ACCENT_GREEN, border_color=None, rounded=True)
    title_tb = add_textbox(
        s1, 0.7, 1.72, 11.8, 1.55,
        "Mini SOC: Attack Detection\nand Incident Response Lab",
        font_name=FONT_SANS, font_size=38, color=TEXT_WHITE, bold=True, line_spacing=1.1,
    )
    sub_tb = add_textbox(
        s1, 0.7, 3.35, 10.8, 0.95,
        "This project builds a complete two-laptop Security Operations Center. A Kali Linux virtual machine launches controlled attacks against a deliberately vulnerable Ubuntu web server, while Wazuh detects the threats, n8n automates ticketing and alerts, and Active Response blocks the attacker automatically.",
        font_name=FONT_SANS, font_size=14, color=TEXT_BODY, line_spacing=1.3,
    )

    # 4-pillar summary cards
    pillars = [
        ("01 · ATTACKER", "Kali Linux VM", "Simulates SSH brute force and SQL injection attacks over the lab network."),
        ("02 · TARGET", "Ubuntu + DVWA + UFW", "Hosts the vulnerable web app, SSH service, host firewall, and Wazuh agent."),
        ("03 · SIEM & BLOCK", "Wazuh Server + Agent", "Collects logs, maps alerts to MITRE ATT&CK, and drops attacker IPs."),
        ("04 · LIGHT SOAR", "n8n → Jira + Telegram", "Automates incident ticket creation and sends plain-English phone alerts."),
    ]
    pillar_cards = []
    for i, (tag, head, desc) in enumerate(pillars):
        x = 0.7 + i * 3.02
        c = add_rect(s1, x, 4.65, 2.84, 1.55, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
        add_textbox(s1, x + 0.14, 4.76, 2.56, 0.25, tag, font_name=FONT_MONO, font_size=9.5, color=ACCENT_GREEN, bold=True)
        add_textbox(s1, x + 0.14, 5.04, 2.56, 0.3, head, font_name=FONT_SANS, font_size=13, color=TEXT_WHITE, bold=True)
        add_textbox(s1, x + 0.14, 5.38, 2.56, 0.75, desc, font_name=FONT_SANS, font_size=10, color=TEXT_MUTED, line_spacing=1.18)
        pillar_cards.append(c)

    # [ADD] rule note
    note_box = add_rect(s1, 0.7, 6.4, 11.9, 0.5, fill_color=BG_SOFT_GREEN, border_color=ACCENT_GREEN, dashed=True)
    add_textbox(
        s1, 0.85, 6.47, 11.6, 0.36,
        "Document Rule: Items in [ADD: ...] brackets are placeholders to fill in as you build (commands, versions, screenshots, and results). Never invent results—only record what you actually observe.",
        font_name=FONT_SANS, font_size=10.5, color=ACCENT_GREEN, valign=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(s1, 0.7, 7.05, 6.0, 0.3, "Author: Muhammed Farhan", font_name=FONT_SANS, font_size=10.5, color=TEXT_MUTED)
    add_textbox(s1, 11.2, 7.05, 1.4, 0.3, f"01 / {TOTAL_SLIDES:02d}", font_name=FONT_MONO, font_size=10, color=TEXT_MUTED, align=PP_ALIGN.RIGHT)
    add_transition_and_animations(s1, [accent_bar, title_tb, sub_tb, *pillar_cards, note_box], transition_type="fade")

    # =========================================================================
    # SLIDE 2: Project Overview, Goals & Skills
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header_footer(s2, 2, "01 · Project Overview", "What This Lab Builds & Why It Matters")

    ov_card = add_rect(s2, 0.6, 1.25, 12.13, 1.15, fill_color=BG_CARD, border_color=BORDER_GREEN_SOFT)
    add_textbox(
        s2, 0.8, 1.35, 11.73, 0.95,
        "This project creates a practical, small-scale Security Operations Center across two laptops. A Kali Linux virtual machine targets a deliberately vulnerable website on an Ubuntu server. Wazuh ingests the server's logs to detect each intrusion attempt in real time, triggers an n8n workflow to log a Jira ticket and send a plain-English Telegram alert, and automatically blocks the attacker's IP address.",
        font_name=FONT_SANS, font_size=12.5, color=TEXT_BODY, line_spacing=1.28, valign=MSO_ANCHOR.MIDDLE,
    )

    # Left: 5 Goals
    goals_card = add_rect(s2, 0.6, 2.58, 6.7, 4.25, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
    add_textbox(s2, 0.82, 2.7, 6.2, 0.32, "CORE PROJECT GOALS", font_name=FONT_MONO, font_size=11, color=ACCENT_GREEN, bold=True)
    goals_tb = add_textbox(s2, 0.82, 3.08, 6.25, 3.6)
    add_paragraphs(
        goals_tb,
        [
            ("01. Detect attacks rapidly: ", "Spot common intrusion attempts in near real time using host and web server logs."),
            ("02. Automate analyst alerting: ", "Raise a structured Jira ticket and notify the analyst on Telegram without manual triage."),
            ("03. Contain threats automatically: ", "Block the attacker's IP address through Wazuh Active Response with zero manual steps."),
            ("04. Demonstrate defense in depth: ", "Run the exact same attacks against a weak server first, then against a hardened server to measure impact."),
            ("05. Document like a SOC analyst: ", "Record structured incident reports with evidence, timestamps, root cause, and lessons learned."),
        ],
        font_size=11.5,
        space_after=9,
        lead_mono=False,
    )

    # Right: 8 Skills
    skills_card = add_rect(s2, 7.5, 2.58, 5.23, 4.25, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
    add_textbox(s2, 7.72, 2.7, 4.8, 0.32, "SKILLS DEMONSTRATED", font_name=FONT_MONO, font_size=11, color=ACCENT_GREEN, bold=True)
    skills = [
        ("SIEM & Log Analysis", "Collecting, parsing, and correlating auth and web logs."),
        ("Detection Engineering", "Writing custom Wazuh rules and tuning false positives."),
        ("MITRE ATT&CK Mapping", "Tagging detections to T1110 and T1190 techniques."),
        ("Firewall & Hardening", "Configuring UFW, SSH controls, and web defenses."),
        ("Network Design", "Isolating lab subnets, bridged VMs, and static IPs."),
        ("Incident Response", "Investigating alerts, containing IPs, and reporting."),
        ("Workflow Automation", "Orchestrating webhooks, Jira, and Telegram via n8n."),
        ("Technical Documentation", "Maintaining reproducible setups and evidence logs."),
    ]
    for i, (sk_t, sk_d) in enumerate(skills):
        y = 3.12 + i * 0.45
        add_textbox(s2, 7.72, y, 2.15, 0.36, f"▸ {sk_t}", font_name=FONT_SANS, font_size=10.5, color=TEXT_WHITE, bold=True)
        add_textbox(s2, 9.82, y, 2.75, 0.38, sk_d, font_name=FONT_SANS, font_size=9.5, color=TEXT_MUTED, line_spacing=1.1)

    add_transition_and_animations(s2, [ov_card, goals_card, skills_card], transition_type="fade")

    # =========================================================================
    # SLIDE 3: Scope, Deliberate Exclusions & Stretch Goal
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header_footer(s3, 3, "02 · Scope & Boundaries", "Included Stack, Intentional Exclusions & AI Stretch Goal")

    inc_tbl = style_table(
        s3, 0.6, 1.28, 6.95, 4.35,
        headers=["Area", "Chosen Tooling & Role"],
        rows=[
            ["Attacker", "Kali Linux VM running offensive security tools."],
            ["Target", "Ubuntu Server hosting DVWA (Damn Vulnerable Web Application)."],
            ["SIEM & Dashboard", "Wazuh (server, indexer, dashboard) with an agent on the target."],
            ["Automation", "n8n orchestrating webhooks, Jira tickets, and Telegram alerts."],
            ["Ticketing", "Jira Cloud free plan for structured incident tracking."],
            ["Response", "Wazuh Active Response for automatic temporary IP blocking."],
            ["Attacks", "SSH brute force and SQL injection scenarios."],
        ],
        col_widths=[1.85, 5.1],
        font_size=10.5,
    )

    excl_card = add_rect(s3, 7.78, 1.28, 4.95, 3.25, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
    add_textbox(s3, 7.98, 1.4, 4.55, 0.3, "DELIBERATELY LEFT OUT (AND WHY)", font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, bold=True)
    excl_tb = add_textbox(s3, 7.98, 1.78, 4.55, 2.65)
    add_paragraphs(
        excl_tb,
        [
            ("Suricata & Zeek: ", "Both selected attacks are already visible in host and web server logs, so network sensors would add setup time without extra detection value here."),
            ("TheHive & Shuffle: ", "Jira cleanly handles ticketing and n8n handles workflow automation, avoiding redundant SOAR infrastructure."),
            ("YARA, Threat Hunting & VirusTotal: ", "Excluded intentionally to keep the lab realistic within the project time budget."),
        ],
        font_size=10.5,
        space_after=8,
    )

    stretch_card = add_rect(s3, 7.78, 4.7, 4.95, 2.1, fill_color=BG_SOFT_GREEN, border_color=BORDER_GREEN_SOFT)
    add_textbox(s3, 7.98, 4.82, 4.55, 0.3, "STRETCH GOAL · AI ALERT ASSISTANT", font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, bold=True)
    add_textbox(
        s3, 7.98, 5.18, 4.55, 1.5,
        "Add an AI node inside n8n that translates each Wazuh alert into a plain-English explanation and suggests next investigation steps for the analyst. Importantly, the AI only advises—automated IP blocking remains strictly governed by deterministic Wazuh rules.",
        font_name=FONT_SANS, font_size=11, color=TEXT_BODY, line_spacing=1.25,
    )

    add_transition_and_animations(s3, [inc_tbl, excl_card, stretch_card], transition_type="fade")

    # =========================================================================
    # SLIDE 4: Hardware & Software Architecture (3.1 Machines)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header_footer(
        s4, 4, "03.1 · Architecture — Machines", "Two-Laptop Hardware & Software Allocation",
        right_badge="[ADD: exact RAM, CPU & disk allocated]", badge_is_add=True, badge_width=3.8,
    )

    asus_card = add_rect(s4, 0.6, 1.32, 5.9, 4.55, fill_color=BG_CARD, border_color=BORDER_GREEN_SOFT)
    add_textbox(s4, 0.85, 1.48, 5.4, 0.3, "HOST 01 · SOC & ATTACK SIDE", font_name=FONT_MONO, font_size=10, color=ACCENT_GREEN, bold=True)
    add_textbox(s4, 0.85, 1.78, 5.4, 0.38, "ASUS Laptop (16 GB RAM)", font_name=FONT_SANS, font_size=18, color=TEXT_WHITE, bold=True)
    asus_tb = add_textbox(s4, 0.85, 2.28, 5.4, 3.4)
    add_paragraphs(
        asus_tb,
        [
            ("Primary Role: ", "Serves as the host machine for the SOC monitoring stack, the attacker VM, and the automation engine."),
            ("Wazuh VM Allocation: ", "Assigned 6 GB RAM, 2–4 vCPUs, and 50 GB of disk space to run the Wazuh server, indexer, and dashboard."),
            ("Kali Linux VM Allocation: ", "Assigned 2–3 GB RAM to execute brute-force and web injection tests cleanly."),
            ("Automation Runtime: ", "n8n runs directly on the ASUS host or inside a local Docker container."),
            ("Software Stack: ", "VirtualBox or VMware hypervisor, Wazuh, Kali Linux, and n8n."),
        ],
        font_size=11.5,
        space_after=9,
    )

    dell_card = add_rect(s4, 6.83, 1.32, 5.9, 4.55, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
    add_textbox(s4, 7.08, 1.48, 5.4, 0.3, "HOST 02 · TARGET SERVER", font_name=FONT_MONO, font_size=10, color=ACCENT_GREEN, bold=True)
    add_textbox(s4, 7.08, 1.78, 5.4, 0.38, "Dell Laptop (~8 GB RAM)", font_name=FONT_SANS, font_size=18, color=TEXT_WHITE, bold=True)
    dell_tb = add_textbox(s4, 7.08, 2.28, 5.4, 3.4)
    add_paragraphs(
        dell_tb,
        [
            ("Primary Role: ", "Dedicated bare-metal target server so network traffic travels over the physical lab network between two real laptops."),
            ("Resource Allocation: ", "Uses the whole machine directly rather than running inside a nested virtual machine."),
            ("Web Application Stack: ", "Runs Ubuntu Server, Apache or Nginx, PHP, MariaDB, and the Damn Vulnerable Web Application (DVWA)."),
            ("Security Telemetry & Controls: ", "Runs the Wazuh agent to ship logs and UFW (Uncomplicated Firewall) to enforce host rules and execute blocks."),
        ],
        font_size=11.5,
        space_after=10,
    )

    alloc_slot = add_rect(s4, 0.6, 6.08, 12.13, 0.72, fill_color=BG_SOFT_GREEN, border_color=ACCENT_GREEN, dashed=True)
    add_textbox(
        s4, 0.8, 6.16, 11.73, 0.56,
        "[ADD: Record the exact RAM, vCPU, and disk figures you actually allocated once both machines are provisioned.]",
        font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, valign=MSO_ANCHOR.MIDDLE,
    )

    add_transition_and_animations(s4, [asus_card, dell_card, alloc_slot], transition_type="push")

    # =========================================================================
    # SLIDE 5: Logical Architecture Diagram (3.2)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header_footer(
        s5, 5, "03.2 · Logical Diagram", "End-to-End Lab Topology & Integration Paths",
        right_badge="[ADD: draw.io / Excalidraw diagram]", badge_is_add=True, badge_width=3.5,
    )

    # Top Router Node
    router_box = add_rect(s5, 4.15, 1.25, 5.03, 0.72, fill_color=BG_CARD, border_color=ACCENT_GREEN)
    add_textbox(s5, 4.25, 1.31, 4.83, 0.25, "HOME ROUTER · LAB NETWORK (192.168.1.1)", font_name=FONT_MONO, font_size=10, color=ACCENT_GREEN, bold=True, align=PP_ALIGN.CENTER)
    add_textbox(s5, 4.25, 1.58, 4.83, 0.3, "Strictly isolated from the internet — no port forwarding and no DMZ.", font_name=FONT_SANS, font_size=10.5, color=TEXT_BODY, align=PP_ALIGN.CENTER)

    # Connector lines from router
    v_top = add_rect(s5, 6.65, 1.97, 0.03, 0.22, fill_color=BORDER_GREEN_SOFT, border_color=None, rounded=False)
    h_branch = add_rect(s5, 2.85, 2.19, 7.6, 0.03, fill_color=BORDER_GREEN_SOFT, border_color=None, rounded=False)
    v_left = add_rect(s5, 2.85, 2.19, 0.03, 0.24, fill_color=BORDER_GREEN_SOFT, border_color=None, rounded=False)
    v_right = add_rect(s5, 10.42, 2.19, 0.03, 0.24, fill_color=BORDER_GREEN_SOFT, border_color=None, rounded=False)

    # ASUS Host Box
    asus_diag = add_rect(s5, 0.6, 2.43, 4.6, 3.0, fill_color=BG_CARD, border_color=BORDER_GREEN_SOFT)
    add_textbox(s5, 0.8, 2.53, 4.2, 0.3, "ASUS LAPTOP (SOC & ATTACK HOST)", font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, bold=True)
    for idx, (nm, ip_txt) in enumerate([
        ("Kali Linux VM (Attacker)", "192.168.1.40"),
        ("Wazuh VM (SIEM + Dashboard)", "192.168.1.30"),
        ("n8n (SOAR Automation)", "192.168.1.10"),
    ]):
        ny = 2.98 + idx * 0.76
        sub_b = add_rect(s5, 0.82, ny, 4.16, 0.62, fill_color=BG_OBSIDIAN, border_color=BORDER_SUBTLE)
        add_textbox(s5, 0.96, ny + 0.14, 2.75, 0.32, nm, font_name=FONT_SANS, font_size=11.5, color=TEXT_WHITE, bold=True)
        add_textbox(s5, 3.65, ny + 0.16, 1.2, 0.3, ip_txt, font_name=FONT_MONO, font_size=10, color=ACCENT_GREEN, align=PP_ALIGN.RIGHT)

    # Center Flow Arrows
    atk_pill = add_rect(s5, 5.48, 3.05, 2.38, 0.72, fill_color=BG_SOFT_RED, border_color=BORDER_RED_SOFT)
    add_textbox(s5, 5.54, 3.12, 2.26, 0.28, "ATTACKS  ───▶", font_name=FONT_MONO, font_size=10.5, color=ACCENT_RED, bold=True, align=PP_ALIGN.CENTER)
    add_textbox(s5, 5.54, 3.42, 2.26, 0.26, "HTTP (80/tcp) & SSH (22/tcp)", font_name=FONT_SANS, font_size=9.5, color=TEXT_BODY, align=PP_ALIGN.CENTER)

    log_pill = add_rect(s5, 5.48, 4.02, 2.38, 0.72, fill_color=BG_SOFT_GREEN, border_color=BORDER_GREEN_SOFT)
    add_textbox(s5, 5.54, 4.09, 2.26, 0.28, "◀───  TELEMETRY LOGS", font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, bold=True, align=PP_ALIGN.CENTER)
    add_textbox(s5, 5.54, 4.39, 2.26, 0.26, "Wazuh Agent (1514, 1515/tcp)", font_name=FONT_SANS, font_size=9.5, color=TEXT_BODY, align=PP_ALIGN.CENTER)

    # Dell Target Box
    dell_diag = add_rect(s5, 8.13, 2.43, 4.6, 3.0, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
    add_textbox(s5, 8.33, 2.53, 4.2, 0.3, "DELL LAPTOP (TARGET SERVER · .1.20)", font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, bold=True)
    dell_inner = add_rect(s5, 8.35, 2.98, 4.16, 2.24, fill_color=BG_OBSIDIAN, border_color=BORDER_SUBTLE)
    dell_list = add_textbox(s5, 8.5, 3.08, 3.86, 2.04)
    add_paragraphs(
        dell_list,
        [
            ("Ubuntu Server OS: ", "Hosts the vulnerable lab environment."),
            ("DVWA Website: ", "Target for SQL injection attacks."),
            ("SSH Service: ", "Target for brute-force login attempts."),
            ("Wazuh Agent: ", "Ships auth, web, and UFW logs."),
            ("UFW Firewall: ", "Enforces least exposure & Active Response drops."),
        ],
        font_size=10.5,
        space_after=4,
    )

    # Outbound Cloud Integrations
    jira_out = add_rect(s5, 0.6, 5.72, 5.9, 1.05, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
    add_textbox(s5, 0.8, 5.82, 5.5, 0.28, "n8n  ───▶  JIRA CLOUD (HTTPS 443/tcp)", font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, bold=True)
    add_textbox(s5, 0.8, 6.14, 5.5, 0.5, "Automatically creates a structured SOC incident ticket with alert metadata whenever Wazuh fires a high-level rule.", font_name=FONT_SANS, font_size=10.5, color=TEXT_BODY)

    tg_out = add_rect(s5, 6.83, 5.72, 5.9, 1.05, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
    add_textbox(s5, 7.03, 5.82, 5.5, 0.28, "n8n  ───▶  TELEGRAM BOT (HTTPS 443/tcp)", font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, bold=True)
    add_textbox(s5, 7.03, 6.14, 5.5, 0.5, "Delivers an immediate plain-English summary and direct Jira ticket link straight to the analyst's phone.", font_name=FONT_SANS, font_size=10.5, color=TEXT_BODY)

    add_transition_and_animations(s5, [router_box, asus_diag, atk_pill, log_pill, dell_diag, jira_out, tg_out], transition_type="fade")

    # =========================================================================
    # SLIDE 6: Network Design Principles & IP Plan (4.1 & 4.2)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header_footer(
        s6, 6, "04.1 & 04.2 · Network Design & IP Plan", "Network Isolation Principles & Static Addressing",
        right_badge="[ADD: your real subnet & addresses]", badge_is_add=True, badge_width=3.6,
    )

    princ_card = add_rect(s6, 0.6, 1.3, 5.75, 5.45, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
    add_textbox(s6, 0.82, 1.45, 5.3, 0.3, "FOUR CORE DESIGN PRINCIPLES", font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, bold=True)
    princ_tb = add_textbox(s6, 0.82, 1.85, 5.3, 4.75)
    add_paragraphs(
        princ_tb,
        [
            ("1. Isolation: ", "The vulnerable DVWA website must never be reachable from the internet. Never configure router port forwarding, and run the lab on your home router rather than college or public Wi-Fi."),
            ("2. Static Addresses: ", "Every machine and VM uses a fixed IP address so firewall rules, Wazuh agent enrollments, and Active Response rules remain valid across reboots."),
            ("3. Bridged Networking for VMs: ", "Setting Kali and Wazuh VMs to bridged mode makes them appear as separate devices on the lab network, placing attacks on the real network path between two physical laptops."),
            ("4. Least Exposure: ", "Only the specific ports required for testing, logging, and administration are opened, and strictly to the machines that need them."),
        ],
        font_size=11.5,
        space_after=12,
    )

    ip_tbl = style_table(
        s6, 6.6, 1.3, 6.13, 3.85,
        headers=["Device", "Example IP", "Network Purpose"],
        rows=[
            ["Router / gateway", "192.168.1.1", "Default lab gateway (no port forwarding)."],
            ["ASUS host (n8n)", "192.168.1.10", "Runs n8n automation host & analyst browser."],
            ["Dell server", "192.168.1.20", "Hosts target website, SSH, and Wazuh agent."],
            ["Wazuh VM", "192.168.1.30", "Hosts Wazuh SIEM server, indexer & dashboard."],
            ["Kali VM", "192.168.1.40", "Dedicated attacker machine on lab subnet."],
        ],
        col_widths=[1.7, 1.35, 3.08],
        font_size=10.5,
        mono_cols={1},
    )

    ip_note = add_rect(s6, 6.6, 5.38, 6.13, 1.37, fill_color=BG_SOFT_GREEN, border_color=ACCENT_GREEN, dashed=True)
    add_textbox(s6, 6.8, 5.5, 5.73, 0.28, "REAL SUBNET PLACEHOLDER", font_name=FONT_MONO, font_size=10, color=ACCENT_GREEN, bold=True)
    add_textbox(
        s6, 6.8, 5.82, 5.73, 0.8,
        "[ADD: Replace these example 192.168.1.x values with your actual home lab subnet and static IP assignments once configured.]",
        font_name=FONT_SANS, font_size=11, color=TEXT_BODY, line_spacing=1.22,
    )

    add_transition_and_animations(s6, [princ_card, ip_tbl, ip_note], transition_type="fade")

    # =========================================================================
    # SLIDE 7: Ports & Traffic Flows (4.3)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header_footer(
        s7, 7, "04.3 · Ports & Traffic Flows", "Authorized Network Communication Matrix",
        right_badge="[ADD: verify ports against installed versions]", badge_is_add=True, badge_width=4.3,
    )

    flow_tbl = style_table(
        s7, 0.6, 1.28, 12.13, 4.95,
        headers=["Source (From)", "Destination (To)", "Port / Protocol", "Traffic Purpose"],
        rows=[
            ["Kali VM", "Dell Server", "80/tcp", "Delivers simulated web attacks (SQL injection against DVWA)."],
            ["Kali VM", "Dell Server", "22/tcp", "Delivers SSH brute-force authentication attempts."],
            ["Dell (Wazuh Agent)", "Wazuh VM", "1514/tcp", "Forwards host authentication, web access, and firewall logs/alerts."],
            ["Dell (Wazuh Agent)", "Wazuh VM", "1515/tcp", "Handles initial agent enrollment and registration handshake."],
            ["Analyst Browser", "Wazuh VM", "443/tcp", "Provides HTTPS access to the Wazuh web dashboard."],
            ["Wazuh VM", "n8n (ASUS Host)", "5678/tcp (default)", "Sends high-level alert payloads via webhook trigger."],
            ["n8n (ASUS Host)", "Jira Cloud", "443/tcp", "Creates automated SOC incident tickets via Jira REST API."],
            ["n8n (ASUS Host)", "Telegram", "443/tcp", "Sends plain-English incident notifications to the analyst's phone."],
        ],
        col_widths=[2.25, 2.25, 2.05, 5.58],
        font_size=10.5,
        mono_cols={2},
    )

    flow_note = add_rect(s7, 0.6, 6.35, 12.13, 0.52, fill_color=BG_CARD, border_color=BORDER_GREEN_SOFT)
    add_textbox(
        s7, 0.8, 6.42, 11.73, 0.38,
        "Least-Privilege Enforcement: Every port outside these eight documented flows is blocked at the host firewall and logged for visibility.",
        font_name=FONT_SANS, font_size=11, color=TEXT_BODY, valign=MSO_ANCHOR.MIDDLE,
    )

    add_transition_and_animations(s7, [flow_tbl, flow_note], transition_type="fade")

    # =========================================================================
    # SLIDE 8: Layered Firewall Configuration (5.1 – 5.4)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header_footer(
        s8, 8, "05 · Layered Firewall Configuration", "Defense Across Host, SIEM, Workstation & Router",
        right_badge="[ADD: exact UFW commands & status]", badge_is_add=True, badge_width=3.8,
    )

    # Left: 5.1 Dell UFW
    ufw_card = add_rect(s8, 0.6, 1.28, 6.85, 5.52, fill_color=BG_CARD, border_color=BORDER_GREEN_SOFT)
    add_textbox(s8, 0.8, 1.38, 6.45, 0.28, "5.1 DELL SERVER · UFW HOST FIREWALL", font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, bold=True)
    add_textbox(
        s8, 0.8, 1.68, 6.45, 0.45,
        "Policy: Deny all incoming traffic by default, allow outgoing traffic, and permit only the ports the server strictly needs.",
        font_name=FONT_SANS, font_size=10.5, color=TEXT_BODY,
    )
    style_table(
        s8, 0.8, 2.22, 6.45, 3.38,
        headers=["UFW Rule", "Operational Reason"],
        rows=[
            ["Default deny incoming", "Blocks all unsolicited traffic not explicitly listed."],
            ["Allow 80/tcp (lab subnet)", "Exposes the DVWA website strictly for lab testing."],
            ["Allow 22/tcp (lab subnet)", "Left open to Kali on purpose to demonstrate SSH brute force."],
            ["Allow out 1514 & 1515/tcp", "Permits Wazuh agent enrollment and log shipping to Wazuh VM."],
            ["Everything else", "Blocked automatically and recorded in firewall logs."],
        ],
        col_widths=[2.55, 3.9],
        font_size=10,
        mono_cols={0},
    )
    add_textbox(
        s8, 0.8, 5.72, 6.45, 0.45,
        "Firewall Logging: UFW logging is turned on so blocked connection attempts become actionable evidence inside Wazuh.",
        font_name=FONT_SANS, font_size=10, color=TEXT_WHITE,
    )
    add_badge(s8, 0.8, 6.24, 6.45, 0.4, "[ADD: Exact UFW commands executed and UFW status output]", is_add_slot=True, font_size=9.5)

    # Right: 5.2, 5.3, 5.4
    right_cards = []
    layers_r = [
        ("5.2 WAZUH VM FIREWALL", [
            ("Agent Ingestion: ", "Allow 1514/tcp and 1515/tcp strictly from the Dell server."),
            ("Dashboard Access: ", "Allow 443/tcp strictly from the ASUS analyst host."),
            ("Service Isolation: ", "Keep Wazuh indexer and API ports closed to the rest of the network."),
        ]),
        ("5.3 ASUS HOST (WINDOWS)", [
            ("Host Protection: ", "Keep Windows Defender Firewall enabled at all times."),
            ("Webhook Restriction: ", "Allow the n8n port (5678/tcp) only from the Wazuh VM."),
            ("Attacker Separation: ", "Keep the Kali VM on its own IP so attack traffic stays clearly distinct."),
        ]),
        ("5.4 HOME ROUTER", [
            ("Zero External Exposure: ", "Ensure no port forwarding and no DMZ are configured."),
            ("Admin Hardening: ", "Change the router's default administrator password if not already changed."),
        ]),
    ]
    for i, (hdr, pts) in enumerate(layers_r):
        y = 1.28 + i * 1.88
        h = 1.72 if i < 2 else 1.76
        rc = add_rect(s8, 7.68, y, 5.05, h, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
        add_textbox(s8, 7.88, y + 0.1, 4.65, 0.28, hdr, font_name=FONT_MONO, font_size=10, color=ACCENT_GREEN, bold=True)
        tb = add_textbox(s8, 7.88, y + 0.4, 4.65, h - 0.48)
        add_paragraphs(tb, pts, font_size=10, space_after=4)
        right_cards.append(rc)

    add_transition_and_animations(s8, [ufw_card, *right_cards], transition_type="fade")

    # =========================================================================
    # SLIDE 9: Defense in Depth & Two-Phase Demonstration (6 & 6.1)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header_footer(
        s9, 9, "06 · Attack Prevention & Hardening", "Three Security Layers & Two-Phase Evaluation",
        right_badge="[ADD: before/after numbers]", badge_is_add=True, badge_width=3.0,
    )

    hard_tbl = style_table(
        s9, 0.6, 1.26, 12.13, 3.65,
        headers=["Layer", "Security Control", "What Threat It Mitigates"],
        rows=[
            ["Prevent", "UFW default-deny firewall", "Blocks port scans and unauthorized connections to unused ports."],
            ["Prevent", "SSH hardening (no root login, limited retries, later key-only)", "Stops automated password-guessing attacks against SSH."],
            ["Prevent", "Web server hardening (hide version banners, optional ModSecurity WAF)", "Reduces the success rate of SQL injection and automated web scanning."],
            ["Detect", "Wazuh detection rules & MITRE ATT&CK mapping", "Reveals what attackers attempted, even when prevention blocked the exploit."],
            ["Respond", "Wazuh Active Response (temporary IP block)", "Stops repeat intrusion attempts from the same attacking source IP."],
            ["Respond", "n8n workflow (Jira ticket & Telegram alert)", "Ensures a human analyst is notified and every incident is formally recorded."],
        ],
        col_widths=[1.45, 5.3, 5.38],
        font_size=10,
        mono_cols={0},
    )

    # 6.1 Two-Phase Demo
    pa_card = add_rect(s9, 0.6, 5.1, 5.9, 1.72, fill_color=BG_CARD, border_color=BORDER_RED_SOFT)
    add_textbox(s9, 0.8, 5.2, 5.5, 0.28, "PHASE A · WEAK SERVER (BASELINE)", font_name=FONT_MONO, font_size=10.5, color=ACCENT_RED, bold=True)
    add_textbox(
        s9, 0.8, 5.52, 5.5, 1.18,
        "Run both SSH brute-force and SQL injection attacks against the Dell server with minimal hardening applied. This proves the attacks work as expected and verifies that Wazuh detects every event accurately.",
        font_name=FONT_SANS, font_size=11, color=TEXT_BODY, line_spacing=1.22,
    )

    pb_card = add_rect(s9, 6.83, 5.1, 5.9, 1.72, fill_color=BG_CARD, border_color=ACCENT_GREEN)
    add_textbox(s9, 7.03, 5.2, 5.5, 0.28, "PHASE B · HARDENED SERVER (STRONGEST PROOF)", font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, bold=True)
    add_textbox(
        s9, 7.03, 5.52, 5.5, 1.18,
        "Apply all prevention controls above and repeat the exact same attacks. Compare real before-and-after metrics to demonstrate fewer successful attempts, faster blocking, and intact alerting.",
        font_name=FONT_SANS, font_size=11, color=TEXT_BODY, line_spacing=1.22,
    )

    add_transition_and_animations(s9, [hard_tbl, pa_card, pb_card], transition_type="push")

    # =========================================================================
    # SLIDE 10: Detection & Response Flow and SOC Tiers (7)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header_footer(s10, 10, "07 · Detection & Response Flow", "9-Step Automated Pipeline & SOC Tiers Covered")

    steps_flow = [
        ("01", "Kali Attack", "Kali launches SSH brute force or SQLi against Dell."),
        ("02", "Dell Logs Event", "Ubuntu writes to auth log or web access log."),
        ("03", "Agent Forwards", "Wazuh agent ships log lines to Wazuh server."),
        ("04", "Rule + MITRE Tag", "Wazuh matches rule and raises tagged alert."),
        ("05", "Webhook to n8n", "Wazuh integration posts alert payload to n8n."),
        ("06", "Jira Ticket Created", "n8n opens a new incident issue in SOC project."),
        ("07", "Telegram Alert", "n8n texts summary and ticket link to phone."),
        ("08", "Active Response", "Wazuh blocks attacker IP on the Dell firewall."),
        ("09", "Analyst Closure", "Analyst verifies dashboard and closes ticket."),
    ]
    step_cards = []
    for idx, (num, st_t, st_d) in enumerate(steps_flow):
        row = idx // 3
        col = idx % 3
        x = 0.6 + col * 4.11
        y = 1.28 + row * 1.18
        sc = add_rect(s10, x, y, 3.9, 1.02, fill_color=BG_CARD, border_color=BORDER_GREEN_SOFT if row == 1 else BORDER_SUBTLE)
        add_textbox(s10, x + 0.14, y + 0.1, 0.55, 0.28, num, font_name=FONT_MONO, font_size=11, color=ACCENT_GREEN, bold=True)
        add_textbox(s10, x + 0.62, y + 0.08, 3.15, 0.3, st_t, font_name=FONT_SANS, font_size=12, color=TEXT_WHITE, bold=True)
        add_textbox(s10, x + 0.14, y + 0.42, 3.62, 0.52, st_d, font_name=FONT_SANS, font_size=10, color=TEXT_BODY, line_spacing=1.14)
        step_cards.append(sc)

    tier_hdr = add_textbox(s10, 0.6, 4.92, 12.13, 0.3, "ROLES YOU COVER ACROSS ALL THREE SOC TIERS", font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, bold=True)
    tiers = [
        ("Tier 1 · Alert Triage", "Reviews incoming Telegram notifications, validates Wazuh alerts, and checks the initial Jira ticket."),
        ("Tier 2 · Incident Response", "Investigates attack scope and impact, confirms IP containment, and completes the incident report."),
        ("Tier 3 · Detection Engineering", "Authors custom Wazuh detection rules, maps MITRE techniques, and tunes out false positives."),
    ]
    tier_cards = []
    for i, (tt, td) in enumerate(tiers):
        x = 0.6 + i * 4.11
        tc = add_rect(s10, x, 5.26, 3.9, 1.5, fill_color=BG_CARD_ALT, border_color=BORDER_SUBTLE)
        add_textbox(s10, x + 0.16, 5.38, 3.58, 0.3, tt, font_name=FONT_SANS, font_size=12.5, color=ACCENT_GREEN, bold=True)
        add_textbox(s10, x + 0.16, 5.74, 3.58, 0.9, td, font_name=FONT_SANS, font_size=10.5, color=TEXT_BODY, line_spacing=1.2)
        tier_cards.append(tc)

    add_transition_and_animations(s10, [step_cards[0], step_cards[3], step_cards[6], tier_hdr, *tier_cards], transition_type="fade")

    # =========================================================================
    # SLIDE 11: 5-Step Setup Guide (8)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_header_footer(
        s11, 11, "08 · Setup & Build Guide", "Step-by-Step Implementation Checklist (Keep Screenshots)",
        right_badge="[ADD: document each step as built]", badge_is_add=True, badge_width=3.8,
    )

    setup_steps = [
        ("STEP 1 · DELL SERVER", [
            ("1. OS & IP: ", "Install Ubuntu Server [ADD: version] and set a static IP [ADD: netplan file]."),
            ("2. Web & DVWA: ", "Install web stack and DVWA [ADD: commands & final DVWA screenshot]."),
            ("3. Firewall: ", "Enable UFW using the rules in Section 5.1."),
        ]),
        ("STEP 2 · KALI VM", [
            ("1. Provision VM: ", "Create VM in bridged mode with 2–3 GB RAM [ADD: network settings screenshot]."),
            ("2. Connectivity: ", "Confirm Kali reaches Dell [ADD: ping & browser screenshots]."),
        ]),
        ("STEP 3 · WAZUH SERVER & AGENT", [
            ("1. SIEM Server: ", "Install Wazuh on its own VM [ADD: method, version, install time] and open dashboard on port 443."),
            ("2. Target Agent: ", "Install and enroll agent on Dell [ADD: agent status screenshot]."),
            ("3. Log Sources: ", "Add web server and auth logs to agent config [ADD: config snippet]."),
        ]),
        ("STEP 4 · n8n, JIRA & TELEGRAM", [
            ("1. Jira & Bot: ", "Create Jira Cloud site ('SOC' project + API token) and Telegram bot via BotFather (store secrets safely; never push tokens to GitHub)."),
            ("2. Workflow & Hook: ", "Build 3 n8n nodes: Webhook, Jira, Telegram [ADD: canvas screenshot], and configure Wazuh webhook integration [ADD: config snippet]."),
        ]),
        ("STEP 5 · ACTIVE RESPONSE", [
            ("1. Enable Drop: ", "Enable firewall-drop active response for chosen rules."),
            ("2. Timeout & Verify: ", "Set safe block duration [ADD: chosen timeout] and verify block appears and expires [ADD: evidence]."),
        ]),
    ]
    setup_cards = []
    # 3 top cards, 2 bottom wider cards
    coords = [
        (0.6, 1.28, 3.88, 2.75),
        (4.72, 1.28, 3.88, 2.75),
        (8.84, 1.28, 3.89, 2.75),
        (0.6, 4.22, 6.95, 2.58),
        (7.78, 4.22, 4.95, 2.58),
    ]
    for (x, y, w, h), (hdr, pts) in zip(coords, setup_steps):
        c = add_rect(s11, x, y, w, h, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
        add_textbox(s11, x + 0.16, y + 0.12, w - 0.32, 0.28, hdr, font_name=FONT_MONO, font_size=10, color=ACCENT_GREEN, bold=True)
        tb = add_textbox(s11, x + 0.16, y + 0.44, w - 0.32, h - 0.54)
        add_paragraphs(tb, pts, font_size=10, space_after=5)
        setup_cards.append(c)

    add_transition_and_animations(s11, setup_cards, transition_type="fade")

    # =========================================================================
    # SLIDE 12: Attack Scenarios & MITRE ATT&CK (9)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_header_footer(
        s12, 12, "09 · Attack Scenarios", "Controlled Attack Execution & MITRE ATT&CK Mapping",
        right_badge="[ADD: actual Wazuh rule IDs from dashboard]", badge_is_add=True, badge_width=4.3,
    )

    safety_strip = add_rect(s12, 0.6, 1.25, 12.13, 0.48, fill_color=BG_SOFT_RED, border_color=BORDER_RED_SOFT)
    add_textbox(
        s12, 0.8, 1.31, 11.73, 0.36,
        "Authorization Rule: Only attack machines you own, strictly on your own isolated lab network.",
        font_name=FONT_SANS, font_size=11, color=ACCENT_RED, bold=True, valign=MSO_ANCHOR.MIDDLE,
    )

    sc1 = add_rect(s12, 0.6, 1.9, 5.9, 3.85, fill_color=BG_CARD, border_color=BORDER_GREEN_SOFT)
    add_textbox(s12, 0.82, 2.04, 3.8, 0.32, "Scenario 1: SSH Brute Force", font_name=FONT_SANS, font_size=16, color=TEXT_WHITE, bold=True)
    add_badge(s12, 4.7, 2.02, 1.6, 0.34, "MITRE T1110", font_size=10)
    sc1_tb = add_textbox(s12, 0.82, 2.5, 5.45, 3.1)
    add_paragraphs(
        sc1_tb,
        [
            ("Attack Behavior: ", "Kali repeatedly tries password combinations against the SSH service on the Dell server."),
            ("Tool Used: ", "[ADD: tool used, e.g. Hydra]"),
            ("Expected Detection: ", "Wazuh authentication rules trigger on repeated failed login attempts."),
            ("MITRE ATT&CK: ", "T1110 — Brute Force."),
            ("Automated Response: ", "Attacker IP is blocked, a Jira ticket is created, and a Telegram alert is sent."),
        ],
        font_size=11,
        space_after=8,
    )

    sc2 = add_rect(s12, 6.83, 1.9, 5.9, 3.85, fill_color=BG_CARD, border_color=BORDER_GREEN_SOFT)
    add_textbox(s12, 7.05, 2.04, 3.8, 0.32, "Scenario 2: SQL Injection", font_name=FONT_SANS, font_size=16, color=TEXT_WHITE, bold=True)
    add_badge(s12, 10.93, 2.02, 1.6, 0.34, "MITRE T1190", font_size=10)
    sc2_tb = add_textbox(s12, 7.05, 2.5, 5.45, 3.1)
    add_paragraphs(
        sc2_tb,
        [
            ("Attack Behavior: ", "Kali sends crafted SQL injection payloads into a vulnerable DVWA web form."),
            ("Tool Used: ", "Web browser and [ADD: tool used, e.g. sqlmap]"),
            ("Expected Detection: ", "Wazuh web attack rules fire by inspecting the web server access log."),
            ("MITRE ATT&CK: ", "T1190 — Exploit Public-Facing Application."),
            ("Automated Response: ", "Attacker IP is blocked, a Jira ticket is created, and a Telegram alert is sent."),
        ],
        font_size=11,
        space_after=8,
    )

    rule_slot = add_rect(s12, 0.6, 5.95, 12.13, 0.82, fill_color=BG_SOFT_GREEN, border_color=ACCENT_GREEN, dashed=True)
    add_textbox(
        s12, 0.8, 6.03, 11.73, 0.66,
        "[ADD: Copy the actual Wazuh rule IDs that fired directly from your Wazuh dashboard during testing. Do not rely on memory.]",
        font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, valign=MSO_ANCHOR.MIDDLE,
    )

    add_transition_and_animations(s12, [safety_strip, sc1, sc2, rule_slot], transition_type="push")

    # =========================================================================
    # SLIDE 13: Detection Engineering (10)
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    add_header_footer(
        s13, 13, "10 · Detection Engineering", "Custom Wazuh Rules & False Positive Tuning",
        right_badge="[ADD: custom XML rules & tuning]", badge_is_add=True, badge_width=3.6,
    )

    de_intro = add_rect(s13, 0.6, 1.28, 12.13, 0.85, fill_color=BG_CARD, border_color=BORDER_GREEN_SOFT)
    add_textbox(
        s13, 0.8, 1.36, 11.73, 0.68,
        "Built-in Wazuh rules provide baseline coverage, but authoring your own detection logic and tuning noisy alerts demonstrates genuine Tier 3 SOC engineering skill.",
        font_name=FONT_SANS, font_size=12.5, color=TEXT_BODY, valign=MSO_ANCHOR.MIDDLE,
    )

    de_cards_data = [
        ("CUSTOM RULE 01 · SSH THRESHOLD ESCALATION", "Threshold-Based Brute Force Severity",
         "[ADD: Document the custom rule you wrote that raises alert severity when failed SSH logins from a single source IP exceed your chosen threshold.]"),
        ("CUSTOM RULE 02 · WEB ACCESS SQLi PATTERN", "Application-Layer SQL Injection Signature",
         "[ADD: Document the custom rule you wrote to detect specific SQL injection patterns inside the web server access log.]"),
        ("FALSE POSITIVE HANDLED · TUNING LOG", "Real Noise Reduction Example",
         "[ADD: Record one real false positive encountered during lab testing, explain why the rule fired erroneously, and show how you tuned the rule to eliminate it.]"),
    ]
    de_cards = []
    for i, (tag, hd, txt) in enumerate(de_cards_data):
        x = 0.6 + i * 4.11
        c = add_rect(s13, x, 2.35, 3.9, 4.4, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
        add_textbox(s13, x + 0.18, 2.5, 3.54, 0.4, tag, font_name=FONT_MONO, font_size=9.5, color=ACCENT_GREEN, bold=True)
        add_textbox(s13, x + 0.18, 2.95, 3.54, 0.55, hd, font_name=FONT_SANS, font_size=14, color=TEXT_WHITE, bold=True)
        slot = add_rect(s13, x + 0.18, 3.65, 3.54, 2.85, fill_color=BG_SOFT_GREEN, border_color=ACCENT_GREEN, dashed=True)
        add_textbox(s13, x + 0.3, 3.8, 3.3, 2.55, txt, font_name=FONT_SANS, font_size=11, color=ACCENT_GREEN, line_spacing=1.28)
        de_cards.append(c)

    add_transition_and_animations(s13, [de_intro, *de_cards], transition_type="fade")

    # =========================================================================
    # SLIDE 14: Incident Report Template (11)
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    add_header_footer(
        s14, 14, "11 · Incident Report Template", "Standardized SOC Reporting Format (Duplicate Per Attack)",
        right_badge="[ADD: complete once per attack]", badge_is_add=True, badge_width=3.5,
    )

    ir_left = style_table(
        s14, 0.6, 1.3, 5.95, 5.45,
        headers=["Report Field", "Required Entry"],
        rows=[
            ["Incident ID", "[ADD: Jira key]"],
            ["Date & time detected", "[ADD]"],
            ["Severity", "[ADD]"],
            ["Attack type & MITRE ID", "[ADD]"],
            ["Source IP & target", "[ADD]"],
            ["How it was detected", "[ADD: rule ID & log evidence]"],
        ],
        col_widths=[2.3, 3.65],
        font_size=10.5,
    )

    ir_right = style_table(
        s14, 6.78, 1.3, 5.95, 5.45,
        headers=["Report Field", "Required Entry"],
        rows=[
            ["What the attacker did", "[ADD]"],
            ["Impact", "[ADD: was anything accessed/changed?]"],
            ["Containment", "[ADD: block time and method]"],
            ["Root cause", "[ADD]"],
            ["Recommendations", "[ADD]"],
            ["Evidence", "[ADD: screenshots]"],
        ],
        col_widths=[2.2, 3.75],
        font_size=10.5,
    )

    add_transition_and_animations(s14, [ir_left, ir_right], transition_type="fade")

    # =========================================================================
    # SLIDE 15: Results & MTTD/MTTR (12)
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    add_header_footer(
        s15, 15, "12 · Evaluation & Results", "Phase A (Weak) vs. Phase B (Hardened) Results",
        right_badge="[ADD: observed timestamps only]", badge_is_add=True, badge_width=3.5,
    )

    res_tbl = style_table(
        s15, 0.6, 1.3, 12.13, 3.35,
        headers=["Evaluation Measure", "Phase A (Weak Server)", "Phase B (Hardened Server)"],
        rows=[
            ["Time from attack start to alert (MTTD)", "[ADD]", "[ADD]"],
            ["Time from alert to IP block (MTTR)", "[ADD]", "[ADD]"],
            ["Attack attempts allowed before the block", "[ADD]", "[ADD]"],
            ["Alert, Jira ticket, and Telegram worked", "[ADD]", "[ADD]"],
        ],
        col_widths=[5.53, 3.3, 3.3],
        font_size=11,
    )

    mttd_card = add_rect(s15, 0.6, 4.92, 5.9, 1.85, fill_color=BG_CARD, border_color=BORDER_GREEN_SOFT)
    add_textbox(s15, 0.82, 5.06, 5.45, 0.3, "MTTD · MEAN TIME TO DETECT", font_name=FONT_MONO, font_size=11, color=ACCENT_GREEN, bold=True)
    add_textbox(
        s15, 0.82, 5.44, 5.45, 1.15,
        "Measures the elapsed time from when the attack begins until Wazuh raises the alert. Calculate this precisely using timestamps recorded in Wazuh logs and the dashboard.",
        font_name=FONT_SANS, font_size=11.5, color=TEXT_BODY, line_spacing=1.25,
    )

    mttr_card = add_rect(s15, 6.83, 4.92, 5.9, 1.85, fill_color=BG_CARD, border_color=BORDER_GREEN_SOFT)
    add_textbox(s15, 7.05, 5.06, 5.45, 0.3, "MTTR · MEAN TIME TO RESPOND", font_name=FONT_MONO, font_size=11, color=ACCENT_GREEN, bold=True)
    add_textbox(
        s15, 7.05, 5.44, 5.45, 1.15,
        "Measures the elapsed time from when the alert fires until Wazuh Active Response completes containment. Verify end-to-end timing using Wazuh, Jira, and Telegram timestamps.",
        font_name=FONT_SANS, font_size=11.5, color=TEXT_BODY, line_spacing=1.25,
    )

    add_transition_and_animations(s15, [res_tbl, mttd_card, mttr_card], transition_type="push")

    # =========================================================================
    # SLIDE 16: Problems Faced, Limitations & Future Work (13 & 14)
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    add_header_footer(
        s16, 16, "13 & 14 · Lessons, Limitations & Future", "Troubleshooting Reflections & Roadmap Beyond v1",
        right_badge="[ADD: 3+ real issues fixed]", badge_is_add=True, badge_width=3.2,
    )

    prob_card = add_rect(s16, 0.6, 1.3, 5.95, 5.45, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
    add_textbox(s16, 0.82, 1.44, 5.5, 0.3, "13 · PROBLEMS FACED & LESSONS LEARNED", font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, bold=True)
    add_textbox(
        s16, 0.82, 1.82, 5.5, 0.72,
        "Interviewers pay close attention to real troubleshooting stories. Document at least three genuine issues you encountered while building the lab and explain how you resolved each one.",
        font_name=FONT_SANS, font_size=11.5, color=TEXT_BODY, line_spacing=1.24,
    )
    prob_slot = add_rect(s16, 0.82, 2.72, 5.5, 3.8, fill_color=BG_SOFT_GREEN, border_color=ACCENT_GREEN, dashed=True)
    prob_tb = add_textbox(s16, 1.0, 2.9, 5.14, 3.45)
    add_paragraphs(
        prob_tb,
        [
            ("[ADD] Problem 1 (e.g., Agent connectivity): ", "Describe what broke, how you diagnosed the root cause, and the exact fix applied."),
            ("[ADD] Problem 2 (e.g., Webhook not firing): ", "Explain configuration or firewall mismatches between Wazuh and n8n."),
            ("[ADD] Problem 3 (e.g., Self-lockout via IP block): ", "Document how Active Response timeouts or whitelisting resolved the issue."),
        ],
        font_size=11,
        space_after=12,
    )

    lim_card = add_rect(s16, 6.78, 1.3, 5.95, 2.6, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
    add_textbox(s16, 7.0, 1.44, 5.5, 0.3, "14 · CURRENT LAB LIMITATIONS", font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, bold=True)
    lim_tb = add_textbox(s16, 7.0, 1.82, 5.5, 1.95)
    add_paragraphs(
        lim_tb,
        [
            ("Small single-network scale: ", "Real enterprise SOCs monitor hundreds of endpoints and thousands of events per second."),
            ("Limited attack surface: ", "Covers two focused attack types rather than full multi-stage intrusion chains."),
            ("No network-level sensor: ", "Suricata is omitted here but would add deep packet-level intrusion detection."),
        ],
        font_size=11,
        space_after=8,
    )

    fut_card = add_rect(s16, 6.78, 4.12, 5.95, 2.63, fill_color=BG_CARD, border_color=BORDER_GREEN_SOFT)
    add_textbox(s16, 7.0, 4.26, 5.5, 0.3, "FUTURE WORK & EXPANSION", font_name=FONT_MONO, font_size=10.5, color=ACCENT_GREEN, bold=True)
    fut_tb = add_textbox(s16, 7.0, 4.64, 5.5, 1.95)
    add_paragraphs(
        fut_tb,
        [
            ("AI Alert Summaries: ", "Integrate an LLM node inside n8n for plain-English triage briefings."),
            ("Threat Intelligence: ", "Add automated VirusTotal IP and hash enrichment lookups."),
            ("Broader Coverage: ", "Simulate additional attack techniques and add a Windows endpoint target."),
        ],
        font_size=11,
        space_after=9,
    )

    add_transition_and_animations(s16, [prob_card, lim_card, fut_card], transition_type="fade")

    # =========================================================================
    # SLIDE 17: Interview Prep — 30-Second Pitch & Core Q&A (15, Part 1)
    # =========================================================================
    s17 = prs.slides.add_slide(blank)
    add_header_footer(s17, 17, "15 · Interview Preparation (Part 1)", "30-Second Elevator Pitch & Foundational Questions")

    pitch_card = add_rect(s17, 0.6, 1.25, 12.13, 1.22, fill_color=BG_SOFT_GREEN, border_color=ACCENT_GREEN)
    add_textbox(s17, 0.82, 1.34, 3.0, 0.25, "30-SECOND PITCH", font_name=FONT_MONO, font_size=10, color=ACCENT_GREEN, bold=True)
    add_textbox(
        s17, 0.82, 1.6, 11.7, 0.8,
        "\"I built a mini SOC on two laptops. A Kali machine attacks a vulnerable web server, Wazuh detects the attacks, n8n opens a Jira ticket and sends me a Telegram alert, and the attacker's IP is blocked automatically. I ran the attacks against a weak server and a hardened one to measure the difference, and I documented each incident.\"",
        font_name=FONT_SANS, font_size=11.5, color=TEXT_WHITE, italic=True, line_spacing=1.22,
    )

    qa1_tbl = style_table(
        s17, 0.6, 2.65, 12.13, 4.15,
        headers=["Interview Question", "Key Points to Cover in Your Answer"],
        rows=[
            ["What is a SIEM and why did you use Wazuh?",
             "A SIEM collects and correlates logs across systems to raise security alerts. Wazuh is free, widely adopted in industry, and includes lightweight agents plus built-in Active Response."],
            ["How is a SIEM different from SOAR?",
             "A SIEM focuses on detecting threats and generating alerts, whereas SOAR automates the response actions afterward. Here, n8n served as a lightweight SOAR layer."],
            ["How does the detection actually work?",
             "The Wazuh agent ships host and web logs to the server, where rules match attack patterns and thresholds, assigning a severity level and a MITRE ATT&CK tag."],
            ["What is a false positive and did you see one?",
             "A false positive is benign activity mistakenly flagged as malicious. [Use your real tuned example documented in Section 10.]"],
            ["Why did you leave SSH open to the attacker?",
             "It was opened intentionally in Phase A to demonstrate live brute-force detection, and then hardened in Phase B to show how controls sharply reduce risk."],
        ],
        col_widths=[4.25, 7.88],
        font_size=10.5,
    )

    add_transition_and_animations(s17, [pitch_card, qa1_tbl], transition_type="push")

    # =========================================================================
    # SLIDE 18: Interview Prep — Architecture & Design Q&A (15, Part 2)
    # =========================================================================
    s18 = prs.slides.add_slide(blank)
    add_header_footer(s18, 18, "15 · Interview Preparation (Part 2)", "Architecture, Risk & Tooling Trade-Off Questions")

    qa2_tbl = style_table(
        s18, 0.6, 1.32, 12.13, 5.4,
        headers=["Interview Question", "Key Points to Cover in Your Answer"],
        rows=[
            ["What does the firewall do versus Wazuh?",
             "The firewall enforces prevention through a default-deny policy, blocking unauthorized traffic upfront. Wazuh inspects logs to detect malicious behavior and triggers automated containment."],
            ["What are the risks of automatic IP blocking?",
             "Automated blocks risk locking out legitimate users or even yourself, and attackers can potentially abuse spoofed source IPs. That is why time-limited blocks are used."],
            ["What would you improve in the next version?",
             "Add a network intrusion sensor like Suricata, test additional attack techniques, integrate AI-generated alert summaries, and expand the lab to a larger multi-host network."],
            ["Why did you choose n8n instead of a custom script?",
             "n8n provides a visual workflow that is fast to modify, includes built-in Jira and Telegram integrations out of the box, and is much easier to explain clearly in an architecture diagram."],
        ],
        col_widths=[4.35, 7.78],
        font_size=11.5,
        header_font_size=11,
    )

    add_transition_and_animations(s18, [qa2_tbl], transition_type="fade")

    # =========================================================================
    # SLIDE 19: Safety & Ethics (16)
    # =========================================================================
    s19 = prs.slides.add_slide(blank)
    add_header_footer(s19, 19, "16 · Safety & Ethics", "Responsible Lab Operation & Credential Hygiene")

    eth_intro = add_rect(s19, 0.6, 1.3, 12.13, 0.78, fill_color=BG_CARD, border_color=BORDER_GREEN_SOFT)
    add_textbox(
        s19, 0.8, 1.38, 11.73, 0.62,
        "Operating offensive tools and deliberately vulnerable software requires strict operational discipline to keep both your home network and your public portfolio safe.",
        font_name=FONT_SANS, font_size=12, color=TEXT_BODY, valign=MSO_ANCHOR.MIDDLE,
    )

    eth_rules = [
        ("RULE 01 · AUTHORIZED TARGETS ONLY", "Attack Only Your Own Machines",
         "Run Kali tools exclusively against hardware you own on your private lab subnet. Never test against external hosts or shared networks."),
        ("RULE 02 · ZERO INTERNET EXPOSURE", "Keep DVWA Off the Internet",
         "Never enable router port forwarding or expose the vulnerable Dell web server publicly. Keep all testing strictly behind your home router."),
        ("RULE 03 · SECRET HYGIENE", "Protect API Tokens & Passwords",
         "Keep Jira API tokens, Telegram BotFather tokens, and lab passwords out of screenshots, slide decks, and public GitHub repositories."),
        ("RULE 04 · CLEAN DECOMMISSIONING", "Remove or Lock Down DVWA",
         "Once all testing, measurements, and demo recordings are complete, shut down, remove, or strictly lock down the DVWA application."),
    ]
    eth_cards = []
    for idx, (tag, hd, body) in enumerate(eth_rules):
        r = idx // 2
        c = idx % 2
        x = 0.6 + c * 6.18
        y = 2.28 + r * 2.25
        card = add_rect(s19, x, y, 5.95, 2.05, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
        add_textbox(s19, x + 0.22, y + 0.16, 5.5, 0.28, tag, font_name=FONT_MONO, font_size=10, color=ACCENT_GREEN, bold=True)
        add_textbox(s19, x + 0.22, y + 0.48, 5.5, 0.34, hd, font_name=FONT_SANS, font_size=15, color=TEXT_WHITE, bold=True)
        add_textbox(s19, x + 0.22, y + 0.9, 5.5, 0.98, body, font_name=FONT_SANS, font_size=11.5, color=TEXT_BODY, line_spacing=1.24)
        eth_cards.append(card)

    add_transition_and_animations(s19, [eth_intro, *eth_cards], transition_type="fade")

    # =========================================================================
    # SLIDE 20: Appendix — 8-Day Execution Schedule
    # =========================================================================
    s20 = prs.slides.add_slide(blank)
    add_header_footer(s20, 20, "Appendix · Execution Roadmap", "8-Day Build, Testing & Documentation Schedule")

    days = [
        ("DAY 01", "Base Server & Firewall", "Install Ubuntu Server, configure static IP, and enable UFW rules on the Dell laptop."),
        ("DAY 02", "Target & Attacker VMs", "Deploy DVWA and the Kali VM, then verify bridged network reachability."),
        ("DAY 03", "SIEM Infrastructure", "Install the Wazuh server VM and enroll the Wazuh agent on the Dell target."),
        ("DAY 04", "SSH Brute Force", "Execute Scenario 1 SSH brute-force attacks and validate Wazuh detection."),
        ("DAY 05", "SQLi & Custom Rules", "Execute Scenario 2 SQL injection attacks and write custom detection rules."),
        ("DAY 06", "SOAR Automation", "Connect Wazuh webhooks to n8n for automated Jira tickets and Telegram alerts."),
        ("DAY 07", "Hardening & Phase B", "Enable Active Response IP blocking, harden the server, and run Phase B tests."),
        ("DAY 08", "Deliverables & Wrap-Up", "Compile Phase A/B metrics, clean diagrams, incident reports, and demo video."),
    ]
    day_cards = []
    for idx, (d_tag, d_hd, d_desc) in enumerate(days):
        r = idx // 4
        c = idx % 4
        x = 0.6 + c * 3.08
        y = 1.35 + r * 2.65
        dc = add_rect(s20, x, y, 2.88, 2.42, fill_color=BG_CARD, border_color=BORDER_GREEN_SOFT if idx >= 6 else BORDER_SUBTLE)
        add_badge(s20, x + 0.16, y + 0.16, 1.05, 0.32, d_tag, font_size=10)
        add_textbox(s20, x + 0.16, y + 0.62, 2.56, 0.42, d_hd, font_name=FONT_SANS, font_size=13.5, color=TEXT_WHITE, bold=True)
        add_textbox(s20, x + 0.16, y + 1.08, 2.56, 1.18, d_desc, font_name=FONT_SANS, font_size=10.5, color=TEXT_BODY, line_spacing=1.22)
        day_cards.append(dc)

    add_transition_and_animations(s20, day_cards, transition_type="fade")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    print(f"Saved presentation to {output_path} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    out = Path(r"C:\Users\farsa\.gemini\antigravity\scratch\mini-soc-presentation\Mini_SOC_Attack_Detection_Lab.pptx")
    build_deck(out)
