"""
Generates a polished, executive 15-slide 16:9 PowerPoint (.pptx) presentation
for the Quadtree Image Compressor DAA project with 350-DPI Computer Modern
LaTeX equations, custom vector diagrams, live app screenshots, and full
presenter speaker notes on every slide.
"""

import os
import io
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'mathtext.fontset': 'cm'
})

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(ROOT, 'report', 'figures')
OUT_PPTX = os.path.join(ROOT, 'presentation', 'DAA_Quadtree_Presentation.pptx')

# Refined Swiss-Academic Palette matching QuadStudio
NAVY = RGBColor(0x0F, 0x17, 0x2A)
NAVY_CARD = RGBColor(0x1E, 0x29, 0x3B)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
BLUE = RGBColor(0x25, 0x63, 0xEB)
BLUE_LIGHT = RGBColor(0x93, 0xC5, 0xFD)
BLUE_DARK = RGBColor(0x1E, 0x3A, 0x8A)
BLUE_SOFT = RGBColor(0xEF, 0xF6, 0xFF)
EMERALD = RGBColor(0x05, 0x96, 0x69)
EMERALD_LIGHT = RGBColor(0x6E, 0xE7, 0xB7)
EMERALD_DARK = RGBColor(0x06, 0x5F, 0x46)
EMERALD_SOFT = RGBColor(0xEC, 0xFD, 0xF5)
AMBER = RGBColor(0xD9, 0x77, 0x06)
AMBER_DARK = RGBColor(0x92, 0x40, 0x0E)
AMBER_SOFT = RGBColor(0xFF, 0xFB, 0xEB)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
SUBTLE_LINE = RGBColor(0xE2, 0xE8, 0xF0)


def set_notes(slide, text):
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text.strip()


def set_slide_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def render_latex_png(latex_lines, fontsize=16, text_color='#0F172A', bg_color='#F8FAFC', width_in=7.6):
    """Renders crisp Computer Modern LaTeX lines to a 350-DPI PNG BytesIO stream."""
    h_in = max(0.75, 0.56 * len(latex_lines) + 0.30)
    fig = plt.figure(figsize=(width_in, h_in), dpi=350)
    fig.patch.set_facecolor(bg_color)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis('off')
    ax.set_facecolor(bg_color)
    n = len(latex_lines)
    for i, line in enumerate(latex_lines):
        y = 1.0 - (i + 0.5) / n
        ax.text(0.5, y, line, ha='center', va='center', fontsize=fontsize, color=text_color)
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=350, bbox_inches='tight', pad_inches=0.10, facecolor=bg_color)
    plt.close(fig)
    buf.seek(0)
    return buf


def render_quadtree_ds_diagram():
    """Creates a crisp 350-DPI visual showing 2D square subdivision mapped to its 4-ary Quadtree."""
    fig, ax = plt.subplots(figsize=(6.4, 3.7), dpi=350)
    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 6.2)
    ax.axis('off')

    # Left: 2D Square Image Grid
    ax.add_patch(patches.Rectangle((0.35, 1.35), 3.8, 3.8, facecolor='#EFF6FF', edgecolor='#1D4ED8', lw=2.0))
    ax.plot([2.25, 2.25], [1.35, 5.15], color='#2563EB', lw=1.6)
    ax.plot([0.35, 4.15], [3.25, 3.25], color='#2563EB', lw=1.6)
    # Subdivide NE quadrant
    ax.add_patch(patches.Rectangle((2.25, 3.25), 1.9, 1.9, facecolor='#DBEAFE', edgecolor='#1D4ED8', lw=1.5))
    ax.plot([3.20, 3.20], [3.25, 5.15], color='#2563EB', lw=1.2)
    ax.plot([2.25, 4.15], [4.20, 4.20], color='#2563EB', lw=1.2)

    ax.text(1.30, 4.20, 'NW', ha='center', va='center', fontsize=12, fontweight='bold', color='#065F46')
    ax.text(1.30, 2.30, 'SW', ha='center', va='center', fontsize=12, fontweight='bold', color='#065F46')
    ax.text(3.20, 2.30, 'SE', ha='center', va='center', fontsize=12, fontweight='bold', color='#065F46')
    ax.text(2.72, 4.68, 'NW', ha='center', va='center', fontsize=8.5, fontweight='bold', color='#1D4ED8')
    ax.text(3.68, 4.68, 'NE', ha='center', va='center', fontsize=8.5, fontweight='bold', color='#1D4ED8')
    ax.text(2.72, 3.72, 'SW', ha='center', va='center', fontsize=8.5, fontweight='bold', color='#1D4ED8')
    ax.text(3.68, 3.72, 'SE', ha='center', va='center', fontsize=8.5, fontweight='bold', color='#1D4ED8')
    ax.text(2.25, 0.85, r'2D Image Grid ($N \times N$)', ha='center', va='center', fontsize=10, color='#334155', fontweight='bold')

    # Connecting Arrow
    ax.annotate('', xy=(5.55, 3.25), xytext=(4.45, 3.25),
                arrowprops=dict(arrowstyle='->', color='#475569', lw=2.2))

    # Right: Corresponding 4-ary Tree
    rx, ry = 8.1, 4.85
    l1_xs = [6.3, 7.5, 8.7, 9.9]
    l1_y = 3.25
    l1_lbls = ['NW', 'NE', 'SW', 'SE']
    l1_leaf = [True, False, True, True]

    for x, lbl, is_l in zip(l1_xs, l1_lbls, l1_leaf):
        ax.plot([rx, x], [ry - 0.32, l1_y + 0.30], color='#94A3B8', lw=1.4, zorder=1)
        fc = '#ECFDF5' if is_l else '#DBEAFE'
        ec = '#059669' if is_l else '#1D4ED8'
        tc = '#065F46' if is_l else '#1E3A8A'
        ax.add_patch(patches.Circle((x, l1_y), 0.32, facecolor=fc, edgecolor=ec, lw=1.8, zorder=3))
        ax.text(x, l1_y, lbl, ha='center', va='center', fontsize=8.5, fontweight='bold', color=tc, zorder=4)

    # Root circle
    ax.add_patch(patches.Circle((rx, ry), 0.36, facecolor='#DBEAFE', edgecolor='#1D4ED8', lw=2.0, zorder=3))
    ax.text(rx, ry, 'Root', ha='center', va='center', fontsize=8.5, fontweight='bold', color='#1E3A8A', zorder=4)

    # Level 2 under NE
    l2_xs = [6.45, 7.15, 7.85, 8.55]
    l2_y = 1.75
    for x in l2_xs:
        ax.plot([7.5, x], [l1_y - 0.32, l2_y + 0.22], color='#94A3B8', lw=1.2, zorder=1)
        ax.add_patch(patches.Circle((x, l2_y), 0.22, facecolor='#ECFDF5', edgecolor='#059669', lw=1.6, zorder=3))

    ax.text(8.1, 0.85, r'4-ary Tree ($I=2,\; L=7,\; M=9$)', ha='center', va='center', fontsize=10, color='#334155', fontweight='bold')

    # Legend at bottom
    ax.add_patch(patches.Circle((3.25, 0.25), 0.14, facecolor='#DBEAFE', edgecolor='#1D4ED8', lw=1.6))
    ax.text(3.52, 0.25, 'Internal Node (Splits into 4)', va='center', fontsize=8.8, color='#334155')
    ax.add_patch(patches.Circle((6.85, 0.25), 0.14, facecolor='#ECFDF5', edgecolor='#059669', lw=1.6))
    ax.text(7.12, 0.25, 'Leaf Node (Mean RGB)', va='center', fontsize=8.8, color='#334155')

    ax.set_title('Dyadic Spatial Subdivision & Tree Correspondence', fontsize=11, fontweight='bold', color='#0F172A', pad=4)

    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=350, bbox_inches='tight', pad_inches=0.06, facecolor='#FFFFFF')
    plt.close(fig)
    buf.seek(0)
    return buf


def place_picture_fit(slide, img_source, left, top, max_w, max_h, border_color=None):
    """Places an image cleanly centered inside (left, top, max_w, max_h) preserving aspect ratio."""
    if isinstance(img_source, str):
        with Image.open(img_source) as im:
            iw, ih = im.size
    else:
        pos = img_source.tell()
        with Image.open(img_source) as im:
            iw, ih = im.size
        img_source.seek(pos)

    aspect = iw / ih
    if max_w / aspect <= max_h:
        draw_w = max_w
        draw_h = max_w / aspect
    else:
        draw_h = max_h
        draw_w = max_h * aspect

    x = left + (max_w - draw_w) / 2.0
    y = top + (max_h - draw_h) / 2.0

    if border_color is not None:
        frame = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x - 0.05), Inches(y - 0.05), Inches(draw_w + 0.10), Inches(draw_h + 0.10)
        )
        frame.fill.solid()
        frame.fill.fore_color.rgb = WHITE
        frame.line.color.rgb = border_color
        frame.line.width = Pt(1.1)
        frame.adjustments[0] = 0.02

    slide.shapes.add_picture(img_source, Inches(x), Inches(y), width=Inches(draw_w), height=Inches(draw_h))


def add_header(slide, kicker, title, slide_num, total=15, dark=False):
    # Top accent bar on light slides
    if not dark:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
        bar.fill.solid()
        bar.fill.fore_color.rgb = BLUE
        bar.line.fill.background()

    # Kicker
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.28), Inches(10.5), Inches(0.28))
    p = tb.text_frame.paragraphs[0]
    p.text = kicker.upper()
    p.font.size = Pt(10)
    p.font.bold = True
    p.font.name = 'Segoe UI'
    p.font.color.rgb = BLUE_LIGHT if dark else BLUE

    # Title
    tb2 = slide.shapes.add_textbox(Inches(0.65), Inches(0.54), Inches(11.8), Inches(0.56))
    p2 = tb2.text_frame.paragraphs[0]
    p2.text = title
    p2.font.size = Pt(24)
    p2.font.bold = True
    p2.font.name = 'Segoe UI'
    p2.font.color.rgb = WHITE if dark else NAVY

    # Crisp divider line
    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.16), Inches(12.03), Inches(0.02))
    rule.fill.solid()
    rule.fill.fore_color.rgb = RGBColor(0x33, 0x41, 0x55) if dark else SUBTLE_LINE
    rule.line.fill.background()

    # Footer Left + Right
    fl = slide.shapes.add_textbox(Inches(0.65), Inches(7.06), Inches(8.0), Inches(0.28))
    pl = fl.text_frame.paragraphs[0]
    pl.text = "QuadStudio  |  Region Quadtree Image Compression  ·  Design & Analysis of Algorithms"
    pl.font.size = Pt(9.2)
    pl.font.name = 'Segoe UI'
    pl.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8) if dark else MUTED

    fr = slide.shapes.add_textbox(Inches(10.6), Inches(7.06), Inches(2.08), Inches(0.28))
    pr = fr.text_frame.paragraphs[0]
    pr.alignment = PP_ALIGN.RIGHT
    pr.text = f"Slide {slide_num} / {total}"
    pr.font.size = Pt(9.2)
    pr.font.bold = True
    pr.font.name = 'Segoe UI'
    pr.font.color.rgb = BLUE_LIGHT if dark else BLUE


def add_card(slide, left, top, width, height, title, bullets,
             bg=LIGHT_BG, border=BORDER, accent=None, title_color=BLUE_DARK,
             text_color=SLATE, font_size=13, title_size=14):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = bg
    box.line.color.rgb = border
    box.line.width = Pt(1.0)
    box.adjustments[0] = 0.04

    if accent is not None:
        stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left + 0.01), Inches(top + 0.14), Inches(0.065), Inches(height - 0.28))
        stripe.fill.solid()
        stripe.fill.fore_color.rgb = accent
        stripe.line.fill.background()

    pad_l = 0.22 if accent is not None else 0.18
    tb = slide.shapes.add_textbox(Inches(left + pad_l), Inches(top + 0.14), Inches(width - pad_l - 0.16), Inches(height - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.size = Pt(title_size)
    p0.font.bold = True
    p0.font.name = 'Segoe UI'
    p0.font.color.rgb = title_color
    p0.space_after = Pt(6)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"▪  {b}"
        p.font.size = Pt(font_size)
        p.font.name = 'Segoe UI'
        p.font.color.rgb = text_color
        p.space_after = Pt(5.5)


def add_math_card(slide, left, top, width, height, latex_lines,
                  header_text=None, fontsize=15.5,
                  bg_rgb=LIGHT_BG, bg_hex='#F8FAFC', border_rgb=BLUE, title_color=BLUE_DARK):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = bg_rgb
    box.line.color.rgb = border_rgb
    box.line.width = Pt(1.3)
    box.adjustments[0] = 0.04

    # Left accent bar
    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left + 0.01), Inches(top + 0.14), Inches(0.07), Inches(height - 0.28))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = border_rgb
    stripe.line.fill.background()

    img_top = top + 0.12
    img_h = height - 0.24
    if header_text:
        htb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.12), Inches(width - 0.36), Inches(0.32))
        hp = htb.text_frame.paragraphs[0]
        hp.text = header_text
        hp.font.size = Pt(12.5)
        hp.font.bold = True
        hp.font.name = 'Segoe UI'
        hp.font.color.rgb = title_color
        img_top = top + 0.44
        img_h = height - 0.56

    img_stream = render_latex_png(latex_lines, fontsize=fontsize, bg_color=bg_hex, width_in=max(4.5, width - 0.3))
    place_picture_fit(slide, img_stream, left + 0.18, img_top, width - 0.34, img_h)


def add_stat_pill(slide, left, top, width, height, big_val, label, bg, border, accent_color):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = bg
    box.line.color.rgb = border
    box.line.width = Pt(1.1)
    box.adjustments[0] = 0.08

    tb = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.10), Inches(width - 0.32), Inches(height - 0.18))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = big_val
    p0.font.size = Pt(20)
    p0.font.bold = True
    p0.font.name = 'Segoe UI'
    p0.font.color.rgb = accent_color
    p0.space_after = Pt(2)

    p1 = tf.add_paragraph()
    p1.text = label
    p1.font.size = Pt(10.8)
    p1.font.name = 'Segoe UI'
    p1.font.color.rgb = SLATE


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: HERO TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, NAVY)

    # Decorative Quadtree 4-quadrant geometric emblem (top-right)
    q_x, q_y, q_s = 10.25, 1.35, 1.05
    colors = [BLUE, RGBColor(0x60, 0xA5, 0xFA), EMERALD, NAVY_CARD]
    coords = [(q_x, q_y), (q_x + q_s + 0.1, q_y), (q_x, q_y + q_s + 0.1), (q_x + q_s + 0.1, q_y + q_s + 0.1)]
    for (cx, cy), col in zip(coords, colors):
        sq = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(cx), Inches(cy), Inches(q_s), Inches(q_s))
        sq.fill.solid()
        sq.fill.fore_color.rgb = col
        sq.line.color.rgb = RGBColor(0x47, 0x55, 0x69)
        sq.line.width = Pt(1.0)
        sq.adjustments[0] = 0.08
    # Subdivide bottom-right quadrant into 4 mini squares
    sub_x, sub_y, sub_s = q_x + q_s + 0.16, q_y + q_s + 0.16, 0.43
    sub_cols = [AMBER, BLUE_LIGHT, EMERALD_LIGHT, WHITE]
    for idx_s, (dx, dy) in enumerate([(0, 0), (0.49, 0), (0, 0.49), (0.49, 0.49)]):
        ms = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(sub_x + dx), Inches(sub_y + dy), Inches(sub_s), Inches(sub_s))
        ms.fill.solid()
        ms.fill.fore_color.rgb = sub_cols[idx_s]
        ms.line.fill.background()
        ms.adjustments[0] = 0.10

    accent = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(1.25), Inches(1.2), Inches(0.08))
    accent.fill.solid()
    accent.fill.fore_color.rgb = BLUE
    accent.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.75), Inches(1.52), Inches(9.2), Inches(4.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "DESIGN & ANALYSIS OF ALGORITHMS (DAA)  ·  COURSE PROJECT"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.name = 'Segoe UI'
    p.font.color.rgb = BLUE_LIGHT
    p.space_after = Pt(14)

    p2 = tf.add_paragraph()
    p2.text = "Adaptive Image Compression\nUsing Region Quadtrees"
    p2.font.size = Pt(42)
    p2.font.bold = True
    p2.font.name = 'Segoe UI'
    p2.font.color.rgb = WHITE
    p2.space_after = Pt(16)

    p3 = tf.add_paragraph()
    p3.text = "Interactive Web Application (QuadStudio), Divide-and-Conquer Design,\nand Formal Time Complexity Analysis via Iteration, Substitution & Recursion Tree"
    p3.font.size = Pt(16.5)
    p3.font.name = 'Segoe UI'
    p3.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    # Bottom pill strip
    pills = [
        ("Data Structure: Full 4-ary Quadtree", BLUE),
        ("Primary: T(n) = 4T(n/4) + cn ⇒ Θ(n log n)", EMERALD),
        ("SAT Bonus: T_opt(n) ⇒ Θ(n)", AMBER)
    ]
    px = 0.75
    for txt, bcol in pills:
        pw = 3.8
        pb = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(px), Inches(5.35), Inches(pw), Inches(0.50))
        pb.fill.solid()
        pb.fill.fore_color.rgb = NAVY_CARD
        pb.line.color.rgb = bcol
        pb.line.width = Pt(1.2)
        pb.adjustments[0] = 0.25
        ptb = pb.text_frame
        ptb.word_wrap = True
        pp = ptb.paragraphs[0]
        pp.alignment = PP_ALIGN.CENTER
        pp.text = txt
        pp.font.size = Pt(11.5)
        pp.font.bold = True
        pp.font.name = 'Segoe UI'
        pp.font.color.rgb = WHITE
        px += pw + 0.22

    mtb = s1.shapes.add_textbox(Inches(0.75), Inches(6.28), Inches(11.8), Inches(0.6))
    mp = mtb.text_frame.paragraphs[0]
    mp.text = "Presented By: [Student Name 1] · [Student Name 2]        |        Instructor: [Professor Name]        |        [University Name]"
    mp.font.size = Pt(12.5)
    mp.font.name = 'Segoe UI'
    mp.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

    set_notes(s1, """
    Good morning/afternoon everyone. Today we present our Design and Analysis of Algorithms project:
    Adaptive Image Compression using Region Quadtrees, powered by our custom web app QuadStudio.
    We will walk through the problem motivation, demonstrate the web application, explain the Quadtree
    data structure and Divide-and-Conquer algorithm, and formally prove its time complexity using all
    three classical recurrence techniques: Iteration, Substitution, and Recursion Tree.
    """)

    # =========================================================================
    # SLIDE 2: PRESENTATION OVERVIEW / ROADMAP
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Roadmap", "Presentation Overview", 2)

    pillars = [
        ("01", "Topic & App Intro", [
            "Why spatial coherence beats dense pixel grids",
            "Live walkthrough of QuadStudio features",
            "Real binary .qtree compression codec"
        ], BLUE_SOFT, BLUE, BLUE_DARK),
        ("02", "Quadtree & Algorithm", [
            "Full 4-ary tree memory & node identities",
            "Single-pass RGB RMSE homogeneity check",
            "Divide-and-Conquer recursive pseudocode"
        ], LIGHT_BG, SLATE, NAVY),
        ("03", "3-Method Analysis", [
            "Method 1: Iteration (Unrolling) Method",
            "Method 2: Substitution (O & Ω Induction)",
            "Method 3: Recursion Tree Summation"
        ], EMERALD_SOFT, EMERALD, EMERALD_DARK),
        ("04", "Space & Benchmarks", [
            "Worst-case vs. compressed space & stack",
            "2D Prefix-Sum SAT optimization to Θ(n)",
            "Empirical plots & live demo checklist"
        ], AMBER_SOFT, AMBER, AMBER_DARK)
    ]

    for idx, (num, title, bullets, bg, col, tcol) in enumerate(pillars):
        x = 0.65 + idx * 3.06
        add_card(s2, x, 1.50, 2.86, 3.65, f"{num}  ·  {title}", bullets,
                 bg=bg, border=col, accent=col, title_color=tcol, font_size=12.8)

    add_math_card(
        s2, 0.65, 5.42, 12.03, 1.38,
        [r"$\mathrm{Standard\ Worst\ Case:}\; T(n) = 4T(n/4) + cn \;\Longrightarrow\; \Theta(n \log n) \qquad | \qquad \mathrm{SAT\ Optimized:}\; T_{\mathrm{opt}}(n) = 4T_{\mathrm{opt}}(n/4) + c_1 \;\Longrightarrow\; \Theta(n)$"],
        header_text="Central Algorithmic Result",
        fontsize=14.5, bg_rgb=BLUE_SOFT, bg_hex='#EFF6FF', border_rgb=BLUE, title_color=BLUE_DARK
    )

    set_notes(s2, """
    Our talk is organized into four crisp sections: first, why quadtrees compress images effectively and
    how our web app QuadStudio works; second, the Region Quadtree data structure and recursive algorithm;
    third, complete mathematical time complexity proofs via Iteration, Substitution, and Recursion Tree;
    and fourth, space complexity, our Prefix-Sum optimization, and empirical benchmark verification.
    """)

    # =========================================================================
    # SLIDE 3: INTRODUCTION TO THE TOPIC
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "01 · Introduction to the Topic", "Why Use Region Quadtrees for Image Compression?", 3)

    add_card(s3, 0.65, 1.42, 5.15, 5.38, "Exploiting Spatial Coherence", [
        "Raw RGB Bitmaps Waste Space: A 512×512 image uses 3 × 262,144 = 768 KB identically whether it is a flat sky or intricate texture.",
        "Spatial Coherence: Neighboring pixels in smooth areas (sky, water, walls) share almost identical RGB colors.",
        "Adaptive Subdivision: A Region Quadtree recursively splits only high-variance squares into 4 quadrants (NW, NE, SW, SE).",
        "Homogeneous Pruning: Flat regions stop early as a single leaf storing just 3 mean RGB bytes.",
        "Outcome: Achieves 20× to 80× compression while preserving sharp edges and silhouettes."
    ], bg=LIGHT_BG, border=BORDER, accent=BLUE, title_color=BLUE_DARK, font_size=12.8)

    fig1 = os.path.join(FIG_DIR, 'fig1_quadtree_decomposition.png')
    if os.path.exists(fig1):
        place_picture_fit(s3, fig1, 6.02, 1.85, 6.66, 3.65, border_color=BORDER)

    cap = s3.shapes.add_textbox(Inches(6.02), Inches(5.68), Inches(6.66), Inches(0.95))
    cp = cap.text_frame.paragraphs[0]
    cp.text = "Visual Progression (512×512 Alpine Dusk): Increasing threshold τ collapses smooth sky and lake areas into large quadrants while concentrating fine recursive subdivisions around the sun and mountain ridges."
    cp.font.size = Pt(11)
    cp.font.italic = True
    cp.font.name = 'Segoe UI'
    cp.font.color.rgb = MUTED

    set_notes(s3, """
    Why use Quadtrees for image compression? A raw uncompressed 512x512 RGB image stores 3 bytes for
    every pixel — 768 KB total — even if half the image is a smooth dark sky. Quadtrees exploit spatial
    coherence by splitting an image into four quadrants ONLY where color variance exceeds a threshold tau.
    Look at the figure on the right: at tau = 18, smooth sky and water become large blocks while detailed
    edges around the sun and mountains stay sharp, shrinking 768 KB down to around 10 KB.
    """)

    # =========================================================================
    # SLIDE 4: APP INTRODUCTION (QUADSTUDIO)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "01 · Web Application Introduction", "QuadStudio — Interactive Quadtree Compression Studio", 4)

    fig0 = os.path.join(FIG_DIR, 'fig0_app_studio.png')
    if os.path.exists(fig0):
        place_picture_fit(s4, fig0, 0.65, 1.42, 7.65, 5.38, border_color=BORDER)

    add_card(s4, 8.52, 1.42, 4.16, 2.55, "Interactive Controls & Visuals", [
        "Upload PNG/JPG images or explore 4 built-in procedural scenes.",
        "Live Error Threshold (τ) and Max Depth sliders with real-time PSNR.",
        "Before/After split wipe, grid overlay, hover leaf HUD, and build animation."
    ], bg=BLUE_SOFT, border=BLUE, accent=BLUE, title_color=BLUE_DARK, font_size=12.2)

    add_card(s4, 8.52, 4.18, 4.16, 2.62, "Dual Algorithms & .qtree Codec", [
        "Toggle live between Standard Θ(n log n) and Prefix-Sum SAT Θ(n).",
        "Export real binary .qtree files (768 KB → 9.6 KB = 80.34× smaller).",
        "Drag-and-drop .qtree files back in to verify exact reconstruction."
    ], bg=EMERALD_SOFT, border=EMERALD, accent=EMERALD, title_color=EMERALD_DARK, font_size=12.2)

    set_notes(s4, """
    Here is our actual web application, QuadStudio, built in clean modular HTML5 Canvas and JavaScript.
    On the left panel users can choose presets or upload any image, switch between the Standard O(n log n)
    and Prefix-Sum O(n) algorithms, and tune threshold tau and max depth. The center viewport features an
    interactive before-and-after wipe slider, quadrant borders, hover metadata inspection, level-by-level
    animation, and real binary .qtree export and decoding.
    """)

    # =========================================================================
    # SLIDE 5: LIVE QUADTREE INSPECTOR & BENCHMARK LAB
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "01 · Built-In DAA Analysis Suite", "Live 4-ary Tree Inspector & Worst-Case Benchmark Lab", 5)

    fig_tree = os.path.join(FIG_DIR, 'fig0_app_tree.png')
    if os.path.exists(fig_tree):
        place_picture_fit(s5, fig_tree, 0.65, 1.42, 7.75, 5.38, border_color=BORDER)

    add_card(s5, 8.62, 1.42, 4.06, 5.38, "Bridging Code & Theory Live", [
        "4-Level Tree Visualization: Renders depths d = 0..3 using each node's actual mean RGB color, marking internal (blue) vs. leaf (emerald) nodes.",
        "Level-by-Level Cost Table: Compares observed active nodes and pixel scans at level i directly against theoretical worst-case 4^i and cn.",
        "Automated Complexity Benchmark Tab: Runs worst-case (τ = 0) trials across N = 16, 32, 64, 128, 256, 512 and graphs Standard vs. SAT growth live."
    ], bg=LIGHT_BG, border=BORDER, accent=BLUE, title_color=BLUE_DARK, font_size=12.5)

    set_notes(s5, """
    To connect implementation directly with DAA theory, QuadStudio includes two analytical tabs.
    Tab 2 renders the actual 4-ary tree structure down to depth 3 and prints a live level-by-level table
    comparing observed nodes and pixel operations against theoretical worst-case 4^i and cn. Tab 3 runs an
    automated worst-case benchmark from 16x16 up to 512x512 right in the browser.
    """)

    # =========================================================================
    # SLIDE 6: REGION QUADTREE DATA STRUCTURE
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "02 · Data Structure", "The Region Quadtree Data Structure", 6)

    add_card(s6, 0.65, 1.42, 5.55, 2.55, "QuadNode Structure (app/js/quadtree.js)", [
        "Spatial Bounds: origin (x, y), square side s, depth d ∈ [0, log₂ N].",
        "Color Summary: mean RGB (r, g, b) and block dispersion RMSE.",
        "Topology: isLeaf flag + children[4] = [NW, NE, SW, SE] (null if leaf)."
    ], bg=LIGHT_BG, border=BORDER, accent=BLUE, title_color=BLUE_DARK, font_size=12.4)

    add_math_card(
        s6, 0.65, 4.18, 5.55, 2.62,
        [
            r"$|E| = M - 1 = 4I \;\Rightarrow\; L = 3I + 1,\;\; M = \frac{4L - 1}{3}$",
            r"$h_{\max} = \log_4 n = \log_2 N \quad (n = N^2 = 4^k)$",
            r"$M_{\max}(n) = \sum_{i=0}^{\log_4 n} 4^i = \frac{4n - 1}{3} = \Theta(n)$"
        ],
        header_text="Exact Full 4-ary Tree Identities",
        fontsize=14.2, bg_rgb=EMERALD_SOFT, bg_hex='#ECFDF5', border_rgb=EMERALD, title_color=EMERALD_DARK
    )

    ds_img = render_quadtree_ds_diagram()
    place_picture_fit(s6, ds_img, 6.42, 1.42, 6.26, 5.38, border_color=BORDER)

    set_notes(s6, """
    Formally, a Region Quadtree over an N-by-N image with n = N^2 = 4^k pixels is a rooted, ordered full
    4-ary tree. Every node stores its bounding square, depth, mean RGB, RMSE error, and either zero
    children if it's a leaf or exactly four children (NW, NE, SW, SE) if internal. Counting edges gives
    M - 1 = 4I, proving L = 3I + 1 and M = (4L - 1)/3. In the worst case where every pixel is its own
    leaf, total height is log_4(n) and total nodes equal (4n - 1)/3 = Theta(n).
    """)

    # =========================================================================
    # SLIDE 7: ALGORITHM & PSEUDOCODE
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "02 · Algorithm Design", "Divide-and-Conquer Compression Algorithm & .qtree Codec", 7)

    # Dark crisp pseudocode card
    code_box = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(1.42), Inches(7.15), Inches(5.38))
    code_box.fill.solid()
    code_box.fill.fore_color.rgb = NAVY
    code_box.line.color.rgb = BLUE
    code_box.line.width = Pt(1.2)
    code_box.adjustments[0] = 0.03

    ctb = s7.shapes.add_textbox(Inches(0.85), Inches(1.56), Inches(6.80), Inches(5.12))
    ctf = ctb.text_frame
    ctf.word_wrap = True
    p_hdr = ctf.paragraphs[0]
    p_hdr.text = "Algorithm 1: BuildQuadtreeStandard(I, x, y, s, d, τ, D_max)"
    p_hdr.font.name = 'Segoe UI'
    p_hdr.font.size = Pt(11.5)
    p_hdr.font.bold = True
    p_hdr.font.color.rgb = BLUE_LIGHT
    p_hdr.space_after = Pt(8)

    code_lines = [
        "1.  m ← s × s                                 // block pixel count",
        "2.  scan [x..x+s, y..y+s] → sumC, sumC²       // Θ(s²) = Θ(m) work",
        "3.  compute mean (R̄, Ḡ, B̄) and RMSE from channel variances",
        "4.  v ← new QuadNode(x, y, s, d, R̄, Ḡ, B̄, RMSE)",
        "",
        "5.  if s == 1  or  d ≥ D_max  or  RMSE ≤ τ  then",
        "6.      v.isLeaf ← true;   return v           // Base case: Leaf",
        "",
        "7.  v.isLeaf ← false;   h ← s / 2             // Divide into 4",
        "8.  v.children[0] ← BuildQuadtree(I, x,     y,     h, d+1, τ, D_max)",
        "9.  v.children[1] ← BuildQuadtree(I, x + h, y,     h, d+1, τ, D_max)",
        "10. v.children[2] ← BuildQuadtree(I, x,     y + h, h, d+1, τ, D_max)",
        "11. v.children[3] ← BuildQuadtree(I, x + h, y + h, h, d+1, τ, D_max)",
        "12. return v"
    ]
    for ln in code_lines:
        lp = ctf.add_paragraph()
        lp.text = ln
        lp.font.name = 'Consolas'
        lp.font.size = Pt(11.0)
        lp.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0) if ln.strip() else WHITE
        lp.space_after = Pt(2.5)

    add_math_card(
        s7, 8.02, 1.42, 4.66, 2.75,
        [
            r"$\sigma_C^2 = \frac{1}{m}\sum_{p \in B} C(p)^2 - \bar{C}^2$",
            r"$\mathrm{RMSE}(B) = \sqrt{\frac{\sigma_R^2 + \sigma_G^2 + \sigma_B^2}{3}}$"
        ],
        header_text="Single-Pass Color Dispersion Metric",
        fontsize=14.5, bg_rgb=BLUE_SOFT, bg_hex='#EFF6FF', border_rgb=BLUE, title_color=BLUE_DARK
    )

    add_math_card(
        s7, 8.02, 4.38, 4.66, 2.42,
        [
            r"$\mathrm{Size}_{\mathrm{qtree}} = 14 + \lceil M / 8 \rceil + 3L\ \mathrm{bytes}$",
            r"$\mathrm{PSNR} = 10\log_{10}\!\left(\frac{255^2}{\mathrm{MSE}}\right)\ \mathrm{dB}$"
        ],
        header_text="Binary .qtree Serialization & Quality",
        fontsize=13.5, bg_rgb=EMERALD_SOFT, bg_hex='#ECFDF5', border_rgb=EMERALD, title_color=EMERALD_DARK
    )

    set_notes(s7, """
    Here is the core Divide-and-Conquer compression algorithm. Given a square block of side s covering
    m = s^2 pixels, we scan the block once to compute the RGB mean and Root Mean Squared Error using the
    single-pass variance identity. If the block is 1x1, hits max depth, or has RMSE <= tau, it stops as
    a leaf. Otherwise it divides into four equal quadrants of side s/2 (each covering m/4 pixels) and
    recurses. Serialization writes just 1 topology bit per node plus 3 RGB bytes per leaf.
    """)

    # =========================================================================
    # SLIDE 8: FORMULATING THE RECURRENCE RELATION
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "03 · Recurrence Setup", "Formulating the Recurrence Relations", 8)

    banner_tb = s8.shapes.add_textbox(Inches(0.65), Inches(1.36), Inches(12.03), Inches(0.42))
    bp = banner_tb.text_frame.paragraphs[0]
    bp.text = "Input Size Parameterization:  Let n = N² = 4ᵏ be the total pixel count of an N × N image (N = 2ᵏ), so log₄ n = k = log₂ N."
    bp.font.size = Pt(13)
    bp.font.bold = True
    bp.font.name = 'Segoe UI'
    bp.font.color.rgb = SLATE

    add_card(s8, 0.65, 1.92, 5.86, 2.38, "Primary: Standard Recursive Scan (Worst Case τ = 0)", [
        "Scanning all n pixels of the current block takes c·n operations (c > 0).",
        "Subdivides into 4 disjoint quadrants, each containing n/4 pixels.",
        "Base case (1×1 pixel, n = 1) takes constant time c₀ > 0.",
        "Best Case (uniform solid image): stops at root ⇒ T_best(n) = Θ(n)."
    ], bg=BLUE_SOFT, border=BLUE, accent=BLUE, title_color=BLUE_DARK, font_size=12.4)

    add_math_card(
        s8, 0.65, 4.50, 5.86, 2.28,
        [
            r"$T(n) = 4T\!\left(\frac{n}{4}\right) + cn \qquad (n > 1)$",
            r"$T(1) = c_0$"
        ],
        header_text="Standard Recurrence (a = 4, b = 4, f(n) = cn)",
        fontsize=16.5, bg_rgb=LIGHT_BG, bg_hex='#F8FAFC', border_rgb=BLUE, title_color=BLUE_DARK
    )

    add_card(s8, 6.82, 1.92, 5.86, 2.38, "Bonus Optimization: 2D Summed-Area Table (SAT)", [
        "Precompute 6 2D prefix-sum tables (R, G, B, R², G², B²) in one Θ(n) pass.",
        "Every quadrant's exact mean & variance is retrieved via 4 corners in O(1).",
        "Eliminates redundant pixel re-scanning across ancestor recursion levels.",
        "Total runtime = Θ(n) preprocessing + T_opt(n) tree recursion."
    ], bg=EMERALD_SOFT, border=EMERALD, accent=EMERALD, title_color=EMERALD_DARK, font_size=12.4)

    add_math_card(
        s8, 6.82, 4.50, 5.86, 2.28,
        [
            r"$T_{\mathrm{opt}}(n) = 4T_{\mathrm{opt}}\!\left(\frac{n}{4}\right) + c_1 \qquad (n > 1)$",
            r"$T_{\mathrm{opt}}(1) = c_0$"
        ],
        header_text="Optimized SAT Recurrence (a = 4, b = 4, f(n) = c₁)",
        fontsize=16.5, bg_rgb=LIGHT_BG, bg_hex='#F8FAFC', border_rgb=EMERALD, title_color=EMERALD_DARK
    )

    set_notes(s8, """
    Now we formalize the running time in terms of total pixels n = N^2 = 4^k. In the worst case (tau = 0),
    every block splits down to 1x1 pixels. For Standard mode, scanning n pixels takes c*n time and spawns
    four recursive calls of size n/4, giving T(n) = 4T(n/4) + cn. With our Summed-Area Table optimization,
    a one-time Theta(n) preprocessing pass lets each node compute its exact variance in O(1) time, giving
    T_opt(n) = 4T_opt(n/4) + c_1. Let's now solve T(n) using all three DAA techniques.
    """)

    # =========================================================================
    # SLIDE 9: TIME COMPLEXITY — METHOD 1: ITERATION METHOD
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "03 · Time Complexity — Technique 1 of 3", "Iteration (Unrolling / Expansion) Method", 9)

    add_math_card(
        s9, 0.65, 1.42, 7.55, 5.38,
        [
            r"$T(n) = 4T\!\left(\frac{n}{4}\right) + cn$",
            r"$= 4\!\left[4T\!\left(\frac{n}{4^2}\right) + c\frac{n}{4}\right] + cn \;=\; 4^2 T\!\left(\frac{n}{4^2}\right) + 2cn$",
            r"$= 4^2\!\left[4T\!\left(\frac{n}{4^3}\right) + c\frac{n}{4^2}\right] + 2cn \;=\; 4^3 T\!\left(\frac{n}{4^3}\right) + 3cn$",
            r"$\mathrm{After}\; i\; \mathrm{expansions:}\quad T(n) = 4^i T\!\left(\frac{n}{4^i}\right) + i \cdot cn$",
            r"$\mathrm{Stopping\ condition:}\quad \frac{n}{4^i} = 1 \;\Leftrightarrow\; 4^i = n \;\Leftrightarrow\; i = \log_4 n$",
            r"$T(n) = 4^{\log_4 n} T(1) + (\log_4 n)\cdot cn = c_0 n + c\,n\log_4 n = \Theta(n \log n)$"
        ],
        header_text="Step-by-Step Unrolling of T(n) = 4T(n/4) + cn",
        fontsize=14.2, bg_rgb=LIGHT_BG, bg_hex='#F8FAFC', border_rgb=BLUE, title_color=BLUE_DARK
    )

    add_card(s9, 8.42, 1.42, 4.26, 2.45, "Key Insight", [
        "Each expansion multiplies the branching factor by 4 while dividing subproblem scan cost by 4.",
        "4^j · c(n / 4^j) = cn, so every single level adds an exact +cn term.",
        "Base-4 log differs from base-2 log only by a constant factor (log₄ n = ½ log₂ n)."
    ], bg=BLUE_SOFT, border=BLUE, accent=BLUE, title_color=BLUE_DARK, font_size=12.0)

    add_math_card(
        s9, 8.42, 4.08, 4.26, 2.72,
        [
            r"$T_{\mathrm{opt}}(n) = 4^i T_{\mathrm{opt}}\!\left(\frac{n}{4^i}\right) + c_1 \sum_{j=0}^{i-1} 4^j$",
            r"$\mathrm{At}\; i = \log_4 n:$",
            r"$T_{\mathrm{opt}}(n) = c_0 n + c_1\frac{n - 1}{3} = \Theta(n)$"
        ],
        header_text="SAT Variant via Geometric Series",
        fontsize=13.5, bg_rgb=EMERALD_SOFT, bg_hex='#ECFDF5', border_rgb=EMERALD, title_color=EMERALD_DARK
    )

    set_notes(s9, """
    Method 1 is the Iteration or Unrolling Method. Starting from T(n) = 4T(n/4) + cn, we substitute the
    recurrence into itself repeatedly. After one expansion we get 4^2 T(n/4^2) + 2cn; after two we get
    4^3 T(n/4^3) + 3cn; and in general after i steps, 4^i T(n/4^i) + i*cn. Setting the argument n/4^i = 1
    gives i = log_4(n). Substituting back gives c_0*n + c*n*log_4(n), which is strictly Theta(n log n).
    For the SAT variant on the right, the constant per-node cost forms a geometric series summing to Theta(n).
    """)

    # =========================================================================
    # SLIDE 10: TIME COMPLEXITY — METHOD 2: SUBSTITUTION (UPPER BOUND O)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "03 · Time Complexity — Technique 2 of 3 (Part A)", "Substitution Method — Upper Bound O(n log n)", 10)

    add_card(s10, 0.65, 1.42, 5.25, 2.65, "1. Inductive Claim & Base Case Shift", [
        "Claim: There exist constants d > 0 and n₀ = 4 such that T(n) ≤ d · n log₄ n for all powers of 4 with n ≥ 4.",
        "Why n₀ = 4? At n = 1, d · 1 · log₄(1) = 0 < c₀, so standard CLRS induction shifts the base case to n = 4.",
        "Check n = 4: T(4) = 4T(1) + 4c = 4(c₀ + c) ≤ 4d log₄(4) = 4d  ⇔  d ≥ c₀ + c."
    ], bg=AMBER_SOFT, border=AMBER, accent=AMBER, title_color=AMBER_DARK, font_size=12.2)

    add_card(s10, 0.65, 4.28, 5.25, 2.52, "2. Strong Inductive Hypothesis", [
        "Assume that for smaller power-of-4 subproblems m = n/4 ≥ 4, the bound already holds:",
        "    T(n/4) ≤ d · (n/4) · log₄(n/4).",
        "Now substitute directly into T(n) = 4T(n/4) + cn and verify the exact same form holds for n."
    ], bg=LIGHT_BG, border=BORDER, accent=SLATE, title_color=NAVY, font_size=12.4)

    add_math_card(
        s10, 6.12, 1.42, 6.56, 5.38,
        [
            r"$T(n) = 4T\!\left(\frac{n}{4}\right) + cn$",
            r"$\leq\; 4\!\left[d\left(\frac{n}{4}\right)\log_4\!\left(\frac{n}{4}\right)\right] + cn$",
            r"$=\; d\,n\,(\log_4 n - \log_4 4) + cn$",
            r"$=\; d\,n\log_4 n - d\,n + cn$",
            r"$=\; d\,n\log_4 n - (d - c)n \;\leq\; d\,n\log_4 n \quad (\mathrm{for}\; d \geq c)$",
            r"$\mathrm{Choose}\; d = c_0 + c \;\Longrightarrow\; \mathbf{T(n) = O(n \log n)}$"
        ],
        header_text="3. Inductive Step Proof",
        fontsize=14.2, bg_rgb=BLUE_SOFT, bg_hex='#EFF6FF', border_rgb=BLUE, title_color=BLUE_DARK
    )

    set_notes(s10, """
    Method 2 is the Substitution Method — proving our complexity guess rigorously by mathematical induction.
    First, for the Upper Bound O(n log n), we claim T(n) <= d*n*log_4(n) for n >= 4. We shift the base case
    to n = 4 because log_4(1) is zero. At n = 4, T(4) = 4(c_0 + c) <= 4d requires d >= c_0 + c. In the
    inductive step, substituting T(n/4) yields d*n*(log_4 n - 1) + cn = d*n*log_4 n - (d - c)n, which is
    <= d*n*log_4 n whenever d >= c. Picking d = c_0 + c satisfies both conditions, proving O(n log n).
    """)

    # =========================================================================
    # SLIDE 11: TIME COMPLEXITY — METHOD 2: SUBSTITUTION (LOWER BOUND & SAT)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "03 · Time Complexity — Technique 2 of 3 (Part B)", "Substitution Method — Lower Bound Ω(n log n) & SAT Proof", 11)

    add_math_card(
        s11, 0.65, 1.42, 5.90, 5.38,
        [
            r"$\mathrm{Claim:}\; T(n) \geq d'\,n\log_4 n \quad (n \geq 4)$",
            r"$\mathrm{Base\ }(n=4):\; 4(c_0 + c) \geq 4d' \;\Leftrightarrow\; d' \leq c_0 + c$",
            r"$T(n) \geq 4\!\left[d'\frac{n}{4}\log_4\!\left(\frac{n}{4}\right)\right] + cn$",
            r"$=\; d'\,n\log_4 n + (c - d')n \;\geq\; d'\,n\log_4 n$",
            r"$\mathrm{Choose}\; d' = c > 0 \;\Rightarrow\; T(n) = \Omega(n \log n)$",
            r"$\mathrm{Combine\ } O \mathrm{\ \&\ } \Omega \;\Longrightarrow\; \mathbf{T(n) = \Theta(n \log n)}$"
        ],
        header_text="Lower Bound Ω(n log n) → Tight Θ(n log n)",
        fontsize=13.8, bg_rgb=BLUE_SOFT, bg_hex='#EFF6FF', border_rgb=BLUE, title_color=BLUE_DARK
    )

    add_math_card(
        s11, 6.78, 1.42, 5.90, 5.38,
        [
            r"$\mathrm{SAT:}\; T_{\mathrm{opt}}(n) = 4T_{\mathrm{opt}}(n/4) + c_1$",
            r"$\mathrm{Naive\ guess}\; dn \;\mathrm{fails:}\; 4(dn/4)+c_1 = dn + c_1 > dn$",
            r"$\mathrm{CLRS\ Fix:}\; \mathrm{Subtract\ lower\text{-}order\ } b > 0:\; T_{\mathrm{opt}}(n) \leq dn - b$",
            r"$T_{\mathrm{opt}}(n) \leq 4\!\left(d\frac{n}{4} - b\right) + c_1 = dn - 4b + c_1$",
            r"$=\; (dn - b) - (3b - c_1) \;\leq\; dn - b \quad (b \geq c_1/3)$",
            r"$\mathrm{With\ } d \geq c_0 + b \;\Longrightarrow\; \mathbf{T_{\mathrm{opt}}(n) = \Theta(n)}$"
        ],
        header_text="SAT Bonus: Subtracting a Lower-Order Term",
        fontsize=13.4, bg_rgb=EMERALD_SOFT, bg_hex='#ECFDF5', border_rgb=EMERALD, title_color=EMERALD_DARK
    )

    set_notes(s11, """
    To prove a tight Theta(n log n) bound, we also prove the lower bound Omega(n log n) on the left:
    assuming T(n/4) >= d'*(n/4)*log_4(n/4) gives d'*n*log_4 n + (c - d')n >= d'*n*log_4 n whenever
    0 < d' <= c. Picking d' = c satisfies both the base case and inductive step, establishing Theta(n log n).
    On the right is a classic CLRS Substitution insight for our SAT variant: guessing dn fails because of the
    leftover +c_1, so we strengthen the hypothesis to dn - b, which succeeds cleanly for b >= c_1/3.
    """)

    # =========================================================================
    # SLIDE 12: TIME COMPLEXITY — METHOD 3: RECURSION TREE
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "03 · Time Complexity — Technique 3 of 3", "Recursion Tree Method", 12)

    fig2 = os.path.join(FIG_DIR, 'fig2_recursion_tree.png')
    if os.path.exists(fig2):
        place_picture_fit(s12, fig2, 0.65, 1.32, 12.03, 4.30, border_color=BORDER)

    # Compact 2-row summary table below the tree
    tbl_s = s12.shapes.add_table(3, 5, Inches(0.65), Inches(5.74), Inches(12.03), Inches(1.18))
    tbl = tbl_s.table
    col_ws = [2.4, 2.0, 2.2, 2.3, 3.13]
    for i, w in enumerate(col_ws):
        tbl.columns[i].width = Inches(w)

    headers = ["Tree Level (i)", "Active Nodes", "Subproblem Size", "Work per Node", "Total Level Cost"]
    rows_d = [
        ["Internal: i = 0 .. log₄ n − 1", "4ⁱ", "n / 4ⁱ", "c · (n / 4ⁱ)", "4ⁱ · c(n / 4ⁱ) = cn   (balanced!)"],
        ["Leaves: h = log₄ n", "4^(log₄ n) = n", "1 pixel", "T(1) = c₀", "n · c₀ = c₀ n   ⇒   Total: Θ(n log n)"]
    ]
    for ci, h in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = BLUE_SOFT
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.name = 'Segoe UI'
        p.font.color.rgb = BLUE_DARK

    for ri, rdata in enumerate(rows_d, start=1):
        for ci, val in enumerate(rdata):
            cell = tbl.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if ri == 1 else EMERALD_SOFT
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(10.8)
            p.font.bold = (ci == 4)
            p.font.name = 'Segoe UI'
            p.font.color.rgb = EMERALD_DARK if (ri == 2 and ci == 4) else SLATE

    set_notes(s12, """
    Method 3 is the Recursion Tree Method, which makes the cost visually unmistakable. At Level 0 we have
    1 root costing cn. At Level 1 we have 4 nodes each costing c(n/4), summing to cn. At every internal
    level i, 4^i nodes each do c(n/4^i) work, so EVERY level costs exactly cn. Since the problem size hits
    1 at height h = log_4(n), we have log_4(n) internal levels costing cn each, plus n leaves costing c_0
    each — summing to cn*log_4(n) + c_0*n = Theta(n log n).
    """)

    # =========================================================================
    # SLIDE 13: SPACE COMPLEXITY & TIME-SPACE TRADE-OFF
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    add_header(s13, "04 · Space Complexity & Trade-Offs", "Space Complexity & SAT Time–Space Trade-Off", 13)

    add_card(s13, 0.65, 1.42, 3.85, 2.48, "Quadtree Storage", [
        "Total nodes M = (4L − 1)/3.",
        "Worst case (τ = 0): Θ(n) nodes.",
        "Adaptive (τ > 0): Θ(L) where L ≪ n (e.g., 3,088 vs. 262,144 px)."
    ], bg=BLUE_SOFT, border=BLUE, accent=BLUE, title_color=BLUE_DARK, font_size=12.4)

    add_card(s13, 4.74, 1.42, 3.85, 2.48, "DFS Recursion Call Stack", [
        "Depth-first traversal keeps at most 1 frame active per level.",
        "S_stack(n) = log₄ n + 1 = O(log n).",
        "Even at 512×512, stack depth is only 10 frames!"
    ], bg=LIGHT_BG, border=BORDER, accent=SLATE, title_color=NAVY, font_size=12.4)

    add_card(s13, 8.83, 1.42, 3.85, 2.48, "SAT Auxiliary Memory", [
        "6 integral tables: 3×Uint32 + 3×Float64 ≈ 36 bytes/pixel.",
        "Transient Θ(n) extra memory (~9.4 MB at 512×512).",
        "Trades linear memory for O(1) variance queries."
    ], bg=EMERALD_SOFT, border=EMERALD, accent=EMERALD, title_color=EMERALD_DARK, font_size=12.4)

    # Full summary table
    t13 = s13.shapes.add_table(5, 5, Inches(0.65), Inches(4.18), Inches(12.03), Inches(2.58)).table
    t13_ws = [3.1, 1.9, 1.7, 3.43, 1.9]
    for i, w in enumerate(t13_ws):
        t13.columns[i].width = Inches(w)

    h13 = ["Algorithm / Operation", "Worst-Case Time", "Best-Case Time", "Total Space", "Call Stack"]
    d13 = [
        ["Standard Recursive Build", "Θ(n log n)", "Θ(n)", "Θ(n) worst  /  Θ(L) compressed", "O(log n)"],
        ["Prefix-Sum (SAT) Build", "Θ(n)", "Θ(n)", "Θ(n) SAT + Θ(L) tree", "O(log n)"],
        ["Decompression / Render", "Θ(n)", "Θ(n)", "Θ(n) RGBA output buffer", "O(log n)"],
        ["Hover Point Query (findLeaf)", "O(log n)", "O(1)", "O(1) iterative traversal", "O(1)"]
    ]
    for ci, h in enumerate(h13):
        c = t13.cell(0, ci)
        c.fill.solid()
        c.fill.fore_color.rgb = NAVY
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = c.text_frame.paragraphs[0]
        p.text = h
        p.font.size = Pt(11.5)
        p.font.bold = True
        p.font.name = 'Segoe UI'
        p.font.color.rgb = WHITE

    for ri, row in enumerate(d13, start=1):
        for ci, val in enumerate(row):
            c = t13.cell(ri, ci)
            c.fill.solid()
            c.fill.fore_color.rgb = WHITE if ri % 2 == 1 else LIGHT_BG
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = c.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(11.5)
            p.font.bold = (ci == 0)
            p.font.name = 'Segoe UI'
            p.font.color.rgb = BLUE_DARK if (ri == 1 and ci == 1) else EMERALD_DARK if (ri == 2 and ci == 1) else SLATE

    set_notes(s13, """
    Turning to Space Complexity: the Quadtree itself occupies Theta(n) space in the worst case and only
    Theta(L) space in practice when compressed. Because construction uses depth-first recursion, the call
    stack only holds log_4(n) + 1 = O(log n) frames — just 10 frames for a 512x512 image. The SAT
    optimization illustrates a classic DAA time-space trade-off: spending ~36n bytes on prefix-sum arrays
    cuts worst-case time from Theta(n log n) down to Theta(n).
    """)

    # =========================================================================
    # SLIDE 14: EXPERIMENTAL RESULTS & BENCHMARKS
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    add_header(s14, "04 · Empirical Verification", "Benchmark Results: Mathematical Theory Meets Measurement", 14)

    fig3 = os.path.join(FIG_DIR, 'fig3_complexity_comparison.png')
    if os.path.exists(fig3):
        place_picture_fit(s14, fig3, 0.65, 1.36, 12.03, 4.02, border_color=BORDER)

    add_stat_pill(s14, 0.65, 5.56, 3.85, 1.25, "349,525 Exact Nodes",
                  "Matches theoretical (4n − 1)/3 at 512×512 with zero drift.", BLUE_SOFT, BLUE, BLUE_DARK)
    add_stat_pill(s14, 4.74, 5.56, 3.85, 1.25, "4.29× Fewer Ops (SAT)",
                  "611.7k SAT ops vs. 2.62M Standard ops; T(n)/n stays flat at 2.33.", EMERALD_SOFT, EMERALD, EMERALD_DARK)
    add_stat_pill(s14, 8.83, 5.56, 3.85, 1.25, "80.34× Compression",
                  "Alpine Dusk (τ=18): 768 KB raw → 9.6 KB .qtree at 26.5 dB PSNR.", AMBER_SOFT, AMBER, AMBER_DARK)

    set_notes(s14, """
    Our empirical benchmarks inside QuadStudio confirm every analytical formula down to the exact integer.
    On the left, Standard operations grow as n*(log_4 n + 1) reaching 2.62 million at 512x512, whereas SAT
    grows linearly as (7n - 1)/3 — 4.29 times fewer operations. Even more clearly on the right, dividing by
    n gives a rising straight line (5, 6, 7, 8, 9, 10) for Theta(n log n) versus a completely flat horizontal
    line at 2.33 for Theta(n). Note that in JavaScript, constant-factor allocation of 350k objects and 6
    typed arrays can dominate wall time at moderate N — a great real-world reminder of constant factors!
    """)

    # =========================================================================
    # SLIDE 15: LIVE DEMO CHECKLIST & CONCLUSION
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    set_slide_bg(s15, NAVY)
    add_header(s15, "04 · Live Demonstration & Conclusion", "Key Takeaways & Live App Demo Script", 15, dark=True)

    add_card(s15, 0.65, 1.50, 5.82, 4.00, "Key Project Conclusions", [
        "Adaptive Data Structure: Region Quadtrees shrink smooth areas drastically while preserving sharp image boundaries.",
        "Triple-Verified Complexity: Iteration, Substitution (O & Ω), and Recursion Tree all independently prove Θ(n log n) worst-case time.",
        "Algorithmic Optimization: 2D Summed-Area Tables tighten worst-case complexity to Θ(n) at a linear memory trade-off.",
        "End-to-End Verification: QuadStudio validates every formula live with exact node/op counters and binary .qtree round-trips."
    ], bg=NAVY_CARD, border=BLUE, accent=BLUE, title_color=BLUE_LIGHT, text_color=RGBColor(0xE2, 0xE8, 0xF0), font_size=12.8)

    add_card(s15, 6.86, 1.50, 5.82, 4.00, "Live Demo Walkthrough (QuadStudio)", [
        "Step 1 — Drag the split wipe & sweep Threshold τ (0 → 40) to observe adaptive subdivision and live PSNR / ratio changes.",
        "Step 2 — Click 'Animate Level-by-Level Build' to watch recursive splitting from depth 0 down to depth 9.",
        "Step 3 — Export a compact .qtree binary file and drop it back onto the canvas to prove lossless tree decoding.",
        "Step 4 — Open 'Complexity Benchmark' and click 'Run Worst-Case Benchmark' live across N = 16 .. 512."
    ], bg=NAVY_CARD, border=EMERALD, accent=EMERALD, title_color=EMERALD_LIGHT, text_color=RGBColor(0xE2, 0xE8, 0xF0), font_size=12.8)

    end_box = s15.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(5.78), Inches(12.03), Inches(0.95))
    end_box.fill.solid()
    end_box.fill.fore_color.rgb = BLUE
    end_box.line.fill.background()
    end_box.adjustments[0] = 0.14
    etf = end_box.text_frame
    etf.vertical_anchor = MSO_ANCHOR.MIDDLE
    ep = etf.paragraphs[0]
    ep.alignment = PP_ALIGN.CENTER
    ep.text = "Thank You!   —   Questions & Live QuadStudio Demonstration"
    ep.font.size = Pt(22)
    ep.font.bold = True
    ep.font.name = 'Segoe UI'
    ep.font.color.rgb = WHITE

    set_notes(s15, """
    To wrap up: Region Quadtrees offer an intuitive, visually compelling demonstration of Divide-and-Conquer
    algorithm design. We verified the worst-case Theta(n log n) complexity via Iteration, Substitution, and
    Recursion Tree, showed how Summed-Area Tables tighten it to Theta(n), and verified every number live in
    QuadStudio. We'd now love to switch to the browser for a quick 2-minute live demo and take your questions!
    """)

    prs.save(OUT_PPTX)
    print(f"Presentation successfully created: {OUT_PPTX}")


if __name__ == '__main__':
    build_deck()
