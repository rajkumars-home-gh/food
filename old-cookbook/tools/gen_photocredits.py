#!/usr/bin/env python3
"""Regenerate tex/oc-photocredits.tex from img/oc-photo-credits.csv and the
\\SideBySide{...} lines in the mainmatter chapter files.

Self-contained (stdlib only). Run this any time img/oc-photo-credits.csv
changes (a photo was added, replaced, or its credit edited) so the printed
Photo Credits chapter stays in sync. See Replace_Image_Howto.md.

Usage:
  python3 tools/gen_photocredits.py
"""
import csv
import os
import re

BOOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BOOK, "img", "oc-photo-credits.csv")
MASTER = os.path.join(BOOK, "makeoldcookbook.tex")
OUT = os.path.join(BOOK, "tex", "oc-photocredits.tex")

SIDEBYSIDE_RE = re.compile(
    r"\\SideBySide\[LeftCaption=\{(?P<left>[^}]*)\},\s*RightCaption=\{(?P<right>[^}]*)\}\]"
    r"\{(?P<dish>[^}]+)\}\{(?P<ing>[^}]+)\}"
)


def chapter_order():
    """Pull the \\include{...} file list between \\mainmatter and \\backmatter."""
    text = open(MASTER, encoding="utf8").read()
    body = text.split(r"\mainmatter", 1)[1].split(r"\backmatter", 1)[0]
    return [m + ".tex" for m in re.findall(r"\\include\{\./tex/(oc-chapter[A-Za-z0-9]+)\}", body)]


def latex_escape(s):
    repl = {
        "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
        "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\^{}",
    }
    out = []
    for ch in s:
        out.append(repl.get(ch, ch))
    return "".join(out)


def url_escape(s):
    # \url{} is fairly tolerant, but escape the handful of characters that
    # break it inside a LaTeX document.
    return s.replace("\\", "").replace("%", r"\%").replace("#", r"\#").replace("_", r"\_")


def main():
    rows = {}
    with open(CSV_PATH, newline="", encoding="utf8") as f:
        for r in csv.DictReader(f):
            rows[r["file"]] = r

    name_map = {}  # slot filename (no .jpg) -> (RecipeName, "dish"|"ingredients")
    order = []
    for chap in chapter_order():
        path = os.path.join(BOOK, "tex", chap)
        if not os.path.exists(path):
            continue
        text = open(path, encoding="utf8").read()
        for m in SIDEBYSIDE_RE.finditer(text):
            dish_slot, ing_slot = m.group("dish"), m.group("ing")
            left = m.group("left")
            if dish_slot not in name_map:
                name_map[dish_slot] = (left, "dish")
                order.append(dish_slot)
            if ing_slot not in name_map:
                name_map[ing_slot] = (left, "ingredients")
                order.append(ing_slot)

    lines = [r"\chapter*{Photo Credits}",
             r"\addcontentsline{toc}{chapter}{Photo Credits}", "", r"\begin{description}"]
    n = 0
    for slot in order:
        fn = slot + ".jpg"
        row = rows.get(fn)
        if not row or row.get("status") not in ("done", "web"):
            continue
        name, kind = name_map[slot]
        author = latex_escape(row.get("author", "") or "unknown")
        licence = latex_escape(row.get("licence", "") or "")
        url = row.get("source_url", "") or ""
        label = f"{latex_escape(name)} ({kind})"
        if url:
            lines.append(rf"\item[{{{label}}}] {author}, {licence}, \url{{{url_escape(url)}}}")
        else:
            lines.append(rf"\item[{{{label}}}] {author}, {licence}")
        n += 1
    lines.append(r"\end{description}")
    lines.append("")

    with open(OUT, "w", encoding="utf8") as f:
        f.write("\n".join(lines))
    print(f"wrote {OUT}: {n} entries")


if __name__ == "__main__":
    main()
