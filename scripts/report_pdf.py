"""Turns REPORT.md into REPORT.pdf with Typst (pip install typst).

Not a real Markdown parser. It knows headings, lists, tables, bold, italic, code and links, and the report
doesn't need more.
"""
import re
from pathlib import Path

import typst

ROOT = Path(__file__).resolve().parent.parent

try:
    import rendercv_fonts  # has Source Sans 3
    FONTS = [str(Path(rendercv_fonts.__file__).parent)]
except ImportError:
    FONTS = []  # Calibri or Arial then

STYLE = r"""
#set page(paper: "a4", margin: (x: 1.8cm, y: 1.1cm), numbering: "1 / 1", number-align: center)
#set text(font: ("Source Sans 3", "Calibri", "Arial"), size: 9pt, lang: "en")
#set par(justify: false, leading: 0.52em, spacing: 0.75em)
#show heading.where(level: 1): it => block(below: 0.35em, text(size: 15pt, weight: "bold", fill: rgb(20, 40, 70), it.body))
#show heading.where(level: 2): it => block(above: 0.9em, below: 0.4em, text(size: 11pt, weight: "bold", fill: rgb(20, 40, 70), it.body))
#show link: set text(fill: rgb(20, 40, 70))
#set table(stroke: (x, y) => if y == 0 { (bottom: 0.6pt) } else { (bottom: 0.2pt + luma(200)) }, inset: (x: 4pt, y: 2.6pt))
#show table: set text(size: 8.4pt)
#show table: it => block(breakable: false, it)
#set list(spacing: 0.45em)
"""

INLINE = re.compile(r"\*\*(.+?)\*\*|\*(.+?)\*|`(.+?)`|\[([^\]]+)\]\(([^)]+)\)")


def escape(text):
    return re.sub(r'([\\#$@<>\[\]~=_*`"])', r"\\\1", text)


def inline(text):
    out, pos = "", 0
    for m in INLINE.finditer(text):
        out += escape(text[pos:m.start()])
        pos = m.end()
        bold, italic, code, label, url = m.groups()
        if bold:
            out += f"#strong[{inline(bold)}]"
        elif italic:
            out += f"#emph[{inline(italic)}]"
        elif code:
            code = code.replace("\\", "\\\\").replace('"', '\\"')
            out += f'#raw("{code}")'
        else:
            out += f'#link("{url}")[{inline(label)}]'
    return out + escape(text[pos:])


def table(lines):
    rows = [[cell.strip() for cell in line.strip()[1:-1].split("|")] for line in lines]
    rows[0][:] = [f"**{cell}**" if cell else "" for cell in rows[0]]
    del rows[1]  # the | --- | line
    cells = ", ".join(f"[{inline(cell)}]" for row in rows for cell in row)
    columns = "auto, " + "1fr, " * (len(rows[0]) - 1)
    return f"#table(columns: ({columns}), align: left, {cells})"


def convert(md):
    out = [STYLE]
    for block in re.split(r"\n\s*\n", md.strip()):
        lines = block.splitlines()
        if block.startswith("#"):
            hashes, title = block.split(" ", 1)
            out.append("=" * len(hashes) + " " + inline(title))
        elif block.startswith("|"):
            out.append(table(lines))
        elif block.startswith("- "):
            items = re.split(r"\n- ", block[2:])
            out.append("\n".join("- " + inline(" ".join(x.split())) for x in items))
        else:
            out.append(inline(" ".join(lines)))
    return "\n\n".join(out)


if __name__ == "__main__":
    source = ROOT / "scripts" / "_report.typ"
    source.write_text(convert((ROOT / "REPORT.md").read_text(encoding="utf-8")), encoding="utf-8")
    (ROOT / "REPORT.pdf").write_bytes(typst.compile(str(source), font_paths=FONTS))
    source.unlink()
