# food

Two LaTeX cookbook projects, each self-contained in its own folder:

- **`old-cookbook/`** — the older family recipe collection, converted to `makecookbook`
  format, with a photo for every recipe. See `old-cookbook/README.md`.
- **`mycookbook/`** — the newer collection. See `mycookbook/README.md` and
  `mycookbook/Howto_Add_Recipe.md` for adding recipes/photos.

Both build the same way, from inside their own folder:

    xelatex -interaction=nonstopmode <main-tex-file>
    makeindex -s cb-idxstyle.ist <main-tex-file-without-extension>.idx
    xelatex -interaction=nonstopmode <main-tex-file>

(`makeoldcookbook.tex` / `makeoldcookbook.idx` for old-cookbook, `makecookbook.tex` /
`makecookbook.idx` for mycookbook.) Use `xelatex`, not `lualatex` — both produce
equivalent output here, but `xelatex` is what's used for the committed PDFs.

Both projects bundle their own copy of the fonts they need (`fonts/`, OFL-licensed:
Cardo, Mali, Lato) and their own `cb-preamble.tex` — nothing needs to be installed
system-wide to build either one.
