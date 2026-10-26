"""md -> html -> pdf. Run: uv run --with markdown python -I render.py <md> <pdf>"""
import sys, os, subprocess, markdown
md_path, pdf_path = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
body = markdown.markdown(open(md_path).read(), extensions=["tables"])
css = """
@page { size: A4; margin: 13mm 14mm 13mm 14mm; }
body { font-family: 'Inter','Helvetica Neue',Arial,sans-serif; font-size: 9.1pt; line-height: 1.36; color: #1a1a1a; }
h1 { font-size: 17pt; line-height: 1.2; margin: 0 0 4pt; color: #0f2a4d; }
h2 { font-size: 12pt; margin: 10pt 0 3pt; color: #0f2a4d; border-bottom: 1px solid #d8e0ea; padding-bottom: 2pt; page-break-after: avoid; }
p { margin: 4pt 0; }
ul, ol { margin: 3pt 0 3pt 16pt; padding: 0; } li { margin: 1.5pt 0; }
table { border-collapse: collapse; width: 100%; margin: 5pt 0 7pt; font-size: 7.9pt; page-break-inside: avoid; }
th { background: #eef3f9; text-align: left; font-weight: 600; }
th, td { border: 1px solid #d3dbe5; padding: 2.5pt 5pt; vertical-align: top; }
img { width: 100%; margin: 3pt 0 0; }
em { color: #555; }
code { font-size: 8.5pt; background: #f3f5f8; padding: 0 2pt; }
"""
html = f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>"
html_path = os.path.splitext(pdf_path)[0] + ".html"
open(html_path, "w").write(html.replace('src="model/', f'src="file://{os.path.dirname(md_path)}/model/'))
subprocess.run(["chromium", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path}", f"file://{html_path}"], check=True,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
print(pdf_path)
