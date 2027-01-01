#!/usr/bin/env python3
"""Generate the repository's SVG figures (rounded cards with a colored accent bar).

Run from the repository root:  python3 assets/make_figures.py
Writes a dark and a light version of each figure: assets/<name>-dark.svg and
assets/<name>-light.svg for axes, timeline, train_pipeline and runtime. The
Markdown pages pick one with <picture> and prefers-color-scheme. Edit the data
inside each figure function and re-run.
"""
import os

OUT = os.path.dirname(os.path.abspath(__file__))

THEMES = {
    "dark": dict(BG="#111318", CARD="#1a1d23", CHIP="#22262d", BORDER="#2e333b", DASH="#4a505a", SEP="#30363d",
                 TEXT="#e6edf3", MUTED="#8b949e", LINE="#6e7681", ORANGE="#f0883e", BLUE="#4493f8",
                 GREEN="#3fb950", CYAN="#39c5cf", PURPLE="#a371f7", GRAY="#6e7681", YELLOW="#d29922", SHADOW=False),
    "light": dict(BG="#f6f8fa", CARD="#ffffff", CHIP="#f6f8fa", BORDER="#d0d7de", DASH="#8c959f", SEP="#d0d7de",
                  TEXT="#1f2328", MUTED="#59636e", LINE="#8c959f", ORANGE="#bc4c00", BLUE="#0969da",
                  GREEN="#1a7f37", CYAN="#0a7e8c", PURPLE="#8250df", GRAY="#8c959f", YELLOW="#9a6700", SHADOW=True),
}
THEME = "dark"


def use(theme):
    """Switch the module-level palette; figure functions read it when they run."""
    global THEME
    THEME = theme
    globals().update(THEMES[theme])


use("dark")

MONO = "SFMono-Regular, 'JetBrains Mono', Menlo, Consolas, 'Liberation Mono', monospace"
SANS = ("-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, 'PingFang SC', 'Hiragino Sans GB', "
        "'Microsoft YaHei', 'Noto Sans CJK SC', 'Source Han Sans SC', 'WenQuanYi Zen Hei', sans-serif")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text_width(s, size, mono=False):
    if mono:
        return len(s) * 0.6 * size
    w = 0.0
    for ch in s:
        if ord(ch) > 0x2E80:
            w += size
        elif ch in "il.,:;|!'()[] ":
            w += 0.3 * size
        elif ch.isupper() or ch.isdigit():
            w += 0.64 * size
        else:
            w += 0.54 * size
    return w


def wrap(s, max_w, size):
    """Break at spaces, or between CJK characters; Latin words and numbers stay whole."""
    import re
    tokens = re.findall(r"[A-Za-z0-9.+%/×→–\-_]+|\s+|.", s)
    lines, cur = [], ""
    for t in tokens:
        trial = cur + t
        if text_width(trial.strip(), size) <= max_w or not cur.strip():
            cur = trial
        else:
            lines.append(cur.strip())
            cur = t.lstrip()
    if cur.strip():
        lines.append(cur.strip())
    return lines


class Fig:
    def __init__(self, w, h, label):
        self.w, self.h, self.label = w, h, label
        self.body, self.defs, self.n = [], [], 0

    def uid(self):
        self.n += 1
        return f"c{self.n}"

    def text(self, x, y, s, size=12, color=None, weight=400, mono=False, anchor="start"):
        color = color or MUTED
        fam = MONO if mono else SANS
        self.body.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}">{esc(s)}</text>'
        )

    def card(self, x, y, w, h, accent, key=None, name=None, details=(), dashed=False, fill=None, center=False):
        """A rounded card: optional mono key, bold name, muted detail lines (auto-wrapped)."""
        cid = self.uid()
        fill = fill or CARD
        shadow = ' filter="url(#sh)"' if SHADOW and not dashed else ""
        dash = f' stroke-dasharray="5 4"' if dashed else ""
        stroke = DASH if dashed else BORDER
        self.defs.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/></clipPath>')
        self.body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}"{dash}{shadow}/>')
        if accent and not dashed:
            self.body.append(f'<rect x="{x}" y="{y}" width="4" height="{h}" fill="{accent}" clip-path="url(#{cid})"/>')
        pad = 18
        cx = x + w / 2 if center else x + pad
        anchor = "middle" if center else "start"
        lines = []
        if key:
            lines.append(("key", key))
        if name:
            lines.append(("name", name))
        for d in details:
            for ln in wrap(d, w - 2 * pad, 12):
                lines.append(("detail", ln))
        heights = {"key": 20, "name": 20, "detail": 17}
        total = sum(heights[k] for k, _ in lines)
        ty = y + (h - total) / 2 + 14
        for kind, s in lines:
            if kind == "key":
                self.text(cx, ty, s, 14, TEXT, 700, mono=True, anchor=anchor)
            elif kind == "name":
                self.text(cx, ty, s, 14, TEXT, 600, anchor=anchor)
            else:
                self.text(cx, ty, s, 12, MUTED, 400, anchor=anchor)
            ty += heights[kind]

    def pill(self, x, y, w, h, s, color=None, stroke=None):
        color, stroke = color or TEXT, stroke or BORDER
        self.body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{CARD}" stroke="{stroke}"/>')
        self.text(x + w / 2, y + h / 2 + 4.5, s, 13, color, 600, anchor="middle")

    def arrow(self, pts, label=None, lx=None, ly=None, color=None, dashed=False, lcolor=None, lweight=400, anchor="start", label2=None):
        color = color or LINE
        d = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in pts)
        mk = "ah_o" if color == ORANGE else "ah"
        dash = ' stroke-dasharray="5 4"' if dashed else ""
        self.body.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.4"{dash} marker-end="url(#{mk})"/>')
        if label:
            self.text(lx, ly, label, 12, lcolor or MUTED, lweight, anchor=anchor)
        if label2:
            self.text(lx, ly + 16, label2, 12, lcolor or MUTED, 400, anchor=anchor)

    def separator(self, y, label):
        self.body.append(f'<line x1="30" y1="{y}" x2="{self.w-30}" y2="{y}" stroke="{SEP}" stroke-dasharray="3 4"/>')
        self.text(self.w - 30, y - 8, label, 12, MUTED, anchor="end")

    def band(self, x, y, s):
        self.text(x, y, s, 12, MUTED, 500, mono=True)

    def save(self, name):
        markers = (
            '<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{MUTED}"/></marker>'
            '<marker id="ah_o" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{ORANGE}"/></marker>'
        )
        if SHADOW:
            markers += ('<filter id="sh" x="-5%" y="-10%" width="110%" height="130%">'
                        '<feDropShadow dx="0" dy="1" stdDeviation="1.6" flood-color="#1f2328" flood-opacity="0.08"/></filter>')
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
            f'role="img" aria-label="{esc(self.label)}">'
            f'<title>{esc(self.label)}</title><defs>{markers}{"".join(self.defs)}</defs>'
            f'<rect width="{self.w}" height="{self.h}" rx="14" fill="{BG}"/>' + "".join(self.body) + "</svg>\n"
        )
        name = name.replace(".svg", f"-{THEME}.svg")
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(svg)


def axes():
    f = Fig(1120, 500, "四个轴的关系:训练方法、RL 设计、效率、架构")
    W, H = 280, 118
    f.card(30, 40, W, H, BLUE, "train", "训练方法",
           ["五类监督来源,老师调用在减少", "持续预训练目前只多 1.5–3 点"])
    f.card(420, 40, W, H, GREEN, "rl", "RL 设计",
           ["多轮对话,组内相对优势", "算力 5 万 → 3k–11k GPU 小时"])
    f.card(810, 40, W, H, CYAN, "deploy", "效率",
           ["训练过的 RUA 每步 58 ms–1 秒", "前沿模型每次调用 5–45 秒"])
    f.card(420, 262, W, H, PURPLE, "arch", "架构",
           ["动作形式,harness 里的几何", "快环路放在模型下面"])
    # main flow
    f.arrow([(310, 99), (418, 99)], "热启动", 364, 91, anchor="middle")
    f.arrow([(700, 99), (808, 99)], "思考额度", 754, 91, anchor="middle")
    # feedback from architecture (orange, dashed)
    f.arrow([(560, 262), (560, 160)], "接口决定 RL 能否起步", 572, 205,
            color=ORANGE, dashed=True, lcolor=ORANGE, lweight=600, label2="代码 19.0%,位姿 1.6%")
    f.arrow([(420, 321), (170, 321), (170, 160)], "几何交给 harness", 185, 290,
            color=ORANGE, dashed=True, lcolor=ORANGE, lweight=600, label2="→ 示教可用仿真真值生成")
    f.arrow([(700, 321), (950, 321), (950, 160)], "思考与动作重叠", 935, 290, anchor="end",
            label2="→ 每回合少等")
    f.separator(418, "仍未解决")
    f.card(30, 436, 250, 50, YELLOW, None, "开放问题", [])
    f.arrow([(280, 461), (338, 461)])
    f.pill(340, 436, 750, 50, "留出任务  ·  真机  ·  时钟不暂停  ·  文本动作对比动作头")
    f.save("axes.svg")


def timeline():
    rows = [
        ("2022–2025", GRAY, "前史", "SayCan、Code as Policies、VoxPoser", "人写好技能和原语,LLM 选择或调用"),
        ("2026-03 → 08", GRAY, "铺垫", "CaP-X、ENPIRE、RoboDojo、Harness VLA", "代码策略系统评测;agent 调度 VLA"),
        ("2026-09", BLUE, "触发", "Show-Harness、Robo-Harness K1、Agent as Policy", "前沿模型零样本控制机械臂成为共识"),
        ("2026-10", BLUE, "冻结模型 + harness", "OpenRUA、Astranomy、COAP、CaPtain", "各基准 80–99%;首个系统的开源后训练"),
        ("2026-11", GREEN, "对照与后训练", "AMP1、JustRUA、X-Harness、PEAR", "控制变量的接口研究;纯仿真 RL 学会直接控制"),
        ("2026-12 · 上旬", CYAN, "提速与本地部署", "Fast-RUA、PyRUA-Coder、Lento、SPAR", "单步从十几秒降到 0.1–1 秒"),
        ("2026-12 · 下旬", PURPLE, "对照与降成本", "π1、PEAR-Go、Datum、RUA-R1、AsyncRUA", "RL 更便宜,冷启动有了解法,执行改成异步"),
    ]
    top, step, ch = 40, 88, 72
    h = top + len(rows) * step + 40
    f = Fig(1120, h, "RUA 的发展脉络,2022 到 2026 年")
    lx = 200
    f.body.append(f'<line x1="{lx}" y1="{top+ch/2}" x2="{lx}" y2="{top+(len(rows)-1)*step+ch/2}" stroke="{SEP}" stroke-width="2"/>')
    for i, (date, color, name, works, note) in enumerate(rows):
        y = top + i * step
        f.text(lx - 24, y + ch / 2 + 5, date, 13, TEXT if i >= 2 else MUTED, 600, mono=True, anchor="end")
        f.body.append(f'<circle cx="{lx}" cy="{y+ch/2}" r="6" fill="{BG}" stroke="{color}" stroke-width="2.5"/>')
        f.card(lx + 28, y, 540, ch, color, None, name, [works, note])
        if i == 1:
            # GPT-6 Astra release marker between groundwork and trigger
            my = y + ch + (step - ch) / 2
            f.body.append(f'<line x1="{lx-14}" y1="{my}" x2="{lx}" y2="{my}" stroke="{ORANGE}"/>')
            f.body.append(f'<rect x="{lx-186}" y="{my-11}" width="172" height="22" rx="11" fill="{BG}" stroke="{ORANGE}"/>')
            f.text(lx - 100, my + 4.5, "09-03 · GPT-6 Astra", 12, ORANGE, 700, mono=True, anchor="middle")
    # parallel track
    px, pw = 800, 290
    y0 = top + 3 * step
    f.band(px, y0 - 12, "同期 · 2026-10 → 12")
    f.card(px, y0, pw, 150, YELLOW, None, "产品化", ["Gemini 4 Argon for Robotics", "Antigravity 插件、Robocurve 真机榜"], dashed=True)
    f.card(px, y0 + 172, pw, 150, YELLOW, None, "竞赛", ["BEHAVIOR 2026 和 PhyRC 2027 的冠军", "都是冻结模型加离线改程序"], dashed=True)
    f.save("timeline.svg")


def train_pipeline():
    f = Fig(1120, 560, "开源 RUA 怎么训:底座、监督来源、SFT 与 RL")
    f.card(30, 40, 230, 104, None, "cpt", "持续预训练", ["可选 · SPAR、η0、MidRobo"], dashed=True)
    f.card(30, 220, 230, 104, BLUE, "base", "通用 VLM", ["Qwen,2B–27B"])
    f.arrow([(145, 220), (145, 146)], "可选", 155, 188)
    # supervision panel
    f.card(330, 30, 330, 440, GREEN, None, None, [])
    f.text(348, 76, "监督来源", 14, TEXT, 600)
    chips = [
        ("蒸馏老师", "Fast-RUA、AuroRUA、Guava、Second Nature"),
        ("仿真特权脚本", "Datum、PodeRUA"),
        ("agent 合成的环境", "RoMA、PRIME"),
        ("真机数据", "SPAR"),
        ("失败恢复数据", "PodeRUA、Datum、Lento"),
    ]
    for i, (n, w) in enumerate(chips):
        cy = 96 + i * 72
        f.body.append(f'<rect x="348" y="{cy}" width="294" height="60" rx="8" fill="{CHIP}" stroke="{BORDER}"/>')
        f.text(364, cy + 25, n, 13, TEXT, 600)
        f.text(364, cy + 44, w, 12, MUTED)
    f.arrow([(260, 92), (328, 92)])
    f.arrow([(260, 272), (328, 272)])
    # sft / rl / out
    f.card(740, 80, 170, 96, CYAN, "sft", "SFT", ["用其中一类来源"])
    f.card(740, 300, 170, 104, GREEN, "rl", "RL", ["组内相对优势"])
    f.card(960, 190, 140, 104, PURPLE, "rua", "训练好的 RUA", [])
    f.arrow([(662, 128), (738, 128)])
    f.arrow([(825, 176), (825, 298)], "热启动", 835, 244)
    f.arrow([(910, 128), (1030, 128), (1030, 188)])
    f.arrow([(910, 352), (1030, 352), (1030, 296)])
    # pure RL bypass
    f.arrow([(145, 324), (145, 515), (825, 515), (825, 406)], "纯 RL + 课程", 330, 505,
            color=ORANGE, dashed=True, lcolor=ORANGE, lweight=600)
    f.text(450, 505, "PEAR、Neso、RUA-R1、PRIME", 12, MUTED)
    f.save("train_pipeline.svg")


def runtime():
    f = Fig(1120, 560, "RUA 怎么运行:慢的 agent 环路、下面的快环路,以及离线路径")
    f.band(30, 30, "agent 环路 · 每次调用 0.1–45 秒")
    f.card(30, 44, 300, 104, BLUE, "agent", "RUA", ["前沿模型或训练过的模型"])
    f.card(460, 44, 300, 104, CYAN, "harness", "Harness", ["工具、原语、回执"])
    f.arrow([(330, 80), (458, 80)], "位姿 · 工具调用 · 代码", 394, 72, anchor="middle")
    f.arrow([(460, 118), (332, 118)], "回执 · 新图像", 396, 136, anchor="middle")
    f.band(460, 232, "快环路 · 20 Hz – 1 kHz")
    f.card(460, 246, 300, 104, GREEN, "control", "控制器、VLA 或策略", ["ForceHarness 的力控跑在 1 kHz"])
    f.card(840, 246, 250, 104, PURPLE, "monitor", "监视器或判官", ["2–35 Hz · LiveRUA、OmniRUA"])
    f.arrow([(700, 148), (700, 244)], "指令", 712, 176)
    f.arrow([(840, 298), (762, 298)], "刹停", 801, 290, anchor="middle")
    f.arrow([(965, 246), (965, 196), (240, 196), (240, 150)], "唤醒 agent", 450, 188,
            color=ORANGE, dashed=True, lcolor=ORANGE, lweight=600, anchor="middle")
    f.separator(400, "agent 移出环路")
    f.card(30, 420, 300, 110, None, "offline", "离线程序或蒸馏策略", ["TSAF、Cléo、COAP、SEEK"], dashed=True)
    f.arrow([(110, 148), (110, 418)], "离线写程序", 122, 268, label2="或训策略")
    f.arrow([(330, 475), (610, 475), (610, 352)], "测试时运行", 470, 467, anchor="middle")
    f.pill(680, 450, 410, 50, "真机动态任务:离线 75 / 65 / 45%,在环 0%", color=TEXT)
    f.save("runtime.svg")


if __name__ == "__main__":
    for theme in THEMES:
        use(theme)
        axes()
        timeline()
        train_pipeline()
        runtime()
    print("wrote", ", ".join(f"{n}-{t}.svg" for n in ("axes", "timeline", "train_pipeline", "runtime") for t in THEMES))
