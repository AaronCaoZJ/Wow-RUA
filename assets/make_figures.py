#!/usr/bin/env python3
"""Generate the repository's SVG figures (dark cards with a colored accent bar).

Run from the repository root:  python3 assets/make_figures.py
Writes assets/axes.svg, assets/timeline.svg, assets/train_pipeline.svg and
assets/runtime.svg. Edit the data inside each figure function and re-run.
"""
import os

OUT = os.path.dirname(os.path.abspath(__file__))

BG = "#111318"
CARD = "#1a1d23"
CHIP = "#22262d"
BORDER = "#2e333b"
DASH = "#4a505a"
TEXT = "#e6edf3"
MUTED = "#8b949e"
LINE = "#6e7681"
ORANGE = "#f0883e"
BLUE, GREEN, CYAN, PURPLE, GRAY, YELLOW = "#4493f8", "#3fb950", "#39c5cf", "#a371f7", "#6e7681", "#d29922"

MONO = "SFMono-Regular, 'JetBrains Mono', Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, 'PingFang SC', 'Noto Sans CJK SC', sans-serif"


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
    words, lines, cur = s.split(" "), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_width(trial, size) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


class Fig:
    def __init__(self, w, h, label):
        self.w, self.h, self.label = w, h, label
        self.body, self.defs, self.n = [], [], 0

    def uid(self):
        self.n += 1
        return f"c{self.n}"

    def text(self, x, y, s, size=12, color=MUTED, weight=400, mono=False, anchor="start"):
        fam = MONO if mono else SANS
        self.body.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}">{esc(s)}</text>'
        )

    def card(self, x, y, w, h, accent, key=None, name=None, details=(), dashed=False, fill=CARD, center=False):
        """A rounded card: optional mono key, bold name, muted detail lines (auto-wrapped)."""
        cid = self.uid()
        dash = f' stroke-dasharray="5 4"' if dashed else ""
        stroke = DASH if dashed else BORDER
        self.defs.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/></clipPath>')
        self.body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}"{dash}/>')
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

    def pill(self, x, y, w, h, s, color=TEXT, stroke=BORDER):
        self.body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{CARD}" stroke="{stroke}"/>')
        self.text(x + w / 2, y + h / 2 + 4.5, s, 13, color, 600, anchor="middle")

    def arrow(self, pts, label=None, lx=None, ly=None, color=LINE, dashed=False, lcolor=None, lweight=400, anchor="start", label2=None):
        d = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in pts)
        mk = "ah_o" if color == ORANGE else "ah"
        dash = ' stroke-dasharray="5 4"' if dashed else ""
        self.body.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.4"{dash} marker-end="url(#{mk})"/>')
        if label:
            self.text(lx, ly, label, 12, lcolor or MUTED, lweight, anchor=anchor)
        if label2:
            self.text(lx, ly + 16, label2, 12, lcolor or MUTED, 400, anchor=anchor)

    def separator(self, y, label):
        self.body.append(f'<line x1="30" y1="{y}" x2="{self.w-30}" y2="{y}" stroke="#30363d" stroke-dasharray="3 4"/>')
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
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
            f'role="img" aria-label="{esc(self.label)}">'
            f'<title>{esc(self.label)}</title><defs>{markers}{"".join(self.defs)}</defs>'
            f'<rect width="{self.w}" height="{self.h}" rx="14" fill="{BG}"/>' + "".join(self.body) + "</svg>\n"
        )
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(svg)


def axes():
    f = Fig(1120, 500, "How the four axes connect: training, RL design, efficiency and architecture")
    W, H = 280, 118
    f.card(30, 40, W, H, BLUE, "train", "Training methods",
           ["five sources, fewer teacher calls", "continued pretraining +1.5–3 points"])
    f.card(420, 40, W, H, GREEN, "rl", "RL design",
           ["multi-turn, group-relative advantage", "compute 50k → 3k–11k GPU hours"])
    f.card(810, 40, W, H, CYAN, "deploy", "Efficiency",
           ["trained RUAs 0.09–1 s per step", "frontier models 5–45 s per call"])
    f.card(420, 262, W, H, PURPLE, "arch", "Architecture",
           ["action form, harness geometry", "fast loops below the model"])
    # main flow
    f.arrow([(310, 99), (418, 99)], "warm start", 364, 91, anchor="middle")
    f.arrow([(700, 99), (808, 99)], "thinking budget", 754, 91, anchor="middle")
    # feedback from architecture (orange, dashed)
    f.arrow([(560, 262), (560, 160)], "interface decides whether RL starts", 572, 205,
            color=ORANGE, dashed=True, lcolor=ORANGE, lweight=600, label2="code 19.0% vs poses 1.6%")
    f.arrow([(420, 321), (170, 321), (170, 160)], "geometry in the harness", 185, 290,
            color=ORANGE, dashed=True, lcolor=ORANGE, lweight=600, label2="→ demos from sim ground truth")
    f.arrow([(700, 321), (950, 321), (950, 160)], "overlap thinking and acting", 935, 290, anchor="end",
            label2="→ less waiting per episode")
    f.separator(418, "still open")
    f.card(30, 436, 250, 50, YELLOW, None, "Open problems", [])
    f.arrow([(280, 461), (338, 461)])
    f.pill(340, 436, 750, 50, "held-out tasks  ·  real robots  ·  clock keeps running  ·  text actions vs action heads")
    f.save("axes.svg")


def timeline():
    rows = [
        ("2022–2025", GRAY, "Prehistory", "SayCan, Code as Policies, VoxPoser", "humans write the skills, the LLM picks them"),
        ("2026-03 → 08", GRAY, "Groundwork", "CaP-X, ENPIRE, RoboDojo, Harness VLA", "code policies benchmarked; agents orchestrate VLAs"),
        ("2026-09", BLUE, "Trigger", "Show-Harness, Robo-Harness K1, Agent as Policy", "zero-shot arm control becomes consensus"),
        ("2026-10", BLUE, "Frozen model plus harness", "OpenRUA, Astranomy, COAP, CaPtain", "80–99% on benchmarks; first open post-training"),
        ("2026-11", GREEN, "Controlled studies and post-training", "AMP1, JustRUA, X-Harness, PEAR", "interfaces compared; simulation RL learns direct control"),
        ("2026-12 · early", CYAN, "Speed and local deployment", "Fast-RUA, PyRUA-Coder, Lento, SPAR", "a step drops from over ten seconds to 0.1–1 s"),
        ("2026-12 · late", PURPLE, "Comparison and cheaper training", "π1, PEAR-Go, Datum, RUA-R1, AsyncRUA", "cheaper RL, cold start solved, asynchronous execution"),
    ]
    top, step, ch = 40, 88, 72
    h = top + len(rows) * step + 40
    f = Fig(1120, h, "How Robot-Use Agents developed, 2022 to 2026")
    lx = 200
    f.body.append(f'<line x1="{lx}" y1="{top+ch/2}" x2="{lx}" y2="{top+(len(rows)-1)*step+ch/2}" stroke="#30363d" stroke-width="2"/>')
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
    f.band(px, y0 - 12, "in parallel · 2026-10 → 12")
    f.card(px, y0, pw, 150, YELLOW, None, "Products", ["Gemini 4 Argon for Robotics, Antigravity plugins, Robocurve real-robot board"], dashed=True)
    f.card(px, y0 + 172, pw, 150, YELLOW, None, "Competitions", ["BEHAVIOR 2026 and PhyRC 2027 won by frozen models that write programs offline"], dashed=True)
    f.save("timeline.svg")


def train_pipeline():
    f = Fig(1120, 560, "How open RUAs are trained: base model, supervision sources, SFT and RL")
    f.card(30, 40, 230, 104, None, "cpt", "Continued pretraining", ["optional · SPAR, η0, MidRobo"], dashed=True)
    f.card(30, 220, 230, 104, BLUE, "base", "General VLM", ["Qwen, 2B–27B"])
    f.arrow([(145, 220), (145, 146)], "optional", 155, 188)
    # supervision panel
    f.card(330, 30, 330, 440, GREEN, None, None, [])
    f.text(348, 76, "Supervision sources", 14, TEXT, 600)
    chips = [
        ("Teacher distillation", "Fast-RUA, AuroRUA, Guava, Second Nature"),
        ("Privileged simulation scripts", "Datum, PodeRUA"),
        ("Agent-synthesized environments", "RoMA, PRIME"),
        ("Real-robot data", "SPAR"),
        ("Failure-recovery data", "PodeRUA, Datum, Lento"),
    ]
    for i, (n, w) in enumerate(chips):
        cy = 96 + i * 72
        f.body.append(f'<rect x="348" y="{cy}" width="294" height="60" rx="8" fill="{CHIP}" stroke="{BORDER}"/>')
        f.text(364, cy + 25, n, 13, TEXT, 600)
        f.text(364, cy + 44, w, 12, MUTED)
    f.arrow([(260, 92), (328, 92)])
    f.arrow([(260, 272), (328, 272)])
    # sft / rl / out
    f.card(740, 80, 170, 96, CYAN, "sft", "SFT", ["on one of the sources"])
    f.card(740, 300, 170, 104, GREEN, "rl", "RL", ["group-relative", "advantage"])
    f.card(960, 190, 140, 104, PURPLE, "rua", "Trained RUA", [])
    f.arrow([(662, 128), (738, 128)])
    f.arrow([(825, 176), (825, 298)], "warm start", 835, 244)
    f.arrow([(910, 128), (1030, 128), (1030, 188)])
    f.arrow([(910, 352), (1030, 352), (1030, 296)])
    # pure RL bypass
    f.arrow([(145, 324), (145, 515), (825, 515), (825, 406)], "pure RL with curricula", 300, 505,
            color=ORANGE, dashed=True, lcolor=ORANGE, lweight=600)
    f.text(480, 505, "PEAR, Neso, RUA-R1, PRIME", 12, MUTED)
    f.save("train_pipeline.svg")


def runtime():
    f = Fig(1120, 560, "How an RUA runs: slow agent loop, fast loops below it, and the offline path")
    f.band(30, 30, "agent loop · 0.1–45 s per call")
    f.card(30, 44, 300, 104, BLUE, "agent", "RUA", ["frontier or trained model"])
    f.card(460, 44, 300, 104, CYAN, "harness", "Harness", ["tools, primitives, receipts"])
    f.arrow([(330, 80), (458, 80)], "pose · tool call · code", 394, 72, anchor="middle")
    f.arrow([(460, 118), (332, 118)], "receipt · new image", 396, 136, anchor="middle")
    f.band(460, 232, "fast loops · 20 Hz – 1 kHz")
    f.card(460, 246, 300, 104, GREEN, "control", "Controller, VLA or policy", ["ForceHarness runs force at 1 kHz"])
    f.card(840, 246, 250, 104, PURPLE, "monitor", "Monitor or judge", ["2–35 Hz · LiveRUA, OmniRUA"])
    f.arrow([(700, 148), (700, 244)], "commands", 712, 176)
    f.arrow([(840, 298), (762, 298)], "brake", 801, 290, anchor="middle")
    f.arrow([(965, 246), (965, 196), (240, 196), (240, 150)], "wake the agent", 450, 188,
            color=ORANGE, dashed=True, lcolor=ORANGE, lweight=600, anchor="middle")
    f.separator(400, "agent out of the loop")
    f.card(30, 420, 300, 110, None, "offline", "Program or distilled policy", ["TSAF, Cléo, COAP, SEEK"], dashed=True)
    f.arrow([(110, 148), (110, 418)], "writes or trains", 122, 268, label2="offline")
    f.arrow([(330, 475), (610, 475), (610, 352)], "runs at test time", 470, 467, anchor="middle")
    f.pill(680, 450, 410, 50, "real dynamic tasks: 75 / 65 / 45% offline vs 0% in the loop", color=TEXT)
    f.save("runtime.svg")


if __name__ == "__main__":
    axes()
    timeline()
    train_pipeline()
    runtime()
    print("wrote axes.svg, timeline.svg, train_pipeline.svg, runtime.svg")
