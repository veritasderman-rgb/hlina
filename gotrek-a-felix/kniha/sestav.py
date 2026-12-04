#!/usr/bin/env python3
"""Sestaví rukopis z text/ do jednoho Markdownu, EPUB a MOBI (pandoc + Calibre)."""
import re, subprocess, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
t = root / "text"
out = root / "kniha"
order = ["00-uvod.md"] + [f"kapitola-{i:02d}.md" for i in range(1, 7)] + ["kniha-2.md"] + \
        [f"kapitola-{i:02d}.md" for i in range(7, 13)] + ["kniha-3.md"] + \
        [f"kapitola-{i:02d}.md" for i in range(13, 20)] + ["epilog.md"]
parts = []
for name in order:
    s = (t / name).read_text(encoding="utf-8").strip()
    if name == "00-uvod.md":
        # titulní list vynechat (je v metadatech), úvod a Knihu první oddělit
        s = s.split("---", 1)[1].strip()
        uvod, kniha1 = s.split("---", 1)
        kniha1 = re.sub(r"## (KNIHA PRVNÍ)\s+## (.+)", r"# \1: \2", kniha1.strip())
        s = "# Úvod\n\n" + uvod.strip() + "\n\n" + kniha1
    elif name.startswith("kniha-"):
        s = re.sub(r"^## (KNIHA \S+)\s+## (.+)", r"# \1: \2", s)
    else:
        s = re.sub(r"^## (\S+)\s+## (.+)", r"# \1: \2", s)
    # předěl scén: ohrazený blok, aby pandoc hvězdičky nečetl jako seznam
    s = s.replace("\n* * *\n", "\n::: predel\n\\* \\* \\*\n:::\n")
    parts.append(s)
md = out / "zabijec-zabijecu.md"
md.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
meta = ["--metadata", "title=Zabíječ zabíječů", "--metadata", "subtitle=Gotrek & Felix – kniha devátá a poslední (fan fiction)",
        "--metadata", "lang=cs", "--metadata", "author=fan fiction podle W. Kinga a N. Longa"]
css = out / "kniha.css"
css.write_text(".predel { text-align: center; margin: 1.2em 0; }\n", encoding="utf-8")
epub = out / "zabijec-zabijecu.epub"
subprocess.run(["pandoc", str(md), "-o", str(epub), "--toc", "--toc-depth=1", "--split-level=1", "--css", str(css), *meta], check=True)
subprocess.run(["ebook-convert", str(epub), str(out / "zabijec-zabijecu.mobi"), "--mobi-file-type", "both"], check=True,
               stdout=subprocess.DEVNULL)
print("hotovo")
