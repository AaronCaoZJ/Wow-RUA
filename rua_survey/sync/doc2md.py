#!/usr/bin/env python3
"""Convert the RUA survey Claude Doc export into rua_survey/RUA_Survey.md.

Input: the pages of a full `{"kind":"view"}` read of the survey's body node,
in the order they were read. Each page is either the JSON array a tool call
saved to disk, or a bare XML file. Pages can break inside a table or list;
the `<gap cap='true' from='...'/>` placeholders are filled from later pages
by block id, so every page must be given.

Usage:
    python3 doc2md.py --embeds embeds.json --date 2027-01-01 \
        -o ../RUA_Survey.md page1.json page2.xml page3.json

Rules:
- Headings keep the doc's levels (H1 title, H2 sections, H3 subsections,
  H4 core-work cards). The table of contents lists H2 and H3 only.
- Every heading and every block that an in-doc link points to gets an
  `<a name="b<clock>"></a>` anchor; in-doc links become `#b<clock>`.
- Dropdown chips become their label, date chips their value; mentions are
  dropped (the byline keeps only the as-of date).
- Embedded charts become tables from embeds.json (keyed by the embed's ref).
- The file ends with a sync note: date and online rev.
"""
import argparse
import html
import json
import re
import sys
import xml.etree.ElementTree as ET


def load_page(path):
    text = open(path, encoding="utf-8").read()
    if text.lstrip().startswith("["):
        for item in json.loads(text):
            t = item.get("text", "")
            if t.startswith("{"):
                data = json.loads(t)["data"]
                return data["xml"], data.get("rev")
        raise SystemExit(f"{path}: no data block found")
    return text, None


def parse(xml_text):
    root = ET.fromstring(xml_text)
    # Expand short ids ('.123') with the prefix of the last full id above them.
    prefix = None
    for el in root.iter():
        i = el.get("id")
        if not i:
            continue
        if i.startswith("."):
            el.set("id", prefix + i)
        else:
            prefix = i.rsplit(".", 1)[0]
    for el in root.iter("gap"):
        f = el.get("from")
        if f and f.startswith("."):
            el.set("from", prefix + f)
    return root


def parent_map(root):
    return {c: p for p in root.iter() for c in p}


def merge(pages):
    base = pages[0]
    rest = pages[1:]
    while True:
        pm = parent_map(base)
        caps = [g for g in base.iter("gap") if g.get("cap") == "true"]
        if not caps:
            break
        gap = caps[0]
        start = gap.get("from")
        found = None
        for page in rest:
            ppm = parent_map(page)
            for el in page.iter():
                if el.get("id") == start and el.tag != "gap":
                    found = (ppm[el], el)
                    break
            if found:
                break
        if not found:
            raise SystemExit(f"no page holds block {start}; give every page")
        src_parent, first = found
        kids = list(src_parent)
        chunk = kids[kids.index(first):]
        dst = pm[gap]
        at = list(dst).index(gap)
        dst.remove(gap)
        for k, el in enumerate(chunk):
            dst.insert(at + k, el)
    leftover = [g for g in base.iter("gap")]
    if leftover:
        raise SystemExit(f"{len(leftover)} gaps left after merge")
    return base


def anchor(block_id):
    return "b" + block_id.rsplit(".", 1)[1]


class Converter:
    def __init__(self, root, embeds):
        self.root = root
        self.embeds = embeds
        self.targets = set()
        for el in root.iter("link"):
            h = el.get("href", "")
            if h.startswith("#"):
                self.targets.add(h[1:])

    # ---- inline ----
    def esc(self, s):
        s = s.replace("\\", "\\\\").replace("*", "\\*")
        s = re.sub(r"<(?=[A-Za-z/!|])", "&lt;", s)
        return s

    def inline(self, el, in_table=False):
        out = []
        for node in el:
            out.append(self.inline_node(node, in_table))
        s = "".join(out)
        # Adjacent bold runs (an edit inside bold text splits it) would print as
        # "**a ****b**"; literal asterisks are escaped, so "****" only appears at
        # such a seam and can be dropped to join the runs.
        s = s.replace("****", "")
        if in_table:
            s = s.replace("|", "\\|")
        return s

    def inline_node(self, node, in_table):
        tag = node.tag
        if tag == "text":
            return self.run(node)
        if tag == "date":
            return node.get("value", "")
        if tag == "dropdown":
            return self.esc(node.text or "")
        if tag == "mention":
            return ""
        if tag in ("paragraph",):
            return self.inline(node, in_table)
        return self.run(node)

    def run(self, node):
        tag = node.tag
        inner = self.esc(node.text or "")
        for child in node:
            inner += self.run(child)
            inner += self.esc(child.tail or "")
        if tag == "bold":
            return f"**{inner}**" if inner.strip() else inner
        if tag == "code":
            raw = "".join(node.itertext())
            return f"`{raw}`"
        if tag == "link":
            href = node.get("href", "")
            if href.startswith("#"):
                href = "#" + anchor(href[1:])
            label = inner.replace("[", "\\[").replace("]", "\\]")
            return f"[{label}]({href})"
        return inner

    def para_text(self, p, in_table=False):
        s = self.inline(p, in_table).strip()
        s = re.sub(r"\s+·\s*$", "", s)
        if not in_table:
            s = re.sub(r"^(#+\s)", r"\\\1", s)
            s = re.sub(r"^(\d+)\.(\s)", r"\1\\.\2", s)
        return s

    def mark(self, el):
        i = el.get("id")
        return f'<a name="{anchor(i)}"></a>' if i in self.targets else ""

    # ---- blocks ----
    def blocks(self, parent):
        out = []
        for el in parent:
            out.extend(self.block(el))
        return out

    def block(self, el):
        tag = el.tag
        if tag == "paragraph":
            h = el.get("heading")
            text = self.inline(el).strip() if h else self.para_text(el)
            if h:
                return [f'<a name="{anchor(el.get("id"))}"></a>', "", "#" * int(h) + " " + text, ""]
            if not text:
                return []
            return [self.mark(el) + text, ""]
        if tag == "list":
            return self.list_lines(el, 0) + [""]
        if tag == "blockquote":
            lines = []
            for child in el:
                for ln in self.block(child):
                    lines.append("> " + ln if ln else ">")
            while lines and lines[-1] == ">":
                lines.pop()
            return lines + [""]
        if tag == "table":
            return self.table(el) + [""]
        if tag == "embed":
            return self.embed(el) + [""]
        return []

    def list_lines(self, lst, indent):
        lines = []
        ordered = lst.get("kind") == "ordered"
        for n, item in enumerate(lst.findall("listItem"), 1):
            marker = f"{n}. " if ordered else "- "
            pad = " " * indent
            sub = " " * (indent + len(marker))
            first = True
            for child in item:
                if child.tag == "paragraph":
                    text = self.mark(item) + self.para_text(child) if first else self.para_text(child)
                    lines.append((pad + marker if first else sub) + text)
                    first = False
                elif child.tag == "list":
                    if first:
                        lines.append(pad + marker.rstrip())
                        first = False
                    lines.extend(self.list_lines(child, indent + len(marker)))
                else:
                    for ln in self.block(child):
                        if ln:
                            lines.append(sub + ln)
        return lines

    def cell_text(self, cell):
        parts = []
        for child in cell:
            if child.tag == "paragraph":
                t = self.para_text(child, in_table=True)
                if t:
                    parts.append(t)
            elif child.tag == "list":
                for item in child.findall("listItem"):
                    for p in item.findall("paragraph"):
                        parts.append("• " + self.para_text(p, in_table=True))
        return "<br>".join(parts)

    def table(self, t):
        rows = t.findall("row")
        grid = [[self.cell_text(c) for c in r.findall("cell")] for r in rows]
        width = max(len(r) for r in grid)
        grid = [r + [""] * (width - len(r)) for r in grid]
        lines = []
        marks = "".join(self.mark(r) for r in rows)
        if marks:
            lines.append(marks)
        lines.append("| " + " | ".join(grid[0]) + " |")
        lines.append("|" + " --- |" * width)
        for r in grid[1:]:
            lines.append("| " + " | ".join(r) + " |")
        return lines

    def embed(self, el):
        ref = el.get("ref", "")
        spec = self.embeds.get(ref)
        cap = el.get("caption", "")
        if not spec:
            print(f"warning: no table for embed {ref}", file=sys.stderr)
            return [f"*(图表 {ref} 未转换)*", "", f"*{self.esc(cap)}*"] if cap else [f"*(图表 {ref} 未转换)*"]
        lines = [self.mark(el) + f"**{self.esc(spec['title'])}**", ""]
        lines.append("| " + " | ".join(spec["columns"]) + " |")
        lines.append("|" + " --- |" * len(spec["columns"]))
        for r in spec["rows"]:
            lines.append("| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |")
        if cap:
            lines += ["", f"*{self.esc(cap)}*"]
        return lines

    def toc(self):
        lines = ["**目录**", ""]
        for el in self.root.iter("paragraph"):
            h = el.get("heading")
            if h in ("2", "3"):
                title = "".join(el.itertext()).strip()
                indent = "" if h == "2" else "  "
                lines.append(f"{indent}- [{self.esc(title)}](#{anchor(el.get('id'))})")
        return lines + [""]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pages", nargs="+")
    ap.add_argument("--embeds", required=True)
    ap.add_argument("--date", required=True)
    ap.add_argument("-o", "--out", required=True)
    args = ap.parse_args()

    loaded = [load_page(p) for p in args.pages]
    revs = {r for _, r in loaded if r is not None}
    if len(revs) > 1:
        raise SystemExit(f"pages come from different revs: {sorted(revs)}")
    rev = revs.pop() if revs else "?"
    root = merge([parse(x) for x, _ in loaded])
    conv = Converter(root, json.load(open(args.embeds, encoding="utf-8")))

    body = conv.blocks(root)
    # Put the table of contents after the byline (first two blocks: title, byline).
    title_end = next(i for i, ln in enumerate(body) if ln.startswith("# ")) + 2
    byline_end = next(i for i in range(title_end, len(body)) if body[i] == "") + 1
    out = body[:byline_end] + conv.toc() + body[byline_end:]
    out += [
        "---",
        "",
        f"本次同步:{args.date},线上 rev {rev}。本文件由线上 Claude Doc 导出,不要只改这里:先改线上,再按 [sync/README.md](sync/README.md) 重新导出。",
        "",
    ]
    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    open(args.out, "w", encoding="utf-8").write(text)
    heads = sum(1 for _ in root.iter("paragraph") if _.get("heading"))
    print(f"wrote {args.out}: rev {rev}, {heads} headings, {len(conv.targets)} link targets")


if __name__ == "__main__":
    main()
