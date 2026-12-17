# The older collection, converted to makecookbook format

## Files

- `makeoldcookbook.tex` is the master file. It sits next to `makecookbook.tex` and uses the same `cb-preamble.tex`.
- `tex/oc-*.tex` holds one file per chapter, plus `oc-frontmatter.tex`. The `oc-` prefix keeps these
  separate from the new book's `cb-*` files.
- `img/oc-*.jpg` has two placeholder photos per recipe: `oc-<recipe>.jpg` for the finished dish and
  `oc-<recipe>-ingredients.jpg` for the ingredients. To add a real photo, replace the placeholder with a file of the same name.
- `CHANGES.md` lists every change to recipe content. Look at the items marked "Please check".
- `source/` holds the compact text versions the .tex files were generated from, plus the converter.
  This is optional: you can edit the .tex files directly.

## Building

This folder is self-contained (its own `cb-preamble.tex`, `fonts/`, `img/`, `tex/`) — no
copying into another folder needed. From inside `old-cookbook/`:

    xelatex -interaction=nonstopmode makeoldcookbook.tex
    makeindex -s cb-idxstyle.ist makeoldcookbook.idx
    xelatex -interaction=nonstopmode makeoldcookbook.tex

Use `xelatex`, not `lualatex` — both work equivalently on this project (both were tested:
0 errors, same rendering, only a couple of pages' difference from minor line-wrap/kerning
variance between the two engines), but `xelatex` is what's used for the committed PDF, so
stick with it to avoid spurious diffs in `makeoldcookbook.pdf` on every rebuild.

A clean build should finish with **zero** `!`-prefixed errors (`grep -c "^!" makeoldcookbook.log`)
and no `img/oc-*` file reported missing/unloadable. Fonts (Cardo, Mali, Lato) are bundled in
`fonts/` and loaded directly from there — no system font install required.

## Regenerating from source (optional)

    python3 source/convert.py source <book-folder>        # rewrites tex/oc-chapter*.tex (not Ingredients)
    python3 source/placeholders.py <book-folder>          # adds placeholders only for missing photos

Note that regenerating overwrites the chapter .tex files, so pick one route (edit the .tex files, or edit the source and regenerate) and stick with it.
