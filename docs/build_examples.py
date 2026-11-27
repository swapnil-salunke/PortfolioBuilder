#!/usr/bin/env python3
"""Rebuild the public samples and mark them clearly as fictional."""
import pathlib, subprocess, sys

root = pathlib.Path(__file__).resolve().parent.parent
NOTICE = ('<div style="position:fixed;z-index:50;left:50%;bottom:12px;transform:translateX(-50%);max-width:calc(100% - 24px);'
          'padding:9px 16px;border-radius:999px;background:#111;color:#fff;font:600 13px/1.4 system-ui,sans-serif;text-align:center;'
          'width:max-content;box-shadow:0 8px 24px rgba(0,0,0,.35)">Sample site: this person is fictional · '
          '<a href="../../" style="color:#9fd0ff">All samples</a></div>')

for name in ("pastry-chef", "user-researcher", "backend-engineer"):
    out = root / "examples" / name / "index.html"
    subprocess.run([sys.executable, "-B", str(root / "portfolio-builder/scripts/build.py"),
                    str(root / f"portfolio-builder/assets/examples/{name}.json"), "--out", str(out)], check=True)
    page = out.read_text(encoding="utf-8")
    assert page.count("<title>") == 1 and page.count("<body>\n") == 1
    page = page.replace("<title>", '<meta name="robots" content="noindex">\n<title>')
    page = page.replace("<body>\n", "<body>\n" + NOTICE + "\n")
    # leave room so the notice never hides the last line of the page
    page = page.replace("</head>", "<style>footer{padding-bottom:110px}</style>\n</head>")
    out.write_text(page, encoding="utf-8")
