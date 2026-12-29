# -*- coding: utf-8 -*-
"""生成毕业设计开题报告 PPT。

运行： <bundled python> thesis-proposal/build_ppt.py
"""

from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

# --------------------------------------------------------------------------- #
# 基础设置
# --------------------------------------------------------------------------- #
OUT_DIR = Path(__file__).resolve().parent
OUT_FILE = OUT_DIR / "开题报告-STAR规则引擎与LLM要素提取.pptx"

FONT_LATIN = "Arial"
FONT_EA = "微软雅黑"
FONT_MONO = "Consolas"
FONT_SERIF = "Times New Roman"

NAVY = RGBColor.from_string("102A43")
NAVY_DEEP = RGBColor.from_string("0B1F33")
BLUE = RGBColor.from_string("2F6FEB")
BLUE_DARK = RGBColor.from_string("1F4E9F")
BLUE_LIGHT = RGBColor.from_string("E8F0FE")
TEAL = RGBColor.from_string("0E9F8A")
TEAL_DARK = RGBColor.from_string("0A7666")
TEAL_LIGHT = RGBColor.from_string("E3F5F1")
AMBER = RGBColor.from_string("D9922E")
AMBER_LIGHT = RGBColor.from_string("FCF3E3")
GRAY = RGBColor.from_string("51627A")
GRAY_LIGHT = RGBColor.from_string("8494A8")
LINE = RGBColor.from_string("DCE5F0")
BG_LIGHT = RGBColor.from_string("F4F7FB")
WHITE = RGBColor.from_string("FFFFFF")
BAR_GRAY = RGBColor.from_string("AFC2D8")

TOTAL_SLIDES = 18
W = 13.333
H = 7.5
MARGIN = 0.75
CONTENT_W = W - 2 * MARGIN

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


# --------------------------------------------------------------------------- #
# 文本与形状工具
# --------------------------------------------------------------------------- #
def R(text, size=11, color=GRAY, bold=False, latin=FONT_LATIN, ea=FONT_EA, italic=False, baseline=None):
    return {
        "text": text,
        "size": size,
        "color": color,
        "bold": bold,
        "latin": latin,
        "ea": ea,
        "italic": italic,
        "baseline": baseline,
    }


def P(
    text=None,
    *,
    runs=None,
    size=11,
    color=GRAY,
    bold=False,
    align=PP_ALIGN.LEFT,
    space_after=0,
    space_before=0,
    line_spacing=1.18,
    bullet=False,
    latin=FONT_LATIN,
    ea=FONT_EA,
    italic=False,
):
    if runs is None:
        runs = [R(text or "", size=size, color=color, bold=bold, latin=latin, ea=ea, italic=italic)]
    return {
        "runs": runs,
        "align": align,
        "space_after": space_after,
        "space_before": space_before,
        "line_spacing": line_spacing,
        "bullet": bullet,
    }


def _set_font(run, spec):
    run.font.size = Pt(spec["size"])
    run.font.bold = spec["bold"]
    run.font.italic = spec["italic"]
    run.font.color.rgb = spec["color"]
    run.font.name = spec["latin"]
    r_pr = run._r.get_or_add_rPr()
    if spec.get("baseline") is not None:
        r_pr.set("baseline", str(spec["baseline"]))
    ea_el = r_pr.find(qn("a:ea"))
    if ea_el is None:
        ea_el = etree.Element(qn("a:ea"))
        latin_el = r_pr.find(qn("a:latin"))
        if latin_el is not None:
            latin_el.addnext(ea_el)
        else:
            r_pr.append(ea_el)
    ea_el.set("typeface", spec["ea"])


def _set_bullet(paragraph, indent=0.22):
    p_pr = paragraph._p.get_or_add_pPr()
    p_pr.set("marL", str(int(Inches(indent))))
    p_pr.set("indent", str(-int(Inches(indent))))
    bu_font = etree.SubElement(p_pr, qn("a:buFont"))
    bu_font.set("typeface", "Arial")
    bu_char = etree.SubElement(p_pr, qn("a:buChar"))
    bu_char.set("char", "•")


def fill_tf(tf, paras, anchor=MSO_ANCHOR.TOP, margins=(0, 0, 0, 0)):
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(margins[0])
    tf.margin_top = Inches(margins[1])
    tf.margin_right = Inches(margins[2])
    tf.margin_bottom = Inches(margins[3])
    first = True
    for para in paras:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = para["align"]
        if para["space_before"]:
            p.space_before = Pt(para["space_before"])
        if para["space_after"]:
            p.space_after = Pt(para["space_after"])
        p.line_spacing = para["line_spacing"]
        for spec in para["runs"]:
            run = p.add_run()
            run.text = spec["text"]
            _set_font(run, spec)
        if para["bullet"]:
            _set_bullet(p)


def textbox(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, margins=(0, 0, 0, 0)):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    fill_tf(tb.text_frame, paras, anchor, margins)
    return tb


def box(slide, x, y, w, h, fill, line=None, radius=0.06, kind=MSO_SHAPE.ROUNDED_RECTANGLE, line_w=0.75):
    sp = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.shadow.inherit = False
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(line_w)
    if kind == MSO_SHAPE.ROUNDED_RECTANGLE and radius is not None:
        sp.adjustments[0] = radius
    style = sp._element.find(qn("p:style"))
    if style is not None:
        sp._element.remove(style)
    return sp


def box_text(sp, paras, anchor=MSO_ANCHOR.MIDDLE, margins=(0.08, 0.04, 0.08, 0.04)):
    fill_tf(sp.text_frame, paras, anchor, margins)


def card(slide, x, y, w, h, fill=BG_LIGHT, line=None, radius=0.07):
    return box(slide, x, y, w, h, fill, line=line, radius=radius)


def card_title(slide, x, y, text, accent=BLUE, size=14, color=NAVY, width=4.2):
    box(slide, x, y + 0.08, 0.065, 0.30, accent, kind=MSO_SHAPE.RECTANGLE)
    textbox(slide, x + 0.17, y - 0.01, width, 0.42, [P(text, size=size, color=color, bold=True, line_spacing=1.0)])


def hline(slide, x, y, w, color=LINE, thick=0.012):
    box(slide, x, y, w, thick, color, kind=MSO_SHAPE.RECTANGLE)


def chip(slide, x, y, w, h, text, fill=BLUE_LIGHT, color=BLUE, size=10, bold=True):
    sp = box(slide, x, y, w, h, fill, radius=0.4)
    box_text(
        sp,
        [P(text, size=size, color=color, bold=bold, align=PP_ALIGN.CENTER)],
        margins=(0.03, 0.01, 0.03, 0.01),
    )
    return sp


def arrow_right(slide, x, y, w=0.24, h=0.26, color=BAR_GRAY):
    box(slide, x, y, w, h, color, kind=MSO_SHAPE.RIGHT_ARROW, radius=None)


def arrow_down(slide, x, y, w=0.30, h=0.20, color=BAR_GRAY):
    box(slide, x, y, w, h, color, kind=MSO_SHAPE.DOWN_ARROW, radius=None)


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def content_slide(section, title, lead, page, notes=None):
    slide = prs.slides.add_slide(BLANK)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    # 顶部栏
    box(slide, MARGIN, 0.43, 0.09, 0.09, BLUE, kind=MSO_SHAPE.RECTANGLE)
    textbox(slide, MARGIN + 0.18, 0.32, 8.8, 0.28, [P(section, size=10.5, color=BLUE, bold=True, line_spacing=1.0)])
    textbox(
        slide,
        W - MARGIN - 1.6,
        0.33,
        1.6,
        0.24,
        [P(f"{page:02d} / {TOTAL_SLIDES}", size=9, color=GRAY_LIGHT, align=PP_ALIGN.RIGHT, line_spacing=1.0)],
    )
    textbox(slide, MARGIN, 0.60, CONTENT_W, 0.52, [P(title, size=25, color=NAVY, bold=True, line_spacing=1.0)])
    if lead:
        textbox(slide, MARGIN, 1.12, CONTENT_W, 0.36, [P(lead, size=12, color=GRAY, line_spacing=1.15)])
    hline(slide, MARGIN, 1.56, CONTENT_W)
    # 页脚
    hline(slide, MARGIN, 7.06, CONTENT_W)
    textbox(
        slide,
        MARGIN,
        7.12,
        9.5,
        0.2,
        [P("基于 STAR 规则引擎与 LLM 要素提取的模拟面试评测系统设计与实现", size=8, color=GRAY_LIGHT, line_spacing=1.0)],
    )
    if notes:
        add_notes(slide, notes)
    return slide


# --------------------------------------------------------------------------- #
# 01 封面
# --------------------------------------------------------------------------- #
def slide_cover():
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = NAVY_DEEP

    textbox(
        s,
        0.9,
        0.60,
        8.5,
        0.3,
        [P("XX大学 · 本科毕业设计（论文）开题报告", size=10.5, color=RGBColor.from_string("7FA8C9"), bold=True, line_spacing=1.0)],
    )
    box(s, 0.9, 1.42, 0.62, 0.045, RGBColor.from_string("58C7B6"), kind=MSO_SHAPE.RECTANGLE)

    textbox(
        s,
        0.9,
        1.62,
        8.0,
        1.95,
        [
            P("基于 STAR 规则引擎与 LLM 要素提取的", size=23, color=RGBColor.from_string("D6E4F2"), bold=True, line_spacing=1.12, space_after=6),
            P("模拟面试评测系统设计与实现", size=32, color=WHITE, bold=True, line_spacing=1.1),
        ],
    )
    textbox(
        s,
        0.9,
        3.66,
        7.6,
        0.35,
        [P("研究方案与实施计划", size=13, color=RGBColor.from_string("9FBAD4"), line_spacing=1.0)],
    )
    hline(s, 0.9, 4.24, 7.0, color=RGBColor.from_string("294967"))
    textbox(
        s,
        0.9,
        4.45,
        8.0,
        1.1,
        [
            P(
                runs=[
                    R("答辩人：", size=12, color=RGBColor.from_string("C5D6E8")),
                    R("XXX", size=12, color=WHITE, bold=True),
                    R("　　学号：", size=12, color=RGBColor.from_string("C5D6E8")),
                    R("XXXXXXXX", size=12, color=WHITE, bold=True),
                    R("　　专业：", size=12, color=RGBColor.from_string("C5D6E8")),
                    R("XXX", size=12, color=WHITE, bold=True),
                ],
                line_spacing=1.5,
                space_after=6,
            ),
            P(
                runs=[
                    R("指导教师：", size=12, color=RGBColor.from_string("C5D6E8")),
                    R("XXX", size=12, color=WHITE, bold=True),
                    R("　　2026 年 12 月", size=12, color=RGBColor.from_string("C5D6E8")),
                ],
                line_spacing=1.5,
            ),
        ],
    )
    textbox(
        s,
        0.9,
        6.70,
        7.0,
        0.25,
        [P("STAR  ·  Situation / Task / Action / Result", size=8.5, color=RGBColor.from_string("5E7E9C"), line_spacing=1.0)],
    )

    # 右侧 STAR 四宫格
    tiles = [
        ("S", "SITUATION", "情境", RGBColor.from_string("6FD3C4")),
        ("T", "TASK", "任务", RGBColor.from_string("7FB3FF")),
        ("A", "ACTION", "行动", RGBColor.from_string("FFC857")),
        ("R", "RESULT", "结果", RGBColor.from_string("C4B5FD")),
    ]
    tile_w, tile_h, gap = 1.65, 1.55, 0.16
    base_x, base_y = 8.97, 1.95
    for i, (letter, en, cn, accent) in enumerate(tiles):
        tx = base_x + (i % 2) * (tile_w + gap)
        ty = base_y + (i // 2) * (tile_h + gap)
        box(s, tx, ty, tile_w, tile_h, RGBColor.from_string("143550"), line=RGBColor.from_string("2B4F70"), radius=0.08)
        textbox(
            s,
            tx,
            ty + 0.13,
            tile_w,
            0.62,
            [P(letter, size=34, color=accent, bold=True, align=PP_ALIGN.CENTER, line_spacing=1.0)],
        )
        textbox(
            s,
            tx,
            ty + 0.78,
            tile_w,
            0.2,
            [P(en, size=7.5, color=RGBColor.from_string("7E9AB5"), align=PP_ALIGN.CENTER, line_spacing=1.0)],
        )
        textbox(
            s,
            tx,
            ty + 0.98,
            tile_w,
            0.34,
            [P(cn, size=14, color=RGBColor.from_string("DCE8F5"), bold=True, align=PP_ALIGN.CENTER, line_spacing=1.0)],
        )

    add_notes(
        s,
        "各位老师好，我是XXX。我的毕业设计题目是《基于 STAR 规则引擎与 LLM 要素提取的模拟面试评测系统设计与实现》。"
        "下面从选题背景、研究现状、主要研究内容、预期目标与实施方案五个方面进行汇报。",
    )


# --------------------------------------------------------------------------- #
# 02 目录
# --------------------------------------------------------------------------- #
def slide_toc():
    s = content_slide(
        "CONTENTS",
        "汇报提纲",
        "围绕“为什么做—做什么—怎么做—做到什么程度”展开，共五个部分。",
        2,
        "汇报分为五个部分：先说明选题背景与意义；再梳理研究现状与可行性分析；然后重点介绍研究内容与创新点；"
        "最后给出预期目标、实验验证方案和进度安排。",
    )
    items = [
        ("01", "选题背景与意义", "研究缘起、问题定义与研究价值"),
        ("02", "国内外研究现状与可行性分析", "代表性工作、可行性与条件"),
        ("03", "主要研究内容", "要素提取、规则引擎、融合评测与系统实现"),
        ("04", "预期目标与验证方案", "预期成果、评价指标与实验设计"),
        ("05", "实施方案与进度安排", "技术路线、阶段计划与里程碑"),
    ]
    y0, row_h, gap = 1.84, 0.86, 0.14
    for i, (num, title, desc) in enumerate(items):
        y = y0 + i * (row_h + gap)
        textbox(s, 0.86, y, 0.7, row_h, [P(num, size=25, color=RGBColor.from_string("9DB9DD"), bold=True, line_spacing=1.0)], anchor=MSO_ANCHOR.MIDDLE)
        textbox(s, 1.78, y, 5.4, row_h, [P(title, size=17, color=NAVY, bold=True, line_spacing=1.0)], anchor=MSO_ANCHOR.MIDDLE)
        textbox(s, 7.25, y, 5.2, row_h, [P(desc, size=11.5, color=GRAY, line_spacing=1.0)], anchor=MSO_ANCHOR.MIDDLE)
        hline(s, MARGIN, y + row_h + 0.02, CONTENT_W, color=RGBColor.from_string("E9EFF6"))


# --------------------------------------------------------------------------- #
# 03 选题背景
# --------------------------------------------------------------------------- #
def slide_background():
    s = content_slide(
        "01 / 选题背景与意义",
        "选题背景：模拟面试评测的三重挑战",
        "模拟面试正在成为求职备考的刚需，但“能练”之外，更重要的是“评得准、说得清、可复现”。",
        3,
        "模拟面试已经成为求职备考的常见方式，但现有评测存在三方面问题：人工成本高、评分尺度不一、反馈缺少依据。"
        "因此本文希望把 STAR 的结构化框架与大语言模型的语义理解能力结合起来，形成可解释的混合评测方法。",
    )
    cards = [
        ("01", "练习需求高频，人工供给有限", "真人模拟面试成本高、时间难协调，难以支撑高频、常态化的练习与复盘。"),
        ("02", "评分尺度不一，结果难以复现", "依赖面试官经验，不同人、不同时间的评分差异大，缺乏统一的结构化依据。"),
        ("03", "反馈缺少依据，改进难以落地", "多数工具只给总分或笼统评语，难以说明“哪一段回答、哪个要素”存在问题。"),
    ]
    cw, gap = 3.75, 0.29
    for i, (num, title, desc) in enumerate(cards):
        x = MARGIN + i * (cw + gap)
        card(s, x, 1.82, cw, 2.95)
        textbox(s, x + 0.28, 1.98, 1.0, 0.45, [P(num, size=23, color=RGBColor.from_string("B7CCE5"), bold=True, line_spacing=1.0)])
        textbox(s, x + 0.28, 2.50, cw - 0.56, 0.55, [P(title, size=14.5, color=NAVY, bold=True, line_spacing=1.1)])
        textbox(s, x + 0.28, 3.02, cw - 0.56, 1.58, [P(desc, size=11.2, color=GRAY, line_spacing=1.32)])

    # 研究切入点
    box(s, MARGIN, 4.98, CONTENT_W, 1.55, NAVY, radius=0.07)
    textbox(s, MARGIN + 0.35, 5.14, 4.0, 0.3, [P("研究切入点", size=10.5, color=RGBColor.from_string("7DD3C7"), bold=True, line_spacing=1.0)])
    textbox(
        s,
        MARGIN + 0.35,
        5.45,
        CONTENT_W - 0.7,
        0.9,
        [
            P(
                "以 STAR（情境—任务—行动—结果）法则为结构约束，让 LLM 提取要素与原文证据，让规则引擎完成校验与解释，最终给出可追溯的混合评分。",
                size=14.5,
                color=WHITE,
                bold=True,
                line_spacing=1.3,
            )
        ],
    )


# --------------------------------------------------------------------------- #
# 04 研究问题与总体思路
# --------------------------------------------------------------------------- #
def slide_approach():
    s = content_slide(
        "01 / 选题背景与意义",
        "研究问题与总体思路",
        "核心思想：将“语义理解”交给 LLM，将“结构约束与评分解释”交给规则引擎，二者协同完成评测。",
        4,
        "总体思路是一条四步链路：候选人回答先由 LLM 抽取 S、T、A、R 四类要素及原文证据和置信度，"
        "再由规则引擎逐条校验并生成解释，最后与 LLM 的语义评分融合，输出综合分、维度分、证据链和改进建议。"
        "围绕这条链路，需要解决要素抽取、规则形式化和分数融合三个关键问题。",
    )
    steps = [
        ("候选人回答", ["行为类 / 项目经历类开放回答"], BG_LIGHT, NAVY, GRAY),
        ("LLM 要素提取", ["S / T / A / R + 原文证据 + 置信度"], BLUE_LIGHT, BLUE_DARK, GRAY),
        ("STAR 规则引擎", ["完整性 / 具体性 / 主体性", "量化性 / 逻辑性 / 相关性"], TEAL_LIGHT, TEAL_DARK, GRAY),
        ("融合评测输出", ["综合得分 + 维度得分", "证据链 + 改进建议"], NAVY, WHITE, RGBColor.from_string("C7D7E8")),
    ]
    bw, gap = 2.74, 0.29
    for i, (title, desc_lines, fill, title_color, desc_color) in enumerate(steps):
        x = MARGIN + i * (bw + gap)
        box(s, x, 1.82, bw, 1.35, fill, radius=0.07)
        textbox(s, x + 0.12, 1.97, bw - 0.24, 0.36, [P(title, size=14.5, color=title_color, bold=True, align=PP_ALIGN.CENTER, line_spacing=1.0)])
        textbox(
            s,
            x + 0.14,
            2.36,
            bw - 0.28,
            0.72,
            [P(line, size=10.3, color=desc_color, align=PP_ALIGN.CENTER, line_spacing=1.18) for line in desc_lines],
            anchor=MSO_ANCHOR.MIDDLE,
        )
        if i < 3:
            arrow_right(s, x + bw + 0.025, 2.37)

    textbox(s, MARGIN, 3.50, 6.0, 0.3, [P("拟解决的关键问题", size=12, color=BLUE, bold=True, line_spacing=1.0)])
    hline(s, 2.28, 3.65, 10.3, color=RGBColor.from_string("E3EBF5"))
    qs = [
        ("Q1", "要素如何准确抽取？", "面对隐式表达、事件交叉与要素缺失，如何识别 S/T/A/R，并给出可追溯的原文证据？", "→ 对应研究内容一：STAR 要素提取"),
        ("Q2", "规则如何形式化落地？", "如何把 STAR 的结构要求转化为可配置、可扩展、可解释的规则与权重？", "→ 对应研究内容二：STAR 规则引擎"),
        ("Q3", "分数如何融合校准？", "规则分与 LLM 语义分如何加权、处理冲突，并在模型故障时平稳降级？", "→ 对应研究内容三：融合评测"),
    ]
    qw, qgap = 3.81, 0.20
    for i, (tag, title, desc, mapping) in enumerate(qs):
        x = MARGIN + i * (qw + qgap)
        card(s, x, 3.92, qw, 2.64)
        chip(s, x + 0.26, 4.12, 0.52, 0.30, tag, fill=BLUE, color=WHITE, size=10.5)
        textbox(s, x + 0.26, 4.55, qw - 0.52, 0.4, [P(title, size=14.5, color=NAVY, bold=True, line_spacing=1.0)])
        textbox(s, x + 0.26, 5.05, qw - 0.52, 0.95, [P(desc, size=11, color=GRAY, line_spacing=1.35)])
        textbox(s, x + 0.26, 6.12, qw - 0.52, 0.28, [P(mapping, size=9.4, color=BLUE, line_spacing=1.0)])


# --------------------------------------------------------------------------- #
# 05 研究意义
# --------------------------------------------------------------------------- #
def slide_significance():
    s = content_slide(
        "01 / 选题背景与意义",
        "研究意义",
        "在理论上探索“规则 + 模型”的混合评测范式，在实践上形成可解释、可复用的模拟面试评测能力。",
        5,
        "研究意义主要体现在两个层面：理论上，把行为面试的结构化理论与可解释规则推理结合，探索规则与模型混合的评测范式；"
        "实践上，帮助求职者获得可操作的改进建议，也为高校和培训机构提供低成本的标准化训练工具。",
    )
    columns = [
        (
            "理论意义",
            BLUE,
            [
                "方法融合：将 STAR 行为面试理论与符号规则推理结合，探索“神经语义理解 + 符号规则约束”的混合评测范式。",
                "可解释评测：把评分依据显式化为要素、规则与证据，提升开放式回答评测的可解释性与可复现性。",
                "方法参考：为规则与 LLM 的融合权重校准、冲突处理与稳定性评估提供实验依据。",
            ],
        ),
        (
            "实践意义",
            TEAL,
            [
                "求职者：逐要素、逐规则指出回答短板，给出可执行的改进建议，提升练习与复盘效率。",
                "高校 / 培训机构：以较低成本开展标准化、可规模化的模拟面试训练与能力评估。",
                "工程复用：沉淀要素抽取组件、可配置规则引擎与评测服务，可复用于其他开放回答评测场景。",
            ],
        ),
    ]
    cw, gap = 5.73, 0.37
    for i, (title, accent, bullets) in enumerate(columns):
        x = MARGIN + i * (cw + gap)
        card(s, x, 1.82, cw, 4.18)
        card_title(s, x + 0.28, 2.02, title, accent=accent, size=15.5, width=4.8)
        paras = [P(b, size=11.5, color=GRAY, bullet=True, space_after=12, line_spacing=1.32) for b in bullets]
        textbox(s, x + 0.28, 2.58, cw - 0.56, 3.2, paras)

    box(s, MARGIN, 6.15, CONTENT_W, 0.52, BLUE_LIGHT, radius=0.1)
    textbox(
        s,
        MARGIN,
        6.15,
        CONTENT_W,
        0.52,
        [
            P(
                "一句话：让模拟面试评分既能“听懂内容”，又能“讲清依据”。",
                size=12.5,
                color=NAVY,
                bold=True,
                align=PP_ALIGN.CENTER,
                line_spacing=1.0,
            )
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )


# --------------------------------------------------------------------------- #
# 06 国内外研究现状
# --------------------------------------------------------------------------- #
def slide_related_work():
    s = content_slide(
        "02 / 研究现状与可行性",
        "国内外研究现状",
        "相关研究主要围绕行为面试的结构化分析、LLM 模拟面试系统以及 LLM 自动评测的可靠性展开。",
        6,
        "研究现状可以归纳为三条线：行为面试与 STAR 的结构化分析、LLM 模拟面试系统，以及 LLM 自动评分的可靠性。"
        "近期工作如 CALIBER 和 PolyInterview 都开始把 STAR 要素与证据引入评测，但多数仍是端到端 LLM 或人工辅助；"
        "把 STAR 规则显式形式化并与 LLM 要素提取深度融合的工作仍然较少。",
    )
    cols = [
        (
            "行为面试与 STAR",
            BLUE,
            [
                "STAR 是结构化行为面试的通用分析框架，强调情境、任务、个人行动与结果。",
                "CALIBER [2] 用 LLM 高亮 STAR 片段作为“注意支架”，最终评分仍由标注者完成，突出可审计性。",
            ],
        ),
        (
            "LLM 模拟面试系统",
            TEAL,
            [
                "PolyInterview [3] 基于 JD 与简历生成问题，支持多轮追问与多模态评估。",
                "依据 KSA（知识、技能、能力）与 STAR 框架，将每项评分与行为证据、改进建议关联。",
            ],
        ),
        (
            "LLM 自动评测的可靠性",
            AMBER,
            [
                "LLM-as-a-Judge [1] 语义理解能力强，但存在位置、冗长、自我偏好等评分偏差。",
                "纯模型评分波动大、依据不足，需要校准、证据约束与规则化约束。",
            ],
        ),
    ]
    cw, gap = 3.75, 0.29
    for i, (title, accent, bullets) in enumerate(cols):
        x = MARGIN + i * (cw + gap)
        card(s, x, 1.82, cw, 2.95)
        card_title(s, x + 0.26, 2.00, title, accent=accent, size=14.2, width=3.15)
        paras = [P(b, size=10.6, color=GRAY, bullet=True, space_after=8, line_spacing=1.24) for b in bullets]
        textbox(s, x + 0.26, 2.55, cw - 0.52, 2.05, paras)

    # 研究空白
    box(s, MARGIN, 4.98, CONTENT_W, 1.45, AMBER_LIGHT, radius=0.07)
    box(s, MARGIN + 0.32, 5.18, 0.06, 1.05, AMBER, kind=MSO_SHAPE.RECTANGLE)
    textbox(s, MARGIN + 0.52, 5.13, 5.0, 0.28, [P("研究空白", size=10.5, color=AMBER, bold=True, line_spacing=1.0)])
    textbox(
        s,
        MARGIN + 0.52,
        5.44,
        CONTENT_W - 1.0,
        0.85,
        [
            P(
                "现有工作多为“端到端 LLM”或“人工 + 模型辅助”模式；将 STAR 规则显式形式化、可配置执行，"
                "并与 LLM 要素提取深度融合的混合评测方法，仍缺少系统研究。",
                size=11.8,
                color=NAVY,
                line_spacing=1.3,
            )
        ],
    )
    textbox(
        s,
        MARGIN,
        6.55,
        CONTENT_W,
        0.28,
        [
            P(
                "代表性文献：[1] Zheng et al., NeurIPS 2023；[2] Kappaz et al., EMNLP 2026；[3] Wen et al., arXiv:2607.10310, 2026。",
                size=8.7,
                color=GRAY_LIGHT,
                line_spacing=1.0,
            )
        ],
    )


# --------------------------------------------------------------------------- #
# 07 可行性分析
# --------------------------------------------------------------------------- #
def slide_foundation():
    s = content_slide(
        "02 / 研究现状与可行性",
        "可行性分析",
        "STAR 理论、LLM 要素抽取与规则引擎技术均较成熟，项目在理论、技术、数据与实验条件上具备可行性。",
        7,
        "从可行性看，STAR 法则与规则引擎方法成熟，LLM 结构化输出、异步任务和报告生成都有可用框架；"
        "数据上可以结合公开面经、模拟回答与脱敏采集构建标注集；技术上拟采用 Spring Boot、Spring AI、"
        "PostgreSQL、Redis 和 React 等成熟技术栈，实验成本与进度可控。",
    )
    features = [
        ("01", "理论可行", "STAR 法则成熟，规则推理与 LLM 语义理解互补，研究路线清晰。"),
        ("02", "技术可行", "LLM 结构化输出、规则引擎、异步任务与前端可视化均有成熟框架支撑。"),
        ("03", "数据可行", "公开面经 + 模拟回答 + 脱敏采集；人工标注 S/T/A/R 与评分，并做双人校验。"),
        ("04", "实验可行", "通过 API 调用 LLM、本地运行规则引擎，单次评测时延与实验成本可控。"),
        ("05", "实施可行", "开发环境、部署组件与测试工具体系成熟，可分模块逐步实现。"),
        ("06", "进度可行", "五阶段推进，先小样本验证再扩展题型与规模，设置中期检查点。"),
    ]
    cw, gap = 3.75, 0.29
    for i, (num, title, desc) in enumerate(features):
        x = MARGIN + (i % 3) * (cw + gap)
        y = 1.82 + (i // 3) * 2.10
        card(s, x, y, cw, 1.95)
        textbox(s, x + 0.24, y + 0.18, 0.45, 0.25, [P(num, size=10.5, color=BLUE, bold=True, line_spacing=1.0)])
        textbox(s, x + 0.60, y + 0.15, cw - 0.84, 0.34, [P(title, size=14.2, color=NAVY, bold=True, line_spacing=1.0)])
        textbox(s, x + 0.24, y + 0.55, cw - 0.48, 1.28, [P(desc, size=10.8, color=GRAY, line_spacing=1.3)])

    box(s, MARGIN, 6.04, CONTENT_W, 0.52, BG_LIGHT, radius=0.08)
    textbox(
        s,
        MARGIN,
        6.04,
        CONTENT_W,
        0.52,
        [
            P(
                runs=[
                    R("拟用技术栈　", size=10.5, color=BLUE, bold=True),
                    R(
                        "Spring Boot 4.1  ·  Java 25  ·  Spring AI 2.0  ·  PostgreSQL + pgvector  ·  Redis Stream  ·  React 18 + TypeScript",
                        size=10.5,
                        color=GRAY,
                    ),
                ],
                align=PP_ALIGN.CENTER,
                line_spacing=1.0,
            )
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )


# --------------------------------------------------------------------------- #
# 08 研究内容总览
# --------------------------------------------------------------------------- #
def slide_contents_overview():
    s = content_slide(
        "03 / 主要研究内容",
        "主要研究内容",
        "围绕“要素提取—规则设计—融合评测—系统实现—实验验证”展开五项研究工作。",
        8,
        "本文的研究内容可以概括为五项：STAR 要素提取、规则引擎、规则与 LLM 的融合评测、系统实现以及实验验证。"
        "前三项构成方法层，后两项完成工程落地和效果验证。",
    )
    rows = [
        ("01", "STAR 要素提取方法", "基于 LLM 结构化输出抽取 S/T/A/R、原文证据与置信度，处理缺失、隐式表达与多事件回答。"),
        ("02", "STAR 规则引擎", "将完整性、具体性、主体性、量化性、逻辑性等规则形式化，支持配置、求值与解释生成。"),
        ("03", "规则–LLM 融合评测", "设计维度权重、置信度调节与冲突处理策略，校准综合得分，并支持降级评分。"),
        ("04", "模拟面试评测系统实现", "设计并实现 STAR 评测模块，贯通“作答—抽取—规则—评分—报告”闭环。"),
        ("05", "实验与验证", "构建标注数据集，开展对比、消融、一致性与稳定性实验，验证方法的有效性。"),
    ]
    y0, row_h, gap = 1.82, 0.84, 0.14
    for i, (num, title, desc) in enumerate(rows):
        y = y0 + i * (row_h + gap)
        card(s, MARGIN, y, CONTENT_W, row_h)
        textbox(s, MARGIN + 0.22, y, 0.62, row_h, [P(num, size=20, color=RGBColor.from_string("7FA4D6"), bold=True, line_spacing=1.0)], anchor=MSO_ANCHOR.MIDDLE)
        textbox(s, MARGIN + 0.90, y, 3.0, row_h, [P(title, size=14.3, color=NAVY, bold=True, line_spacing=1.0)], anchor=MSO_ANCHOR.MIDDLE)
        textbox(s, MARGIN + 3.90, y, 7.55, row_h, [P(desc, size=10.9, color=GRAY, line_spacing=1.15)], anchor=MSO_ANCHOR.MIDDLE)


# --------------------------------------------------------------------------- #
# 09 要素提取
# --------------------------------------------------------------------------- #
def slide_extraction():
    s = content_slide(
        "03 / 主要研究内容",
        "研究内容一：LLM 驱动的 STAR 要素提取",
        "让模型抽取“要素 + 证据 + 置信度”，而不是直接给分；结构化输出保证结果可核验、可计算。",
        9,
        "要素提取是整条链路的基础。这里不是让 LLM 直接打分，而是用结构化输出抽取 S、T、A、R 四类要素，"
        "同时保留原文证据、置信度和缺失标记。为保证稳定性和可核验性，会做分句去噪、JSON Schema 校验、失败重试，"
        "并处理隐式表达和多事件回答。",
    )
    steps = [
        ("① 回答文本", "原始作答内容"),
        ("② 分句与去噪", "切分事件、清理口语"),
        ("③ LLM 结构化抽取", "Prompt + JSON Schema"),
        ("④ 校验与重试", "证据定位、缺失判定"),
        ("⑤ 要素 JSON", "S/T/A/R + 证据 + 置信度"),
    ]
    bw, gap = 2.14, 0.28
    for i, (title, desc) in enumerate(steps):
        x = MARGIN + i * (bw + gap)
        box(s, x, 1.80, bw, 1.02, BG_LIGHT, radius=0.08)
        textbox(s, x + 0.08, 1.93, bw - 0.16, 0.30, [P(title, size=12.0, color=NAVY, bold=True, align=PP_ALIGN.CENTER, line_spacing=1.0)])
        textbox(s, x + 0.08, 2.28, bw - 0.16, 0.40, [P(desc, size=9.3, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.1)])
        if i < 4:
            arrow_right(s, x + bw + 0.02, 2.18)

    # JSON 示例
    box(s, MARGIN, 3.08, 5.5, 3.5, NAVY, radius=0.07)
    textbox(s, MARGIN + 0.30, 3.24, 4.8, 0.28, [P("输出结构（示例）", size=11.3, color=RGBColor.from_string("7DD3C7"), bold=True, line_spacing=1.0)])
    code_lines = [
        "{",
        '  "situation": {"summary": "…", "evidence": "…", "confidence": 0.92},',
        '  "task": {"summary": "…", "evidence": "…", "confidence": 0.88},',
        '  "action": {"summary": "…", "evidence": "…", "confidence": 0.91},',
        '  "result": {"summary": "…", "evidence": "…", "confidence": 0.76},',
        '  "missing": []',
        "}",
    ]
    textbox(
        s,
        MARGIN + 0.30,
        3.60,
        4.95,
        1.95,
        [P(line, size=8.8, color=RGBColor.from_string("DCE8F5"), latin=FONT_MONO, ea=FONT_EA, line_spacing=1.15) for line in code_lines],
    )
    textbox(
        s,
        MARGIN + 0.30,
        5.05,
        4.95,
        0.62,
        [
            P(
                "字段说明：summary 为要素摘要，evidence 为原文证据片段，confidence 为抽取置信度，missing 记录缺失要素。",
                size=9.0,
                color=RGBColor.from_string("93ABC4"),
                line_spacing=1.25,
            )
        ],
    )

    # 右侧四个设计要点
    points = [
        ("显式 / 隐式要素识别", "区分直接表述与隐含信息；缺失要素显式标记，避免模型过度推断。"),
        ("多事件拆分与归并", "对包含多段经历的回答按事件切分，保持事件边界与要素对应关系。"),
        ("原文证据与置信度", "每个要素输出证据片段与置信度，为规则求值与反馈追溯提供依据。"),
        ("稳定输出保障", "JSON Schema 校验、失败重试与降级策略，降低结构化抽取的波动。"),
    ]
    cw, ch, gap = 2.98, 1.63, 0.17
    for i, (title, desc) in enumerate(points):
        x = 6.45 + (i % 2) * (cw + gap)
        y = 3.08 + (i // 2) * (ch + gap)
        card(s, x, y, cw, ch)
        textbox(s, x + 0.20, y + 0.16, cw - 0.4, 0.36, [P(title, size=12.3, color=NAVY, bold=True, line_spacing=1.0)])
        textbox(s, x + 0.20, y + 0.54, cw - 0.4, 1.0, [P(desc, size=10.2, color=GRAY, line_spacing=1.25)])


# --------------------------------------------------------------------------- #
# 10 规则引擎
# --------------------------------------------------------------------------- #
def slide_rule_engine():
    s = content_slide(
        "03 / 主要研究内容",
        "研究内容二：可配置的 STAR 规则引擎",
        "把面试经验沉淀为可配置的规则集，让每一条扣分都能定位到要素与原文证据。",
        10,
        "规则引擎把 STAR 法则拆成可配置的规则：完整性、具体性、主体性、量化性、逻辑性和相关性。"
        "每条规则都有明确的判定条件和解释模板，规则、权重和阈值以声明式配置管理。"
        "规则引擎读取上一步的要素 JSON，逐条求值并输出维度分和解释标签。",
    )
    # 列头
    textbox(s, MARGIN + 0.22, 1.66, 1.2, 0.24, [P("规则维度", size=9.2, color=GRAY_LIGHT, bold=True, line_spacing=1.0)])
    textbox(s, MARGIN + 1.42, 1.66, 2.6, 0.24, [P("判定内容", size=9.2, color=GRAY_LIGHT, bold=True, line_spacing=1.0)])
    textbox(s, MARGIN + 4.15, 1.66, 2.4, 0.24, [P("示例", size=9.2, color=GRAY_LIGHT, bold=True, line_spacing=1.0)])
    rules = [
        ("完整性", "S / T / A / R 是否齐全", "缺少 Result → 标记并扣分"),
        ("具体性", "是否具备时间、场景、对象等细节", "“优化了系统” → 细节不足"),
        ("主体性", "行动是否突出“我”的个人贡献", "通篇“我们” → 贡献不清"),
        ("量化性", "结果是否有数据或可比较基准", "“提升明显” → 缺少指标"),
        ("逻辑性", "要素顺序与因果关系是否连贯", "行动与结果不对应 → 断裂"),
        ("相关性", "回答是否切中问题核心", "答非所问、大量跑题"),
    ]
    y0, rh, gap = 1.96, 0.63, 0.12
    for i, (dim, judge, example) in enumerate(rules):
        y = y0 + i * (rh + gap)
        card(s, MARGIN, y, 6.95, rh)
        textbox(s, MARGIN + 0.22, y, 1.18, rh, [P(dim, size=12.2, color=BLUE, bold=True, line_spacing=1.0)], anchor=MSO_ANCHOR.MIDDLE)
        textbox(s, MARGIN + 1.42, y, 2.65, rh, [P(judge, size=10.3, color=GRAY, line_spacing=1.12)], anchor=MSO_ANCHOR.MIDDLE)
        textbox(s, MARGIN + 4.15, y, 2.58, rh, [P(example, size=10.0, color=GRAY_LIGHT, line_spacing=1.12)], anchor=MSO_ANCHOR.MIDDLE)

    # 右侧：引擎流程
    card(s, 7.95, 1.68, 4.63, 2.55)
    card_title(s, 8.18, 1.84, "引擎流程", accent=BLUE, size=13.2, width=3.8)
    flow = [
        "输入：要素 JSON + 规则配置",
        "求值：逐条规则判定，汇总维度分",
        "输出：维度得分 + 解释标签 + 证据引用",
    ]
    for i, text in enumerate(flow):
        y = 2.28 + i * 0.55
        box(s, 8.18, y, 4.17, 0.45, WHITE, radius=0.08)
        textbox(s, 8.30, y, 3.95, 0.45, [P(text, size=9.7, color=NAVY, line_spacing=1.0)], anchor=MSO_ANCHOR.MIDDLE)

    box(s, 7.95, 4.38, 4.63, 1.05, BLUE_LIGHT, radius=0.07)
    textbox(
        s,
        7.95,
        4.50,
        4.63,
        0.40,
        [P("规则分 = 100 × Σ(w_i × s_i) / Σw_i", size=14.0, color=NAVY, bold=True, align=PP_ALIGN.CENTER, line_spacing=1.0)],
    )
    textbox(
        s,
        7.95,
        4.92,
        4.63,
        0.28,
        [P("w_i：规则权重　s_i：规则满足度", size=9.2, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.0)],
    )

    card(s, 7.95, 5.58, 4.63, 1.1)
    card_title(s, 8.18, 5.70, "配置与扩展", accent=TEAL, size=13.2, width=3.8)
    textbox(
        s,
        8.18,
        6.06,
        4.17,
        0.55,
        [
            P(
                "规则、权重、阈值以 YAML / 数据库声明式配置；支持增删规则与灰度调整，引擎无状态、可单元测试。",
                size=10.0,
                color=GRAY,
                line_spacing=1.2,
            )
        ],
    )


# --------------------------------------------------------------------------- #
# 11 融合评测
# --------------------------------------------------------------------------- #
def slide_fusion():
    s = content_slide(
        "03 / 主要研究内容",
        "研究内容三：规则与 LLM 融合的评测模型",
        "规则分保证“结构与证据”，LLM 分保证“语义与表达”，通过加权、校准与冲突处理得到最终评分。",
        11,
        "融合阶段将规则分与 LLM 语义分按维度加权，公式中 α 是可校准的权重。规则分强调结构和证据，"
        "LLM 分强调内容正确性、深度和表达质量。我们还会处理两者冲突、引入置信度调节，并在 LLM 不可用时降级为规则评分。",
    )
    # 公式
    box(s, MARGIN, 1.82, CONTENT_W, 1.25, BLUE_LIGHT, radius=0.07)
    textbox(
        s,
        MARGIN,
        1.96,
        CONTENT_W,
        0.52,
        [
            P(
                runs=[
                    R("Score", size=19, color=NAVY, bold=True, latin=FONT_SERIF),
                    R("final", size=12, color=NAVY, bold=True, latin=FONT_SERIF, baseline=-25000),
                    R(" = α · Score", size=19, color=NAVY, bold=True, latin=FONT_SERIF),
                    R("rule", size=12, color=NAVY, bold=True, latin=FONT_SERIF, baseline=-25000),
                    R(" + (1 − α) · Score", size=19, color=NAVY, bold=True, latin=FONT_SERIF),
                    R("llm", size=12, color=NAVY, bold=True, latin=FONT_SERIF, baseline=-25000),
                ],
                align=PP_ALIGN.CENTER,
                line_spacing=1.0,
            )
        ],
    )
    textbox(
        s,
        MARGIN,
        2.56,
        CONTENT_W,
        0.3,
        [
            P(
                "α 按题型与维度校准（初始取 0.4，由实验确定）；0 ≤ α ≤ 1",
                size=10.2,
                color=GRAY,
                align=PP_ALIGN.CENTER,
                line_spacing=1.0,
            )
        ],
    )

    cols = [
        (
            "分维度融合",
            "规则负责要素完整、具体、主体、量化与逻辑；LLM 负责内容正确性、技术深度、表达质量与相关性。",
        ),
        (
            "置信度与冲突处理",
            "规则分与 LLM 分差异超过阈值时标记冲突，保留双评分与依据；低置信度要素不做硬性扣分。",
        ),
        (
            "参数校准与降级",
            "以专家标注为参照，通过网格搜索 / 回归确定权重；LLM 不可用时降级为规则评分并异步重试。",
        ),
    ]
    cw, gap = 3.81, 0.20
    for i, (title, body) in enumerate(cols):
        x = MARGIN + i * (cw + gap)
        card(s, x, 3.25, cw, 1.95)
        textbox(s, x + 0.24, 3.43, cw - 0.48, 0.38, [P(title, size=14.0, color=NAVY, bold=True, line_spacing=1.0)])
        textbox(s, x + 0.24, 3.90, cw - 0.48, 1.15, [P(body, size=10.5, color=GRAY, line_spacing=1.32)])

    box(s, MARGIN, 5.38, CONTENT_W, 1.22, NAVY, radius=0.07)
    textbox(s, MARGIN + 0.35, 5.54, 4.0, 0.28, [P("可解释输出", size=10.5, color=RGBColor.from_string("7DD3C7"), bold=True, line_spacing=1.0)])
    textbox(
        s,
        MARGIN + 0.35,
        5.86,
        CONTENT_W - 0.7,
        0.5,
        [
            P(
                "综合得分　｜　五维评分　｜　规则命中与要素证据链　｜　逐条改进建议",
                size=14.0,
                color=WHITE,
                bold=True,
                line_spacing=1.0,
            )
        ],
    )


# --------------------------------------------------------------------------- #
# 12 系统设计与实现
# --------------------------------------------------------------------------- #
def slide_system():
    s = content_slide(
        "03 / 主要研究内容",
        "研究内容四：系统设计与实现",
        "拟设计分层架构的模拟面试评测系统，将 STAR 评测模块与面试流程、异步任务、报告服务贯通。",
        12,
        "系统实现上拟采用分层架构：前端负责面试作答、评测报告与证据展示；后端设计面试会话、要素提取、"
        "规则引擎、融合评测和报告服务；底层使用 Spring AI、Redis Stream 和 PostgreSQL。"
        "评测任务异步执行，结果持久化并支持报告导出。",
    )
    left_x, left_w = MARGIN, 7.5

    # 前端层
    card(s, left_x, 1.82, left_w, 1.0)
    textbox(s, left_x + 0.22, 1.94, 6.8, 0.28, [P("前端　React 18 + TypeScript", size=11.0, color=BLUE, bold=True, line_spacing=1.0)])
    for i, label in enumerate(["面试作答页", "评测报告页", "证据高亮 / 导出"]):
        box(s, left_x + 0.22 + i * 2.35, 2.33, 2.20, 0.36, WHITE, radius=0.15)
        textbox(s, left_x + 0.22 + i * 2.35, 2.33, 2.20, 0.36, [P(label, size=9.7, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.0)], anchor=MSO_ANCHOR.MIDDLE)
    arrow_down(s, left_x + left_w / 2 - 0.15, 2.88)

    # 后端层
    card(s, left_x, 3.14, left_w, 1.60)
    textbox(s, left_x + 0.22, 3.26, 6.8, 0.28, [P("后端　Spring Boot 4.1 + Java 25", size=11.0, color=BLUE, bold=True, line_spacing=1.0)])
    modules = ["面试会话", "STAR 评测服务", "要素提取服务", "规则引擎", "报告服务"]
    for i, label in enumerate(modules):
        box(s, left_x + 0.22 + i * 1.42, 3.66, 1.30, 0.82, WHITE, radius=0.1)
        textbox(
            s,
            left_x + 0.22 + i * 1.42,
            3.66,
            1.30,
            0.82,
            [P(label, size=9.2, color=NAVY, bold=True, align=PP_ALIGN.CENTER, line_spacing=1.1)],
            anchor=MSO_ANCHOR.MIDDLE,
        )
    arrow_down(s, left_x + left_w / 2 - 0.15, 4.78)

    # 数据与 AI 层
    card(s, left_x, 5.04, left_w, 1.35)
    textbox(s, left_x + 0.22, 5.16, 6.8, 0.28, [P("数据与 AI 能力", size=11.0, color=BLUE, bold=True, line_spacing=1.0)])
    data_chips = [
        (left_x + 0.22, 2.15, "Spring AI", "多 LLM Provider"),
        (left_x + 2.47, 2.15, "Redis Stream", "异步评测 / 重试"),
        (left_x + 4.72, 2.60, "PostgreSQL + pgvector", "会话 / 题库 / 规则 / 报告"),
    ]
    for cx, cw, top, bottom in data_chips:
        box(s, cx, 5.54, cw, 0.68, WHITE, radius=0.12)
        textbox(
            s,
            cx,
            5.54,
            cw,
            0.68,
            [
                P(top, size=9.5, color=NAVY, bold=True, align=PP_ALIGN.CENTER, line_spacing=1.0),
                P(bottom, size=8.5, color=GRAY, align=PP_ALIGN.CENTER, line_spacing=1.05),
            ],
            anchor=MSO_ANCHOR.MIDDLE,
        )

    # 右侧实现要点
    card(s, 8.50, 1.82, 4.08, 2.25)
    card_title(s, 8.73, 1.98, "实现要点", accent=TEAL, size=14.0, width=3.4)
    bullets = [
        "设计统一评估服务，编排“抽取 → 规则 → 融合”链路",
        "Prompt 模板化，结构化输出接入统一校验与重试组件",
        "规则声明式配置，引擎无状态，便于单元测试与扩展",
        "评测异步执行，失败重试与降级，结果持久化",
        "前端设计 STAR 评分卡、证据高亮与改进建议",
    ]
    textbox(
        s,
        8.73,
        2.42,
        3.60,
        1.45,
        [P(b, size=10.2, color=GRAY, bullet=True, space_after=8, line_spacing=1.2) for b in bullets],
    )

    # 右侧风险与应对
    card(s, 8.50, 4.22, 4.08, 2.16)
    card_title(s, 8.73, 4.38, "风险与应对", accent=AMBER, size=14.0, width=3.4)
    risks = [
        "抽取不稳定：Schema 校验 + 失败重试 + 规则降级",
        "评分冲突：阈值检测，保留双评分与依据",
        "标注成本：小样本先行、双人标注与抽检",
        "模型漂移：记录模型、Prompt 与规则版本",
    ]
    textbox(
        s,
        8.73,
        4.82,
        3.60,
        1.35,
        [P(r, size=9.8, color=GRAY, bullet=True, space_after=8, line_spacing=1.2) for r in risks],
    )

    textbox(
        s,
        MARGIN,
        6.53,
        CONTENT_W,
        0.28,
        [P("设计原则：分层解耦  ·  可配置  ·  可解释  ·  可降级", size=10.3, color=GRAY, line_spacing=1.0)],
    )


# --------------------------------------------------------------------------- #
# 13 特色与创新
# --------------------------------------------------------------------------- #
def slide_innovation():
    s = content_slide(
        "03 / 主要研究内容",
        "特色与创新点",
        "在方法、规则与系统三个层面形成差异化：证据可追溯、规则可配置、评分可校准。",
        13,
        "本文的特色主要有四点：一是要素级证据链，让评分可以追溯到原文片段；二是可配置的 STAR 规则引擎；"
        "三是规则与 LLM 的混合评测；四是在模拟面试平台中形成完整闭环。",
    )
    cards = [
        ("01", "要素级证据链", "输出 S/T/A/R 要素、原文证据与置信度，评分与反馈可定位到具体回答片段，避免“只给结论”。", "可追溯 · 可复核"),
        ("02", "可配置 STAR 规则引擎", "将结构要求形式化为规则、权重与阈值；规则可增删、可解释，且不依赖微调模型。", "声明式 · 可扩展"),
        ("03", "规则–LLM 混合评测", "分维度融合规则分与语义分，结合置信度与冲突处理，在可解释性与语义理解间取得平衡。", "可校准 · 可降级"),
        ("04", "系统闭环实现", "拟在模拟面试平台中实现集成，覆盖出题、作答、评测、反馈与报告导出的完整链路。", "可演示 · 可复用"),
    ]
    cw, ch, gap = 5.815, 1.95, 0.18
    for i, (num, title, body, tag) in enumerate(cards):
        x = MARGIN + (i % 2) * (cw + gap)
        y = 1.82 + (i // 2) * (ch + gap)
        card(s, x, y, cw, ch)
        textbox(s, x + 0.26, y + 0.16, 0.55, 0.36, [P(num, size=17, color=RGBColor.from_string("9DB9DD"), bold=True, line_spacing=1.0)])
        textbox(s, x + 0.78, y + 0.14, cw - 1.0, 0.4, [P(title, size=15.0, color=NAVY, bold=True, line_spacing=1.0)])
        textbox(s, x + 0.26, y + 0.64, cw - 0.52, 1.12, [P(body, size=11.0, color=GRAY, line_spacing=1.3)])
        textbox(s, x + 0.26, y + 1.56, cw - 0.52, 0.26, [P(tag, size=9.4, color=BLUE, bold=True, line_spacing=1.0)])

    box(s, MARGIN, 6.10, CONTENT_W, 0.55, BLUE_LIGHT, radius=0.1)
    textbox(
        s,
        MARGIN,
        6.10,
        CONTENT_W,
        0.55,
        [
            P(
                "预期贡献：为开放式面试回答提供一套可解释、可复现、可扩展的自动评测方案。",
                size=12.5,
                color=NAVY,
                bold=True,
                align=PP_ALIGN.CENTER,
                line_spacing=1.0,
            )
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )


# --------------------------------------------------------------------------- #
# 14 预期目标
# --------------------------------------------------------------------------- #
def _set_cell(cell, text, size, color, bold=False, align=PP_ALIGN.LEFT):
    cell.margin_left = Inches(0.14)
    cell.margin_right = Inches(0.10)
    cell.margin_top = Inches(0.03)
    cell.margin_bottom = Inches(0.03)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf = cell.text_frame
    tf.clear()
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = 1.0
    spec = R(text, size=size, color=color, bold=bold)
    run = p.add_run()
    run.text = text
    _set_font(run, spec)


def _no_style_table(table):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    for el in tbl_pr.findall(qn("a:tableStyleId")):
        tbl_pr.remove(el)
    sid = etree.SubElement(tbl_pr, qn("a:tableStyleId"))
    sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
    table.first_row = True
    table.horz_banding = False


def slide_goals():
    s = content_slide(
        "04 / 预期目标与验证方案",
        "预期目标",
        "形成“方法 + 系统 + 实验”三类可验证成果，并在一致性、稳定性与可解释性上达到预期指标。",
        14,
        "预期目标包括方法、系统、实验和论文四类成果。在指标上，希望要素抽取 F1 达到 0.85 以上，"
        "评分与专家一致性达到 0.80 以上，重复评测一致性达到 0.90 以上，并相比纯 LLM 基线降低评分误差。"
        "所有指标都是预期目标，会在实验中根据数据情况调整。",
    )
    # 左：成果目标
    card(s, MARGIN, 1.82, 5.55, 4.25)
    card_title(s, MARGIN + 0.26, 2.00, "成果目标", accent=BLUE, size=15.0, width=4.6)
    goals = [
        "方法成果：形成 STAR 要素提取 + 规则引擎 + 融合评测方法及规则库",
        "系统成果：完成 STAR 评测模块集成，支持证据查看与报告导出",
        "实验成果：构建带标注的行为面试回答数据集，完成对比与消融实验",
        "论文成果：完成毕业设计论文，整理可复用的实验数据与结论",
    ]
    textbox(
        s,
        MARGIN + 0.30,
        2.55,
        4.95,
        3.3,
        [P(g, size=11.0, color=GRAY, bullet=True, space_after=11, line_spacing=1.28) for g in goals],
    )

    # 右：指标表
    table_x, table_y = 6.55, 1.82
    rows = [
        ("评价指标", "预期目标"),
        ("STAR 要素抽取 F1", "≥ 0.85"),
        ("评分–专家一致性（Spearman）", "≥ 0.80"),
        ("重复评测一致性", "≥ 0.90"),
        ("评分误差 MAE（相对纯 LLM）", "降低 ≥ 10%"),
        ("单题评测时延", "≤ 5 s（不含排队）"),
    ]
    tbl_shape = s.shapes.add_table(len(rows), 2, Inches(table_x), Inches(table_y), Inches(6.03), Inches(3.3))
    table = tbl_shape.table
    _no_style_table(table)
    table.columns[0].width = Inches(3.85)
    table.columns[1].width = Inches(2.18)
    for r_idx, row in enumerate(rows):
        table.rows[r_idx].height = Inches(0.5 if r_idx == 0 else 0.56)
        fill = NAVY if r_idx == 0 else (WHITE if r_idx % 2 == 1 else RGBColor.from_string("F3F7FB"))
        for c_idx, value in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = fill
            if r_idx == 0:
                _set_cell(cell, value, 10.5, WHITE, bold=True, align=PP_ALIGN.CENTER if c_idx == 1 else PP_ALIGN.LEFT)
            else:
                _set_cell(
                    cell,
                    value,
                    10.5,
                    GRAY if c_idx == 0 else NAVY,
                    bold=(c_idx == 1),
                    align=PP_ALIGN.CENTER if c_idx == 1 else PP_ALIGN.LEFT,
                )

    textbox(
        s,
        6.55,
        5.20,
        5.9,
        0.3,
        [P("注：以上为预期目标，将根据数据规模与标注质量在实验中调整。", size=9.0, color=GRAY_LIGHT, line_spacing=1.0)],
    )

    box(s, MARGIN, 6.22, CONTENT_W, 0.48, BLUE_LIGHT, radius=0.1)
    textbox(
        s,
        MARGIN,
        6.22,
        CONTENT_W,
        0.48,
        [
            P(
                "最终交付：可运行系统 + STAR 评测模块 + 标注数据集 + 实验报告 + 毕业论文",
                size=11.8,
                color=NAVY,
                bold=True,
                align=PP_ALIGN.CENTER,
                line_spacing=1.0,
            )
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )


# --------------------------------------------------------------------------- #
# 15 实验验证方案
# --------------------------------------------------------------------------- #
def slide_experiment():
    s = content_slide(
        "04 / 预期目标与验证方案",
        "实验验证方案",
        "用“对比 + 消融 + 一致性 + 案例”四类实验，验证方法的有效性、稳定性与可解释性。",
        15,
        "实验分四类：构建带标注的数据集；与纯 LLM、纯规则两个基线对比；从抽取质量、评分一致性、稳定性和时延等指标评价；"
        "再做消融和参数实验，分析各模块的贡献。另外通过典型案例和评审问卷评估可解释性。",
    )
    cards = [
        ("数据集构建", "收集 / 构造行为面试回答并脱敏；人工标注 S/T/A/R 与 0–100 分；双人标注并检验一致性。"),
        ("对比基线", "纯 LLM 评分；纯规则评分；规则 + LLM 融合（本文方法）。"),
        ("评价指标", "要素抽取 P / R / F1；评分 Spearman / Kendall / MAE；重复评测稳定性；时延。"),
        ("消融与参数", "去掉要素提取、去掉规则引擎、改变 α 权重；比较不同题型与回答长度下的表现。"),
    ]
    cw, gap, ch = 2.85, 0.143, 2.30
    for i, (title, body) in enumerate(cards):
        x = MARGIN + i * (cw + gap)
        card(s, x, 1.82, cw, ch)
        textbox(s, x + 0.20, 2.00, cw - 0.4, 0.38, [P(title, size=13.2, color=NAVY, bold=True, line_spacing=1.0)])
        textbox(s, x + 0.20, 2.42, cw - 0.4, 1.55, [P(body, size=10.1, color=GRAY, line_spacing=1.3)])

    textbox(s, MARGIN, 4.30, 5.0, 0.28, [P("实验流程", size=11.5, color=BLUE, bold=True, line_spacing=1.0)])
    flow = ["数据构建", "人工标注", "系统评测", "统计对比", "案例分析"]
    bw, bgap = 2.19, 0.22
    for i, label in enumerate(flow):
        x = MARGIN + i * (bw + bgap)
        box(s, x, 4.62, bw, 0.74, BG_LIGHT, radius=0.1)
        textbox(s, x, 4.62, bw, 0.74, [P(label, size=11.3, color=NAVY, bold=True, align=PP_ALIGN.CENTER, line_spacing=1.0)], anchor=MSO_ANCHOR.MIDDLE)
        if i < 4:
            arrow_right(s, x + bw + 0.02, 4.88, w=0.18, h=0.22)

    box(s, MARGIN, 5.64, CONTENT_W, 0.95, AMBER_LIGHT, radius=0.07)
    box(s, MARGIN + 0.30, 5.82, 0.06, 0.58, AMBER, kind=MSO_SHAPE.RECTANGLE)
    textbox(
        s,
        MARGIN + 0.50,
        5.76,
        CONTENT_W - 0.9,
        0.7,
        [
            P(
                runs=[
                    R("可解释性评估　", size=10.8, color=AMBER, bold=True),
                    R(
                        "结合典型案例展示要素与规则证据；邀请评审对评分依据的有用性、可理解性进行 Likert 评分，作为辅助评价指标。",
                        size=10.8,
                        color=NAVY,
                    ),
                ],
                line_spacing=1.28,
            )
        ],
    )


# --------------------------------------------------------------------------- #
# 16 实施方案与进度
# --------------------------------------------------------------------------- #
def slide_schedule():
    s = content_slide(
        "05 / 实施方案与进度安排",
        "实施方案与进度安排",
        "采用分阶段开发路线，按“调研设计—方法实现—系统集成—实验验证—论文撰写”推进。",
        16,
        "实施上采用分阶段开发，先调研与设计，再实现要素提取和规则引擎，随后完成系统集成和实验，最后撰写论文。"
        "时间从 2026 年 12 月到 2027 年 5 月，关键节点包括开题、中期检查、论文定稿和答辩。",
    )
    # 左侧实施思路
    card(s, MARGIN, 1.82, 3.85, 4.30)
    card_title(s, MARGIN + 0.26, 2.00, "实施思路", accent=BLUE, size=14.5, width=3.2)
    ideas = [
        "技术路线：文献调研 → 方法与规则设计 → 模块实现 → 系统集成 → 实验评估 → 论文撰写",
        "开发方式：Spring Boot + Spring AI 自研实现，按模块迭代",
        "阶段产出：规则库、要素抽取原型、系统版本、实验报告",
        "风险控制：先小样本验证，再迭代扩展",
    ]
    textbox(
        s,
        MARGIN + 0.28,
        2.58,
        3.30,
        2.35,
        [P(t, size=10.3, color=GRAY, bullet=True, space_after=8, line_spacing=1.22) for t in ideas],
    )
    hline(s, MARGIN + 0.28, 4.78, 3.28)
    textbox(s, MARGIN + 0.28, 4.90, 3.3, 0.26, [P("里程碑", size=10.2, color=BLUE, bold=True, line_spacing=1.0)])
    textbox(
        s,
        MARGIN + 0.28,
        5.18,
        3.3,
        0.95,
        [
            P("2026.12　开题答辩", size=9.5, color=GRAY, line_spacing=1.3),
            P("2027.03　中期检查", size=9.5, color=GRAY, line_spacing=1.3),
            P("2027.05　论文答辩", size=9.5, color=GRAY, line_spacing=1.3),
        ],
    )

    # 右侧甘特图
    label_x, label_w = 4.95, 2.0
    chart_x = label_x + label_w
    month_w = (12.58 - chart_x) / 6
    header_y, header_h = 1.82, 0.36
    row_y0, row_h = 2.18, 0.54
    box(s, label_x, header_y, 12.58 - label_x, header_h, BLUE_LIGHT, radius=0.05)
    textbox(s, label_x + 0.12, header_y, 1.8, header_h, [P("阶段 / 时间", size=9.0, color=NAVY, bold=True, line_spacing=1.0)], anchor=MSO_ANCHOR.MIDDLE)
    months = ["2026.12", "2027.01", "2027.02", "2027.03", "2027.04", "2027.05"]
    for i, m in enumerate(months):
        textbox(
            s,
            chart_x + i * month_w,
            header_y,
            month_w,
            header_h,
            [P(m, size=8.6, color=NAVY, bold=True, align=PP_ALIGN.CENTER, line_spacing=1.0)],
            anchor=MSO_ANCHOR.MIDDLE,
        )

    tasks = [
        ("文献调研与开题", 0, 1, BLUE),
        ("需求分析与总体设计", 0, 2, BLUE),
        ("要素提取与规则引擎", 1, 2, TEAL),
        ("系统集成与实现", 2, 2, TEAL),
        ("实验评估与分析", 3, 2, AMBER),
        ("论文撰写与答辩准备", 4, 2, AMBER),
    ]
    chart_bottom = row_y0 + len(tasks) * row_h
    # 行背景
    for i in range(len(tasks)):
        y = row_y0 + i * row_h
        if i % 2 == 0:
            box(s, chart_x, y, 12.58 - chart_x, row_h, RGBColor.from_string("F7F9FC"), kind=MSO_SHAPE.RECTANGLE)
        hline(s, label_x, y + row_h - 0.01, 12.58 - label_x, color=RGBColor.from_string("E6EDF5"), thick=0.008)
    # 月分隔线
    for i in range(1, 6):
        x = chart_x + i * month_w
        box(s, x, header_y + header_h, 0.007, chart_bottom - header_y - header_h, RGBColor.from_string("E6EDF5"), kind=MSO_SHAPE.RECTANGLE)

    for i, (label, start, length, color) in enumerate(tasks):
        y = row_y0 + i * row_h
        textbox(s, label_x + 0.12, y, label_w - 0.16, row_h, [P(label, size=9.5, color=GRAY, line_spacing=1.0)], anchor=MSO_ANCHOR.MIDDLE)
        bar_x = chart_x + start * month_w + 0.06
        bar_w = length * month_w - 0.12
        box(s, bar_x, y + 0.14, bar_w, 0.26, color, radius=0.5)

    # 里程碑
    textbox(s, label_x, 5.56, 1.0, 0.28, [P("里程碑", size=10.0, color=BLUE, bold=True, line_spacing=1.0)])
    milestones = [
        (5.70, "◆ 开题答辩　2026.12", BLUE),
        (8.00, "◆ 中期检查　2027.03", TEAL),
        (10.30, "◆ 论文答辩　2027.05", AMBER),
    ]
    for x, text, color in milestones:
        textbox(s, x, 5.54, 2.3, 0.32, [P(text, size=9.3, color=color, line_spacing=1.0)])
    textbox(s, label_x, 6.12, 7.0, 0.28, [P("注：进度为拟定安排，具体时间以学校通知为准。", size=9.0, color=GRAY_LIGHT, line_spacing=1.0)])


# --------------------------------------------------------------------------- #
# 17 参考文献
# --------------------------------------------------------------------------- #
def slide_references():
    s = content_slide(
        "REFERENCES",
        "参考文献",
        "与选题直接相关的代表性工作（节选），完整文献将在论文中列出。",
        17,
        "这一页列出与选题直接相关的几篇代表性工作，完整参考文献将在论文中给出。",
    )
    refs = [
        "Zheng L, Chiang W-L, Sheng Y, et al. Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena[C]//Advances in Neural Information Processing Systems (NeurIPS). 2023.",
        "Kappaz K, Alavo R, Calderon S, et al. CALIBER: Calibrated Assessment via LLM for Interview Behavioral Evaluation and Rating[C]//Proceedings of EMNLP 2026: System Demonstrations. 2026: 466–475.",
        "Wen Z, Cao J, Chan K, et al. PolyInterview: An LLM-based Platform for Immersive Mock Interview Practice with Comprehensive Multimodal Assessment[EB/OL]. arXiv:2607.10310, 2026.",
        "Lewis P, Perez E, Piktus A, et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks[C]//Advances in Neural Information Processing Systems (NeurIPS). 2020.",
        "Wei J, Wang X, Schuurmans D, et al. Chain-of-Thought Prompting Elicits Reasoning in Large Language Models[C]//Advances in Neural Information Processing Systems (NeurIPS). 2022.",
    ]
    y0, rh = 1.82, 0.84
    for i, ref in enumerate(refs):
        y = y0 + i * rh
        textbox(s, MARGIN + 0.02, y, 0.5, rh, [P(f"[{i + 1}]", size=12.5, color=BLUE, bold=True, line_spacing=1.0)], anchor=MSO_ANCHOR.MIDDLE)
        textbox(
            s,
            1.30,
            y,
            11.2,
            rh,
            [P(ref, size=10.5, color=NAVY, latin=FONT_SERIF, line_spacing=1.18)],
            anchor=MSO_ANCHOR.MIDDLE,
        )
        hline(s, MARGIN, y + rh - 0.02, CONTENT_W, color=RGBColor.from_string("E9EFF6"), thick=0.008)


# --------------------------------------------------------------------------- #
# 18 结束页
# --------------------------------------------------------------------------- #
def slide_end():
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = NAVY_DEEP
    box(s, 0.9, 2.10, 0.62, 0.045, RGBColor.from_string("58C7B6"), kind=MSO_SHAPE.RECTANGLE)
    textbox(s, 0.9, 1.68, 8.0, 0.32, [P("THANK YOU", size=11, color=RGBColor.from_string("7FA8C9"), bold=True, line_spacing=1.0)])
    textbox(s, 0.9, 2.35, 8.4, 0.9, [P("感谢聆听 · 敬请批评指正", size=34, color=WHITE, bold=True, line_spacing=1.0)])
    textbox(
        s,
        0.9,
        3.42,
        8.4,
        0.55,
        [P("基于 STAR 规则引擎与 LLM 要素提取的模拟面试评测系统设计与实现", size=13, color=RGBColor.from_string("A9C2DB"), line_spacing=1.2)],
    )
    hline(s, 0.9, 4.36, 7.0, color=RGBColor.from_string("294967"))
    textbox(
        s,
        0.9,
        4.58,
        8.0,
        0.4,
        [P("答辩人：XXX　｜　指导教师：XXX　｜　2026 年 12 月", size=11.5, color=RGBColor.from_string("C5D6E8"), line_spacing=1.0)],
    )
    # 四个小 STAR 方块
    letters = [
        ("S", RGBColor.from_string("6FD3C4")),
        ("T", RGBColor.from_string("7FB3FF")),
        ("A", RGBColor.from_string("FFC857")),
        ("R", RGBColor.from_string("C4B5FD")),
    ]
    for i, (letter, accent) in enumerate(letters):
        x = 9.0 + i * 0.84
        box(s, x, 5.20, 0.72, 0.72, RGBColor.from_string("143550"), line=RGBColor.from_string("2B4F70"), radius=0.1)
        textbox(
            s,
            x,
            5.20,
            0.72,
            0.72,
            [P(letter, size=21, color=accent, bold=True, align=PP_ALIGN.CENTER, line_spacing=1.0)],
            anchor=MSO_ANCHOR.MIDDLE,
        )
    add_notes(s, "我的汇报到此结束，感谢各位老师的聆听，请各位老师批评指正。")


# --------------------------------------------------------------------------- #
# 组装
# --------------------------------------------------------------------------- #
def build():
    slide_cover()
    slide_toc()
    slide_background()
    slide_approach()
    slide_significance()
    slide_related_work()
    slide_foundation()
    slide_contents_overview()
    slide_extraction()
    slide_rule_engine()
    slide_fusion()
    slide_system()
    slide_innovation()
    slide_goals()
    slide_experiment()
    slide_schedule()
    slide_references()
    slide_end()

    prs.core_properties.title = "基于 STAR 规则引擎与 LLM 要素提取的模拟面试评测系统设计与实现——开题报告"
    prs.core_properties.author = "XXX"
    prs.core_properties.subject = "本科毕业设计（论文）开题报告"
    prs.core_properties.comments = "由 python-pptx 生成，文本与图形均可编辑。"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prs.save(OUT_FILE)
    print(f"slides={len(prs.slides)} saved={OUT_FILE}")


if __name__ == "__main__":
    build()
