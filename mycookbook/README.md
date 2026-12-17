# mycookbook

## Files

- `makecookbook.tex` is the master file. It uses `cb-preamble.tex`.
- `tex/cb-chapter*.tex` holds one file per chapter.
- `img/mc-*.jpg` holds the photos: `mc-<recipe>.jpg` for the finished dish and
  `mc-<recipe>-ingredients.jpg` for the ingredients. See `Howto_Add_Recipe.md` for the
  naming convention and how to add a new recipe + photos.
- `fonts/` holds the Cardo, Mali, and Lato font files the book needs (all OFL-licensed),
  loaded directly from here — no system font install required.

## Building

This folder is self-contained — no copying into another folder needed. From inside
`mycookbook/`:

    xelatex -interaction=nonstopmode makecookbook.tex
    makeindex -s cb-idxstyle.ist makecookbook.idx
    xelatex -interaction=nonstopmode makecookbook.tex

Use `xelatex`, not `lualatex` — both work equivalently on this project (both were tested:
0 errors, same rendering, only a couple of pages' difference from minor line-wrap/kerning
variance between the two engines), but `xelatex` is what's used for the committed PDF, so
stick with it to avoid spurious diffs in `makecookbook.pdf` on every rebuild.

A clean build should finish with **zero** `!`-prefixed errors (`grep -c "^!" makecookbook.log`)
and no `img/mc-*` file reported missing/unloadable.

## Adding a recipe

See `Howto_Add_Recipe.md` — covers the photo-naming convention, a recipe template, and
`tools/process_photo.py` for turning a photo of any size/format into a properly-named,
500x500, under-80KB `img/mc-*.jpg`.
