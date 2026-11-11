"""Build the COMP1110 Group 18 final presentation deck."""
import os

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_LINE
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image

ASSETS = os.path.join('output', 'slides')
OUT_DIR = 'FinalPresentationSlide'
OUT = os.path.join(OUT_DIR, 'COMP1110_Group18_Final_Presentation.pptx')

W, H = 13.333, 7.5
INK = RGBColor(0x1F, 0x29, 0x33)
MUTED = RGBColor(0x5B, 0x64, 0x70)
TEAL = RGBColor(0x0E, 0x7C, 0x86)
AMBER = RGBColor(0xD9, 0x9A, 0x1E)
PAPER = RGBColor(0xF7, 0xF3, 0xEA)
LINE = RGBColor(0xD9, 0xD2, 0xC3)
RED = RGBColor(0xC0, 0x39, 0x2B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SOFT = RGBColor(0xC9, 0xD1, 0xD9)
FONT = 'Segoe UI'
MONO = 'Consolas'


# ---------------------------------------------------------------- helpers
def rect(slide, x, y, w, h, fill=None, line=None, rounded=False, radius=0.08):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        shp.adjustments[0] = radius
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(1)
    # 去掉主题样式自带的阴影/描边，避免每个卡片都有一圈投影
    style = shp._element.find(qn('p:style'))
    if style is not None:
        shp._element.remove(style)
    shp.text_frame.text = ''
    return shp


def text(slide, x, y, w, h, content, size=16, bold=False, color=INK, font=FONT,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0, italic=False,
         spacing_pt=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, line in enumerate(content.split('\n')):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        if spacing_pt:
            p.space_after = Pt(spacing_pt)
        run = p.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
        run.font.name = font
    return tb


def _bullet(p, char='•', color=TEAL):
    pPr = p._p.get_or_add_pPr()
    pPr.set('marL', '220000')
    pPr.set('indent', '-220000')
    buClr = etree.SubElement(pPr, qn('a:buClr'))
    srgb = etree.SubElement(buClr, qn('a:srgbClr'))
    srgb.set('val', '%02X%02X%02X' % (color[0], color[1], color[2]))
    buFont = etree.SubElement(pPr, qn('a:buFont'))
    buFont.set('typeface', 'Arial')
    buChar = etree.SubElement(pPr, qn('a:buChar'))
    buChar.set('char', char)


def bullets(slide, x, y, w, h, items, size=15.5, gap=7, color=INK,
            bullet_color=TEAL, spacing=1.12):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    first = True
    for lead, rest in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        p.line_spacing = spacing
        p.space_before = Pt(0 if first else gap)
        _bullet(p, '•', bullet_color)
        first = False
        if lead:
            r = p.add_run()
            r.text = lead
            r.font.size = Pt(size)
            r.font.bold = True
            r.font.color.rgb = color
            r.font.name = FONT
        if rest:
            r = p.add_run()
            r.text = (' ' if lead else '') + rest
            r.font.size = Pt(size)
            r.font.color.rgb = color
            r.font.name = FONT
    return tb


def card(slide, x, y, w, h, title, body, accent=TEAL, title_size=16.5,
         body_size=12.5, fill=PAPER):
    rect(slide, x, y, w, h, fill=fill, line=LINE, rounded=True)
    rect(slide, x + 0.02, y + 0.2, 0.055, h - 0.4, fill=accent)
    text(slide, x + 0.28, y + 0.18, w - 0.46, 0.4, title, size=title_size,
         bold=True, color=INK)
    text(slide, x + 0.28, y + 0.62, w - 0.46, h - 0.75, body, size=body_size,
         color=MUTED, spacing=1.15)


def stat(slide, x, y, w, h, big, label, color=TEAL, big_size=27, label_size=12):
    rect(slide, x, y, w, h, fill=PAPER, line=LINE, rounded=True)
    text(slide, x + 0.22, y + 0.14, w - 0.4, 0.55, big, size=big_size, bold=True,
         color=color)
    text(slide, x + 0.22, y + 0.14 + big_size / 72 + 0.12, w - 0.4, h - 0.6,
         label, size=label_size, color=MUTED, spacing=1.05)


def picture(slide, name, x, y, w=None, h=None):
    path = os.path.join(ASSETS, name)
    iw, ih = Image.open(path).size
    ratio = iw / ih
    if w is None:
        w = h * ratio
    if h is None:
        h = w / ratio
    slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    return w, h


def chip(slide, x, y, w, h, label, size=11.5, fill=WHITE, line=LINE, color=MUTED):
    rect(slide, x, y, w, h, fill=fill, line=line, rounded=True, radius=0.25)
    text(slide, x, y + (h - 0.28) / 2 - 0.02, w, 0.3, label, size=size,
         color=color, align=PP_ALIGN.CENTER)


def table(slide, x, y, w, h, data, col_widths, font=11, header_font=11,
          first_col_left=True, row_h=0.32):
    shape = slide.shapes.add_table(len(data), len(data[0]), Inches(x), Inches(y),
                                   Inches(w), Inches(h))
    tbl = shape.table
    tblPr = tbl._tbl.tblPr
    style = tblPr.find(qn('a:tableStyleId'))
    if style is None:
        style = etree.SubElement(tblPr, qn('a:tableStyleId'))
    style.text = '{2D5ABB26-0587-4C30-8999-92F81FD0307C}'
    tbl.first_row = False
    tbl.horz_banding = False
    for i, cw in enumerate(col_widths):
        tbl.columns[i].width = Inches(cw)
    tbl.rows[0].height = Inches(0.36)
    for r in range(1, len(data)):
        tbl.rows[r].height = Inches(row_h)
    for r, row in enumerate(data):
        for c, value in enumerate(row):
            cell = tbl.cell(r, c)
            cell.margin_left = Inches(0.09)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = INK
            else:
                cell.fill.fore_color.rgb = WHITE if r % 2 else PAPER
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if (c == 0 and first_col_left) else PP_ALIGN.CENTER
            run = p.add_run()
            run.text = str(value)
            run.font.size = Pt(header_font if r == 0 else font)
            run.font.bold = (r == 0)
            run.font.color.rgb = WHITE if r == 0 else INK
            run.font.name = FONT
    return shape


PART_COLORS = {'1': TEAL, '2': TEAL, '3': TEAL, '4': TEAL, '5': TEAL}


def content_slide(prs, part, title, num, notes=''):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    rect(slide, 0, 0, W, H, fill=WHITE)
    text(slide, 0.7, 0.3, 11.5, 0.3, part, size=10, bold=True, color=TEAL)
    text(slide, 0.7, 0.6, 11.95, 0.9, title, size=25, bold=True, color=INK)
    rect(slide, 0.72, 1.48, 1.45, 0.05, fill=AMBER)
    rect(slide, 0.7, 7.03, 11.93, 0.008, fill=LINE)
    text(slide, 0.7, 7.1, 7, 0.26, 'COMP1110 · Group 18 · Final Presentation',
         size=8.5, color=MUTED)
    text(slide, 11.6, 7.1, 1.0, 0.26, f'{num:02d}', size=8.5, color=MUTED,
         align=PP_ALIGN.RIGHT)
    if notes:
        slide.notes_slide.notes_text_frame.text = notes
    return slide


# ---------------------------------------------------------------- slides
def slide_title(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    rect(slide, 0, 0, W, H, fill=INK)
    text(slide, 0.85, 0.75, 7.6, 0.3,
         'COMP1110  ·  COMPUTING AND DATA SCIENCE IN EVERYDAY LIFE',
         size=10.5, bold=True, color=AMBER)
    text(slide, 0.85, 1.35, 7.3, 1.9, 'Safe Room Clearing\nwith 120° Vision',
         size=38, bold=True, color=WHITE, spacing=1.02)
    text(slide, 0.85, 3.55, 7.0, 1.0,
         'Finding the minimum number of guards — and their paths and turning plans',
         size=17, color=SOFT, spacing=1.2)
    rect(slide, 0.87, 4.9, 1.8, 0.05, fill=AMBER)
    text(slide, 0.85, 5.15, 7.2, 0.35,
         'Yuxuan Fu  ·  Shangwen Hu  ·  Yining Xie  ·  Mengcun Sun  ·  Liansong Wang',
         size=12, color=WHITE)
    text(slide, 0.85, 5.6, 7.0, 0.3, 'Group 18  ·  Final Presentation  ·  November 2026',
         size=10.5, color=SOFT)
    picture(slide, 'fig_title.png', 8.6, 1.45, w=3.95)
    slide.notes_slide.notes_text_frame.text = (
        'Good morning. We are Group 18. Our question: how few guards does it take to '
        'safely clear a museum floor — and what route should they walk?')
    return slide


def slide_problem(prs):
    s = content_slide(prs, 'PART 1 · THE PROBLEM',
                      'A museum must be cleared — with as few guards as possible', 2,
                      'Motivate with the Louvre. Land the question: minimum guards plus a plan.')
    text(s, 0.7, 1.75, 7.2, 2.1,
         'In 2025 the Louvre suffered its first theft in 27 years. Museums rely on guards '
         'walking fixed patrol routes with flashlights: every blind corner is a risk, and '
         'every extra guard costs money.',
         size=15.5, color=INK, spacing=1.25)
    bullets(s, 0.7, 3.55, 7.3, 2.2, [
        ('An intruder can be anywhere.', 'We assume the worst case: if a cell has a clear '
         'line to a guard, it can see the guard.'),
        ('A guard sees a 120° fan,', 'and walls block the line of sight.'),
        ('We want the smallest number of guards,', 'plus a concrete route and turning plan.'),
    ], size=14.5, gap=9)
    stat(s, 8.55, 1.75, 4.05, 1.15, '120°', 'field of view; walls block the sight line')
    stat(s, 8.55, 3.1, 4.05, 1.15, '6', 'actions per guard step (4 moves + 2 turns)')
    stat(s, 8.55, 4.45, 4.05, 1.15, '1 / 2 / 3+', 'guards we compare on every map')
    rect(s, 0.7, 5.95, 11.9, 0.85, fill=PAPER, line=LINE, rounded=True)
    rect(s, 0.72, 6.1, 0.055, 0.55, fill=AMBER)
    text(s, 1.0, 6.12, 11.3, 0.55,
         'How few guards can clear the whole floor — and what route keeps them unseen?',
         size=18, italic=True, color=INK)
    return s


def slide_model(prs):
    s = content_slide(prs, 'PART 1 · THE PROBLEM',
                      'Model: a grid map, a flashlight, and a worst-case intruder', 3,
                      'Three rules only. Keep them crisp; the figure on the next slide shows what they mean.')
    card(s, 0.7, 1.8, 3.85, 2.45, 'Grid world',
         'The floor plan is a 2D array: 0 = floor, 1 = wall.\n\n'
         'Guards move to a 4-neighbour cell. All floor cells are connected and there is '
         'one entrance.', body_size=12.5)
    card(s, 4.74, 1.8, 3.85, 2.45, '120° flashlight',
         'A guard sees every cell inside a 120° fan — unless a wall blocks the line of '
         'sight.\n\nTurning is discrete: δ = 30° or 60° per step.', body_size=12.5)
    card(s, 8.78, 1.8, 3.85, 2.45, 'Worst-case intruder',
         'Intruders never move, and their position is unknown.\n\n'
         'If a cell has a clear line to a guard, we assume it can see the guard — whatever '
         'way it faces.', body_size=12.5)
    rect(s, 0.7, 4.6, 11.9, 1.55, fill=INK, rounded=True)
    text(s, 1.0, 4.8, 11.3, 0.45,
         'Safety rule: a guard may never be seen before it sees the intruder.',
         size=18, bold=True, color=WHITE)
    text(s, 1.0, 5.3, 11.3, 0.6,
         'So the rule is checked at every step — not only at the end — and a clearing is '
         'complete only when every floor cell has been seen.',
         size=12.5, color=SOFT, spacing=1.1)
    return s


def slide_safety(prs):
    s = content_slide(prs, 'PART 1 · THE PROBLEM',
                      'Safe, complete — and why three guards always suffice', 4,
                      'Walk the figure: amber = seen, red = sees you but unseen. Point out 1/2/3 cones.')
    bullets(s, 0.7, 1.7, 5.9, 1.5, [
        ('Safe:', 'every uncleared cell that can see a guard is also seen by a guard.'),
        ('Complete:', 'every floor cell has been seen at some point.'),
    ], size=14, gap=8)
    bullets(s, 6.9, 1.7, 5.7, 1.5, [
        ('One guard, 120°:', 'a blind sector that can see the guard — unsafe.'),
        ('Three guards, 360°:', 'every direction is covered — so three always suffice.'),
    ], size=14, gap=8)
    picture(s, 'fig_model.png', 2.2, 3.15, w=8.9)
    text(s, 0.7, 6.7, 11.9, 0.25,
         'The question is therefore narrow: can one guard, or two, be enough?',
         size=12, italic=True, color=MUTED, align=PP_ALIGN.CENTER)
    return s


def slide_related(prs):
    s = content_slide(prs, 'PART 1 · THE PROBLEM',
                      'Three neighbours — and the gap they leave', 5,
                      'One line per field, then the gap. Do not overclaim novelty.')
    card(s, 0.7, 1.8, 3.85, 2.9, 'Pursuit-evasion',
         'Parsons, 1976: how many searchers catch an arbitrarily fast, adversarial '
         'intruder?\n\nNP-hard even on graphs — so exact results need small instances.',
         body_size=12.5)
    card(s, 4.74, 1.8, 3.85, 2.9, 'φ-searcher',
         'Gerkey, Thrun & Gordon, 2004: one searcher with a limited-angle, infinite-range '
         'view in a continuous polygon.\n\nComplete algorithm, but also NP-hard.',
         body_size=12.5)
    card(s, 8.78, 1.8, 3.85, 2.9, 'Art gallery',
         'Klee, 1973; O’Rourke, 1987: place static cameras so the whole polygon is '
         'covered.\n\nCoverage without movement, turning, or an adversary.',
         body_size=12.5)
    rect(s, 0.7, 5.0, 11.9, 1.25, fill=PAPER, line=LINE, rounded=True)
    rect(s, 0.72, 5.15, 0.055, 0.95, fill=AMBER)
    text(s, 1.0, 5.15, 11.3, 0.9,
         'Gap: a known discrete grid + 120° vision + a first-shot safety rule + joint '
         'path and turning plans for 1–3 guards.\nWe produce solved maps and timings, not '
         'a new complexity result.',
         size=13.5, color=INK, spacing=1.15)
    return s


def slide_representation(prs):
    s = content_slide(prs, 'PART 2 · MODEL & SIMULATOR',
                      'From floor plan to bitmasks', 6,
                      'Everything becomes a bitmask; sight lines are computed once and cached.')
    bullets(s, 0.7, 1.8, 6.0, 4.4, [
        ('Map:', '2D array, 0 = floor, 1 = wall; the entrance cell is S.'),
        ('Visibility:', 'sample the segment between cell centres; a wall cell blocks it.'),
        ('12 facings at 30°:', 'every (cell, facing) gets a visible-cell bitmask.'),
        ('Cleared area:', 'one more bitmask, so safety becomes a bit operation.'),
        ('Cached:', 'the search never recomputes a sight line.'),
    ], size=14.5, gap=10)
    rect(s, 7.15, 1.8, 5.45, 2.55, fill=INK, rounded=True)
    text(s, 7.45, 2.0, 4.9, 2.2,
         'map[x][y]         0 floor / 1 wall\n'
         'vis(pos, face)  →  bit mask\n'
         'cleared         ⊆  floor bits\n'
         'exposed(pos, f) =  los & ~vis\n'
         'safe?              exposed & ~cleared == 0',
         size=12.5, color=RGBColor(0xD8, 0xE2, 0xE8), font=MONO, spacing=1.5)
    text(s, 7.15, 4.5, 5.45, 0.9,
         '25 bits on a 5×5 map, 400 bits on 20×20. Python integers handle both, so one '
         'AND replaces a loop over every cell.',
         size=11.5, color=MUTED, spacing=1.15)
    picture(s, 'fig_mask.png', 0.7, 4.5, w=2.35)
    text(s, 3.35, 4.75, 3.4, 1.4,
         'A single state — one position, one facing — becomes one mask of visible cells.',
         size=11.5, color=MUTED, spacing=1.15)
    return s


def slide_system(prs):
    s = content_slide(prs, 'PART 2 · MODEL & SIMULATOR',
                      'A small, testable simulator in pure Python', 7,
                      'Five stages, shared constants, one algorithm interface. No external data.')
    stages = ['Map (.txt)', 'Visibility\n& safety', 'Search\nBFS / Fast', 'Plan\nmoves + turns',
              'Replay\n& GIF']
    x = 0.7
    for i, label in enumerate(stages):
        rect(s, x, 1.85, 2.05, 0.95, fill=PAPER, line=LINE, rounded=True)
        text(s, x + 0.08, 1.85 + 0.16, 1.9, 0.65, label, size=12.5, bold=True,
             align=PP_ALIGN.CENTER, spacing=1.0)
        if i < len(stages) - 1:
            arrow = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 2.13),
                                       Inches(2.17), Inches(0.18), Inches(0.3))
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = AMBER
            arrow.line.fill.background()
            arrow.shadow.inherit = False
        x += 2.42
    chips = ['constants', 'map_loader', 'simulation', 'search_registry',
             'main · test · bench', 'visualization']
    cw = [1.55, 1.65, 1.6, 1.9, 2.35, 1.95]
    x = 0.7
    for label, w in zip(chips, cw):
        chip(s, x, 3.2, w, 0.42, label, size=10.5)
        x += w + 0.16
    bullets(s, 0.7, 3.95, 11.9, 1.35, [
        ('No external data:', 'hand-made .txt maps; δ is an input.'),
        ('Deterministic:', 'same map and δ → same plan and timing.'),
        ('Verified:', 'every plan is replayed and checked step by step.'),
        ('One interface:', 'BFS and Fast swap through search_registry.'),
    ], size=12.5, gap=5)
    rect(s, 0.7, 5.45, 11.9, 1.4, fill=PAPER, line=LINE, rounded=True)
    runs = [('python main.py', 'pick a map, solve it, watch the replay'),
            ('python test.py', 'compare every registered algorithm'),
            ('python bench.py', '10×10 / 20×20 benchmark with a time cap')]
    x = 1.0
    for cmd, desc in runs:
        text(s, x, 5.62, 3.5, 0.3, cmd, size=12.5, bold=True, color=TEAL, font=MONO)
        text(s, x, 5.97, 3.6, 0.45, desc, size=10, color=MUTED)
        x += 3.9
    return s


def slide_space(prs):
    s = content_slide(prs, 'PART 3 · SEARCH',
                      'The search space: positions × facings × cleared cells', 8,
                      'State tuple, branching, goal. Then the explosion argument.')
    rect(s, 0.7, 1.8, 6.15, 2.55, fill=INK, rounded=True)
    text(s, 1.0, 2.0, 5.6, 2.2,
         'state  = (p1, f1, p2, f2, cleared)\n'
         'action = 6 per guard  →  6  (1 guard)\n'
         '                         36 (2 guards)\n'
         'goal   = cleared == all floor bits',
         size=12.5, color=RGBColor(0xD8, 0xE2, 0xE8), font=MONO, spacing=1.55)
    stat(s, 7.15, 1.8, 2.6, 1.2, '300', 'guard states on 5×5 (12 × 25)')
    stat(s, 9.95, 1.8, 2.6, 1.2, '4,800', 'on 20×20 (12 × 400)')
    stat(s, 7.15, 3.15, 2.6, 1.2, '2^|F|', 'possible cleared sets')
    stat(s, 9.95, 3.15, 2.6, 1.2, '12 / 78', 'initial facings tried')
    bullets(s, 0.7, 4.65, 11.9, 2.1, [
        ('BFS expands level by level,', 'so the first goal found uses the fewest steps.'),
        ('The best plan so far is an upper bound:', 'deeper branches are cut immediately.'),
        ('What explodes is the cleared set:', '2^21 subsets on a 5×5 map — the safety rule '
         'prunes most of them, but not enough.'),
    ], size=14, gap=9)
    return s


def slide_fast(prs):
    s = content_slide(prs, 'PART 3 · SEARCH',
                      'Fast search — without giving up optimality', 9,
                      'Three optimisations. Stress that the plans are identical to BFS.')
    card(s, 0.7, 1.8, 3.85, 2.55, '①  O(1) safety',
         'Precompute exposed(pos, face): cells that can see the guard but are not seen '
         'by it.\n\nA step is safe iff  exposed & ~cleared == 0 — no per-cell loop.',
         body_size=12)
    card(s, 4.74, 1.8, 3.85, 2.55, '②  Precompute & pack',
         'Successors, visible masks and next-state exposure are cached once per '
         '(position, facing).\n\nA whole state becomes one integer: '
         '(cleared << bits) | state_id.', body_size=12)
    card(s, 8.78, 1.8, 3.85, 2.55, '③  Dominance pruning',
         'Same position and facing: a superset of cleared cells at an equal or earlier '
         'depth dominates.\n\nDrop the subset branch — any plan from it still works, '
         'and only clears less.', body_size=12)
    rect(s, 0.7, 4.75, 11.9, 1.0, fill=INK, rounded=True)
    text(s, 1.0, 4.9, 11.3, 0.7,
         'The same optimal plan length as BFS — and up to 6× faster on the benchmark. '
         'The win grows with the state space.',
         size=15, bold=False, color=WHITE, spacing=1.1)
    return s


def slide_setup(prs):
    s = content_slide(prs, 'PART 4 · EXPERIMENTS',
                      'What we measured', 10,
                      'Maps, delta, metrics, and the 600-second cap. Point at the two double-only maps.')
    chips_info = [('5 presets (5×5)', 2.55), ('5 maps (10×10)', 2.55),
                  ('5 maps (20×20)', 2.55), ('600 s cap / case', 2.55)]
    x = 0.7
    for label, w in chips_info:
        chip(s, x, 1.72, w, 0.5, label, size=12, fill=INK, line=INK, color=WHITE)
        x += w + 0.2
    text(s, 0.7, 2.4, 11.9, 0.35,
         'δ = 30° and 60°  ·  metrics: guards, steps, search time  ·  every plan replayed and checked',
         size=13, color=MUTED)
    picture(s, 'fig_maps.png', 0.55, 2.95, w=12.2)
    text(s, 0.7, 6.55, 11.9, 0.35,
         'Each size has two maps that only two guards can clear; the two rooms maps need three or more.',
         size=10.5, italic=True, color=MUTED, align=PP_ALIGN.CENTER)
    return s


def slide_small_results(prs):
    s = content_slide(prs, 'PART 4 · EXPERIMENTS',
                      'Results: 5×5 maps (δ = 30° / 60°)', 11,
                      'Read the table by columns: guards, steps, time. Note delta 60 shortens ring.')
    data = [
        ['Map', 'Guards', 'Steps 30°', 'Steps 60°', 'Fast', 'BFS'],
        ['tiny', '1', '4', '4', '1 ms', '1 ms'],
        ['ring', '1', '10', '9', '5 ms', '5 ms'],
        ['plus', '2', '4', '4', '53 ms', '351 ms'],
        ['rooms', '2', '5', '5', '345 ms', '4,414 ms'],
        ['hall', '2', '3', '3', '135 ms', '1,215 ms'],
    ]
    table(s, 0.7, 1.8, 8.5, 3.3, data, [1.5, 1.2, 1.35, 1.35, 1.55, 1.55], font=13.5,
          header_font=12.5, row_h=0.5)
    stat(s, 9.55, 1.8, 3.05, 1.15, '2', 'guards on plus / rooms / hall', big_size=24)
    stat(s, 9.55, 3.1, 3.05, 1.15, '1', 'guard on tiny / ring', big_size=24)
    stat(s, 9.55, 4.4, 3.05, 1.15, '10 → 9', 'steps on ring when δ = 60°', big_size=22)
    text(s, 0.7, 5.25, 8.5, 1.2,
         'Open halls need two guards; corridors and pillar rooms need one. '
         'Fast ≈ BFS on tiny maps — the overhead only pays off when the state space grows.',
         size=12.5, color=MUTED, spacing=1.2)
    text(s, 0.7, 6.55, 8.5, 0.3,
         '“Guards” = the smallest n with a verified plan; times are search-only, same machine.',
         size=9.5, italic=True, color=MUTED)
    return s


def slide_big_results(prs):
    s = content_slide(prs, 'PART 4 · EXPERIMENTS',
                      'Results: scaling to 10×10 and 20×20', 12,
                      'Chart first: bars are search time, log scale. Then the four headline cases.')
    picture(s, 'fig_perf.png', 0.5, 1.7, w=7.95)
    data = [
        ['Map', 'Guards', 'Steps', 'Fast'],
        ['t20_cross', '2', '3', '0.03 s'],
        ['t20_cross_bend', '2', '6', '0.29 s'],
        ['t20_pillars', '1', '47', '10.72 s'],
        ['t20_ring', '1', '36', '0.17 s'],
    ]
    table(s, 8.75, 1.75, 3.9, 1.95, data, [1.5, 0.8, 0.7, 0.9], font=9.5,
          header_font=9.5, row_h=0.3)
    bullets(s, 8.75, 3.95, 3.95, 2.6, [
        ('10×10:', 'every case ≤ 1.5 s.'),
        ('20×20 worst:', '47 steps — 10.7 s vs 40.5 s for BFS.'),
        ('All 20 cases', 'finished under the 600 s cap: no timeouts.'),
        ('rooms maps:', 'two guards are not enough (3+).'),
    ], size=11, gap=7)
    text(s, 0.7, 5.45, 7.6, 0.5,
         'Search time only (δ = 30°, same machine); both return plans of the same length.',
         size=10, italic=True, color=MUTED)
    return s


def slide_demo(prs):
    s = content_slide(prs, 'PART 4 · EXPERIMENTS',
                      'Demo: pick a size, pick a map, watch the plan', 13,
                      'Play the screen recording here; point at the size menu, the map list and the replay.')
    steps = [
        ('1', 'Choose a size', '5×5, 10×10 or 20×20.'),
        ('2', 'Choose a map', 'Presets, benchmark maps, or a random maze.'),
        ('3', 'Choose an algorithm', 'Fast (default) or BFS.'),
        ('4', 'Read the result', 'Guards, steps, facing — then the replay / GIF.'),
    ]
    y = 1.8
    for num, head, body in steps:
        rect(s, 0.7, y, 4.2, 1.0, fill=PAPER, line=LINE, rounded=True)
        text(s, 0.9, y + 0.18, 0.4, 0.55, num, size=20, bold=True, color=TEAL)
        text(s, 1.35, y + 0.14, 3.35, 0.3, head, size=13, bold=True, color=INK)
        text(s, 1.35, y + 0.47, 3.35, 0.45, body, size=10.5, color=MUTED)
        y += 1.18
    frame = rect(s, 5.25, 1.8, 7.4, 4.75, fill=RGBColor(0xF2, 0xF2, 0xF2), line=LINE,
                 rounded=True)
    frame.line.dash_style = MSO_LINE.DASH
    text(s, 5.25, 3.65, 7.4, 0.55, '▶  code demo recording', size=22, bold=True,
         color=MUTED, align=PP_ALIGN.CENTER)
    text(s, 5.25, 4.25, 7.4, 0.4, 'insert the screen recording here', size=11,
         color=MUTED, align=PP_ALIGN.CENTER)
    text(s, 0.7, 6.75, 11.9, 0.3,
         'python main.py  ·  choose 1 (preset)  →  size  →  map  →  Fast  →  watch the replay',
         size=10, italic=True, color=MUTED)
    return s


def slide_analysis(prs):
    s = content_slide(prs, 'PART 5 · WHAT WE LEARNED',
                      'What decides the number of guards?', 14,
                      'Three map archetypes. Then the runtime observation: area and plan length, not grid size.')
    card(s, 0.7, 1.8, 3.85, 3.0, 'Corridors & cover → 1 guard',
         'ring: 16 steps\ntiny: 4 steps\n20×20 pillars: 47 steps\n\nWalls hide the guard '
         'until the next cell is seen.', accent=TEAL, body_size=12.5)
    card(s, 4.74, 1.8, 3.85, 3.0, 'Junctions & halls → 2 guards',
         'plus: 4 steps\nhall: 3 steps\ncross_bend: 9 steps\n\nOne guard cannot cover '
         'three arms; two cones can.', accent=AMBER, body_size=12.5)
    card(s, 8.78, 1.8, 3.85, 3.0, 'Open rooms → 3+ guards',
         '10×10 rooms: 3+\n20×20 rooms: 2 guards not enough\n\nNothing blocks the view, so '
         '360° coverage needs three cones.', accent=RED, body_size=12.5)
    rect(s, 0.7, 5.1, 11.9, 1.1, fill=PAPER, line=LINE, rounded=True)
    text(s, 1.0, 5.25, 11.3, 0.8,
         'Runtime follows open area and plan length, not the grid size: '
         '20×20 ring (36 steps) takes 0.17 s, while 20×20 pillars (47 steps) takes 10.7 s.',
         size=14, color=INK, spacing=1.15)
    return s


def slide_close(prs):
    s = content_slide(prs, 'PART 5 · WHAT WE LEARNED',
                      'Limits and what we take away', 15,
                      'Be honest about limits, land the takeaway, thank the audience.')
    card(s, 0.7, 1.75, 5.95, 2.7, 'Limits',
         'Grid and fixed δ — not continuous motion.\n'
         'Worst-case intruder — deliberately pessimistic.\n'
         'Only 1- and 2-guard search; 3+ is reported, not planned.\n'
         'Worst case is exponential: 20×20 is our practical limit.\n'
         'Small, hand-made maps — no real building data.',
         accent=RED, body_size=11.5)
    rect(s, 0.7, 4.75, 5.95, 1.45, fill=INK, rounded=True)
    text(s, 1.0, 4.75, 5.4, 1.45,
         'Takeaway: optimal clearing is a search problem — and bitmasks plus dominance '
         'make it practical on a 20×20 grid.',
         size=13.5, bold=True, color=WHITE, spacing=1.15, anchor=MSO_ANCHOR.MIDDLE)
    picture(s, 'fig_demo.png', 7.1, 1.75, w=5.15)
    text(s, 7.1, 4.55, 5.4, 0.3, 'python main.py — replay and GIF in output/',
         size=10, color=MUTED)
    text(s, 7.1, 5.05, 5.4, 0.8, 'Thank you — questions?', size=30, bold=True, color=TEAL)
    return s


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    slide_title(prs)
    slide_problem(prs)
    slide_model(prs)
    slide_safety(prs)
    slide_related(prs)
    slide_representation(prs)
    slide_system(prs)
    slide_space(prs)
    slide_fast(prs)
    slide_setup(prs)
    slide_small_results(prs)
    slide_big_results(prs)
    slide_demo(prs)
    slide_analysis(prs)
    slide_close(prs)
    prs.save(OUT)
    print('saved', OUT, 'slides:', len(prs.slides))


if __name__ == '__main__':
    main()
