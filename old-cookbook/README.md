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

Copy `makeoldcookbook.tex`, `tex/` and `img/` into your cookbook folder, then run the same steps as for the new book:

    xelatex makeoldcookbook
    makeindex -s cb-idxstyle.ist makeoldcookbook.idx
    xelatex makeoldcookbook

## Regenerating from source (optional)

    python3 source/convert.py source <book-folder>        # rewrites tex/oc-chapter*.tex (not Ingredients)
    python3 source/placeholders.py <book-folder>          # adds placeholders only for missing photos

Note that regenerating overwrites the chapter .tex files, so pick one route (edit the .tex files, or edit the source and regenerate) and stick with it.
