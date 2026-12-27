"""Assemble the report sections into one HTML file and print it to PDF with headless Chrome.

    python report/make_screenshots.py      # Appendix A images from the executed notebooks
    python report/build_report.py          # -> report/DLC_A2_semey_report.pdf

Sections (one file per author, see docs/CONTRIBUTIONS.md): main_front.html (C), part1.html (A), part1_redteam.html (C),
part2.html (B), part3.html (C); Appendix A = the screenshots; Appendix B = docs/CONTRIBUTIONS.md.
"""
import glob, html, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHROME = os.environ.get("CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe")
SECTIONS = ["main_front.html", "part1.html", "part1_redteam.html", "part2.html", "part3.html"]

CSS = """
@page { size: A4; margin: 16mm 15mm 16mm 15mm; }
body { font-family: "Times New Roman", serif; font-size: 10pt; line-height: 1.28; color: #000; }
h1 { font-size: 15pt; margin: 0 0 4px 0; text-align: center; }
.meta { text-align: center; margin: 0 0 8px 0; font-size: 10pt; }
h2 { font-size: 12.5pt; margin: 12px 0 4px 0; break-after: avoid; }
h3 { font-size: 11pt; margin: 8px 0 3px 0; break-after: avoid; }
p { margin: 3px 0 5px 0; text-align: justify; }
code { font-family: Consolas, monospace; font-size: 9pt; }
table { border-collapse: collapse; margin: 4px auto 8px auto; font-size: 9.5pt; break-inside: avoid; }
table.small { font-size: 8.5pt; }
caption { caption-side: top; font-weight: bold; padding-bottom: 2px; font-size: 9.5pt; }
th, td { border: 1px solid #888; padding: 1px 5px; text-align: left; }
th { background: #eee; }
figure { margin: 4px auto 8px auto; text-align: center; break-inside: avoid; }
figure img { width: 100%; }
figcaption { font-size: 9pt; font-style: italic; }
.row { display: flex; gap: 3%; align-items: flex-start; }
.brief { border: 1px solid #444; padding: 5px 8px; margin: 4px 0; text-align: justify; }
.refs li { font-size: 9.5pt; margin-bottom: 2px; }
.appendix { break-before: page; }
.shot { break-inside: avoid; margin: 0 0 10px 0; }
.shot img { max-width: 100%; max-height: 235mm; border: 1px solid #bbb; }
.shot p { font-weight: bold; margin: 2px 0; }
"""


def md_to_html(md):
    """Tiny Markdown subset for docs/CONTRIBUTIONS.md: headings, tables, bullets, paragraphs, `code`."""
    inline = lambda s: re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(s, quote=False))
    out, rows, items = [], [], []
    def flush():
        nonlocal rows, items
        if rows:
            body = [r for r in rows if not re.fullmatch(r"\|[-| ]+\|", r)]
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in body]
            out.append("<table><tr>" + "".join(f"<th>{inline(c)}</th>" for c in cells[0]) + "</tr>" +
                       "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in cells[1:]) + "</table>")
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
        rows, items = [], []
    for line in md.splitlines():
        if line.startswith("|"):
            rows.append(line.strip()); continue
        if line.startswith("- "):
            items.append(line[2:]); continue
        flush()
        if line.startswith("# "):
            out.append(f"<h2>{inline(line[2:])}</h2>")
        elif line.strip():
            out.append(f"<p>{inline(line)}</p>")
    flush()
    return "\n".join(out)


def main():
    parts = [open(os.path.join(HERE, s), encoding="utf-8").read() for s in SECTIONS]
    shots = sorted(glob.glob(os.path.join(HERE, "appendix_a", "*.png")), key=lambda p: int(re.search(r"A(\d+)_", p).group(1)))
    appx_a = ['<section class="appendix"><h2>Appendix A: screenshots</h2>',
              "<p>Each image shows the code cell(s), the output and the execution counter of the executed notebook, labelled by step.</p>"]
    for p in shots:
        num, step, *title = os.path.basename(p)[:-4].split("_")
        appx_a.append(f'<div class="shot"><p>{num} (step {step}): {" ".join(title)}</p>'
                      f'<img src="appendix_a/{os.path.basename(p)}"></div>')
    appx_a.append("</section>")
    appx_b = '<section class="appendix">' + md_to_html(open(os.path.join(ROOT, "docs", "CONTRIBUTIONS.md"), encoding="utf-8").read()) + "</section>"
    if os.environ.get("MAIN_ONLY"):            # to count the pages of the main text
        appx_a, appx_b = [], ""
    doc = (f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>DLC A2 semey report</title><style>{CSS}</style></head><body>"
           + "\n".join(parts) + "\n".join(appx_a) + appx_b + "</body></html>")
    src = os.path.join(HERE, "report_assembled.html")
    open(src, "w", encoding="utf-8").write(doc)
    pdf = os.path.join(HERE, "DLC_A2_semey_report.pdf")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}",
                    "file:///" + src.replace("\\", "/")], check=True, capture_output=True)
    print("wrote", os.path.relpath(pdf, ROOT))


if __name__ == "__main__":
    main()
