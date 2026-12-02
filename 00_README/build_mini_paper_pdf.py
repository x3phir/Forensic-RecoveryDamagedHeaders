#!/usr/bin/env python3
"""
Build a print-ready academic PDF of the DF07 Week 8 Mini-Paper matching the
Times New Roman single-column layout of the reference paper.

Reads:  08_REPORT/MINI_PAPER_DF07_KELOMPOK07.md
Writes: 08_REPORT/MINI_PAPER_DF07_KELOMPOK07.html (intermediate)
        08_REPORT/MINI_PAPER_DF07_KELOMPOK07.pdf  (rendered via msedge headless)
"""

import base64
import html
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = ROOT / "08_REPORT"
MD_PATH = REPORT_DIR / "MINI_PAPER_DF07_KELOMPOK07.md"
HTML_PATH = REPORT_DIR / "MINI_PAPER_DF07_KELOMPOK07.html"
PDF_PATH = REPORT_DIR / "MINI_PAPER_DF07_KELOMPOK07.pdf"
EDGE_EXE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")


def inline_format(text: str) -> str:
    text = html.escape(text)
    # Restore math formulas cleanly as formatted Unicode/HTML
    text = re.sub(r"\$\$?(.*?)\$\$?", lambda m: format_math(m.group(1)), text)
    # Code spans
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    # Bold + italic
    text = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", text)
    # Bold (allows nested *italic* inside)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    # Italic
    text = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", text)
    return text


def format_math(expr: str) -> str:
    expr = expr.replace(r"\times", "&times;")
    expr = expr.replace(r"\in", "&isin;")
    expr = expr.replace(r"\ge", "&ge;")
    expr = expr.replace(r"\le", "&le;")
    expr = expr.replace(r"\bmod", " mod ")
    expr = expr.replace(r"\mathbin{\Vert}", " &#x2225; ")
    expr = expr.replace(r"\texttt{0x00}", "<code>0x00</code>")
    expr = re.sub(r"\\text\{([^}]+)\}", r"\1", expr)
    expr = expr.replace(r"\{", "{").replace(r"\}", "}")
    return f"<span class='math'>{expr}</span>"


def embed_image(rel_path: str) -> str:
    img_path = (REPORT_DIR / rel_path).resolve()
    if not img_path.exists():
        return f"<p style='color:red'>[Missing image: {html.escape(rel_path)}]</p>"
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def md_to_html_body(md_text: str) -> str:
    lines = md_text.splitlines()
    out = []
    i = 0
    in_ul = False
    in_ol = False
    in_references = False
    in_abstract = False

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()

        if not stripped:
            close_lists()
            i += 1
            continue

        if stripped == "---":
            close_lists()
            i += 1
            continue

        # Title (H1)
        if stripped.startswith("# ") and not stripped.startswith("## "):
            close_lists()
            title = stripped[2:].strip()
            out.append(f"<h1 class='paper-title'>{inline_format(title)}</h1>")
            # Next two non-empty lines are authors & affiliation
            if i + 1 < len(lines) and lines[i + 1].strip().startswith("**"):
                i += 1
                authors = lines[i].strip().strip("*").replace("1", "<sup>1</sup>").replace("2", "<sup>2</sup>").replace("3", "<sup>3</sup>")
                # Also convert unicode superscripts cleanly
                authors = (
                    lines[i].strip().strip("*")
                    .replace("¹*", "<sup>1</sup>")
                    .replace("¹", "<sup>1</sup>")
                    .replace("²", "<sup>2</sup>")
                    .replace("³", "<sup>3</sup>")
                )
                out.append(f"<p class='authors'>{authors}</p>")
            if i + 1 < len(lines) and lines[i + 1].strip().startswith("*"):
                i += 1
                affil = lines[i].strip().strip("*")
                out.append(f"<p class='affiliation'>{html.escape(affil)}</p>")
            i += 1
            continue

        # H2
        if stripped.startswith("## "):
            close_lists()
            heading = stripped[3:].strip()
            in_abstract = (heading.lower() == "abstract")
            in_references = (heading.lower() == "references")
            if in_abstract:
                out.append("<h2 class='abstract-heading'>Abstract</h2>")
                out.append("<hr class='rule'/>")
            else:
                # Strip leading section number like "1. " to match reference PDF style
                clean_h = re.sub(r"^\d+\.\s+", "", heading)
                cls = "section-heading"
                if clean_h.lower() in {"introduction", "related work", "method", "results", "discussion", "threats to validity", "limitations", "conclusion", "reproducibility package", "references"}:
                    cls = "section-heading major-section"
                out.append(f"<h2 class='{cls}'>{inline_format(clean_h)}</h2>")
            i += 1
            continue

        # H3
        if stripped.startswith("### "):
            close_lists()
            heading = stripped[4:].strip()
            out.append(f"<h3 class='subsection-heading'>{inline_format(heading)}</h3>")
            i += 1
            continue

        # Display math block
        if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
            close_lists()
            out.append(f"<p class='equation'>{format_math(stripped[2:-2].strip())}</p>")
            i += 1
            continue

        # Image + Caption block
        img_m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if img_m:
            close_lists()
            alt, rel = img_m.group(1), img_m.group(2)
            src = embed_image(rel)
            caption_html = ""
            # Look ahead for **Gambar X.** caption
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].strip().startswith("**Gambar "):
                caption_html = f"<figcaption>{inline_format(lines[j].strip())}</figcaption>"
                i = j
            out.append(f"<figure><img src='{src}' alt='{html.escape(alt)}'/>{caption_html}</figure>")
            i += 1
            continue

        # Table caption italic line (*Tabel X: ...*)
        if stripped.startswith("*Tabel ") and stripped.endswith("*"):
            close_lists()
            out.append(f"<p class='table-caption'>{inline_format(stripped[1:-1])}</p>")
            i += 1
            continue

        # Markdown Table
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
            close_lists()
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            aligns_raw = [c.strip() for c in lines[i + 1].strip().strip("|").split("|")]
            aligns = []
            for a in aligns_raw:
                if a.startswith(":") and a.endswith(":"):
                    aligns.append("center")
                elif a.endswith(":"):
                    aligns.append("right")
                else:
                    aligns.append("left")
            out.append("<table><thead><tr>")
            for h_cell in headers:
                out.append(f"<th>{inline_format(h_cell)}</th>")
            out.append("</tr></thead><tbody>")
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                out.append("<tr>")
                for idx, cell in enumerate(cells):
                    al = aligns[idx] if idx < len(aligns) else "left"
                    out.append(f"<td style='text-align:{al}'>{inline_format(cell)}</td>")
                out.append("</tr>")
                i += 1
            out.append("</tbody></table>")
            continue

        # Unordered list
        if stripped.startswith("- "):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline_format(stripped[2:].strip())}</li>")
            i += 1
            continue

        # Ordered list
        ol_m = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if ol_m:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{inline_format(ol_m.group(2).strip())}</li>")
            i += 1
            continue

        # Kata kunci line
        if stripped.startswith("**Kata kunci:**"):
            close_lists()
            out.append("<hr class='rule'/>")
            out.append(f"<p class='keywords'>{inline_format(stripped)}</p>")
            out.append("<hr class='rule'/>")
            in_abstract = False
            i += 1
            continue

        # Regular paragraph
        close_lists()
        if in_references:
            out.append(f"<p class='reference-item'>{inline_format(stripped)}</p>")
        elif stripped.startswith("**Jawaban ") or stripped.startswith("**Kesimpulan forensik:**") or stripped.startswith("**Expected output:**") or stripped.startswith("**Requirements:**") or stripped.startswith("**Perintah minimal"):
            out.append(f"<p class='body-indent'>{inline_format(stripped)}</p>")
        elif stripped.startswith("*Catatan "):
            out.append(f"<p class='note'>{inline_format(stripped)}</p>")
        else:
            out.append(f"<p class='body-indent'>{inline_format(stripped)}</p>")
        i += 1

    close_lists()
    return "\n".join(out)


def build_html(body_html: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8"/>
<title>DF07 Mini-Paper — Kelompok 7</title>
<style>
  @page {{
    size: A4;
    margin: 2.54cm 2.54cm 2.54cm 2.54cm;
    @bottom-center {{
      content: counter(page);
      font-family: "Times New Roman", Times, serif;
      font-size: 11pt;
    }}
  }}
  body {{
    font-family: "Times New Roman", Times, serif;
    font-size: 11.5pt;
    line-height: 1.42;
    color: #111111;
    margin: 0;
    padding: 0;
  }}
  .paper-title {{
    font-size: 15.5pt;
    font-weight: normal;
    line-height: 1.28;
    margin: 0 0 10pt 0;
    text-align: left;
  }}
  .authors {{
    font-size: 11.5pt;
    margin: 0 0 2pt 0;
  }}
  .affiliation {{
    font-size: 11pt;
    margin: 0 0 14pt 0;
  }}
  .abstract-heading {{
    font-size: 11.5pt;
    font-weight: bold;
    margin: 10pt 0 4pt 0;
  }}
  .rule {{
    border: none;
    border-top: 0.75pt solid #444444;
    margin: 6pt 0 10pt 0;
  }}
  .keywords {{
    font-size: 11pt;
    margin: 6pt 0 6pt 0;
    text-indent: 0;
  }}
  .section-heading {{
    font-size: 12pt;
    font-weight: bold;
    margin: 18pt 0 6pt 0;
    page-break-after: avoid;
  }}
  .subsection-heading {{
    font-size: 11.5pt;
    font-weight: bold;
    margin: 12pt 0 5pt 0;
    page-break-after: avoid;
  }}
  p.body-indent {{
    text-align: justify;
    text-indent: 1.0cm;
    margin: 0 0 7pt 0;
  }}
  p.note {{
    text-align: justify;
    font-size: 10.5pt;
    margin: 4pt 0 10pt 0;
  }}
  p.equation {{
    text-align: center;
    margin: 8pt 0 10pt 0;
    font-size: 11pt;
  }}
  ul, ol {{
    margin: 4pt 0 9pt 1.1cm;
    padding-left: 0.4cm;
    text-align: justify;
  }}
  li {{
    margin-bottom: 4pt;
  }}
  code {{
    font-family: "Consolas", "Courier New", monospace;
    font-size: 9.8pt;
  }}
  .table-caption {{
    font-size: 10.5pt;
    font-style: italic;
    margin: 10pt 0 4pt 0;
    text-align: left;
    page-break-after: avoid;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 4pt 0 12pt 0;
    font-size: 10pt;
    line-height: 1.3;
  }}
  th, td {{
    border: 0.75pt solid #bbbbbb;
    padding: 5pt 6pt;
    vertical-align: top;
  }}
  th {{
    background-color: #f7f7f7;
    font-weight: bold;
    text-align: center;
  }}
  tr {{
    page-break-inside: avoid;
  }}
  figure {{
    margin: 12pt 0 14pt 0;
    text-align: center;
    page-break-inside: avoid;
  }}
  figure img {{
    max-width: 96%;
    height: auto;
    display: block;
    margin: 0 auto 6pt auto;
  }}
  figcaption {{
    font-size: 10.5pt;
    text-align: center;
    margin: 0 0.4cm;
  }}
  .reference-item {{
    text-align: justify;
    padding-left: 1.27cm;
    text-indent: -1.27cm;
    margin: 0 0 6pt 0;
    font-size: 11pt;
  }}
</style>
</head>
<body>
{body_html}
</body>
</html>
"""


def main():
    md_text = MD_PATH.read_text(encoding="utf-8")
    body = md_to_html_body(md_text)
    full_html = build_html(body)
    HTML_PATH.write_text(full_html, encoding="utf-8")
    print(f"Wrote {HTML_PATH}")

    if EDGE_EXE.exists():
        cmd = [
            str(EDGE_EXE),
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={PDF_PATH}",
            HTML_PATH.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0 and PDF_PATH.exists():
            print(f"Rendered PDF: {PDF_PATH} ({PDF_PATH.stat().st_size} bytes)")
        else:
            print("Edge PDF render error:", res.returncode, res.stderr)
    else:
        print("msedge.exe not found; HTML generated only.")


if __name__ == "__main__":
    main()
