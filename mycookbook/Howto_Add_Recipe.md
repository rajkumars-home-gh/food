# Adding a recipe to mycookbook

## 1. Naming convention for photos

Every recipe has up to two photos: a **dish** photo and an **ingredients**
photo, both living in `img/` as 500×500 JPEGs under 80KB, named from the
recipe's name:

```
img/mc-<recipe-slug>.jpg               (dish)
img/mc-<recipe-slug>-ingredients.jpg   (ingredients)
```

The slug is: lowercase the recipe name, drop a **trailing** `" (qualifier)"`
if the name has one (e.g. `"Korma (Salna)"` → `korma`, but
`"Sukka (Dry Roast) Curry"` keeps the whole thing since the parenthetical
isn't at the end → `sukka-dry-roast-curry`), then collapse every run of
non-alphanumeric characters to a single hyphen. `tools/process_photo.py`
computes this for you — see step 3.

Examples already in the book: `mc-masala-dosai.jpg`, `mc-rasam.jpg`,
`mc-chick-pea-curry-ingredients.jpg`.

## 2. Write the recipe

Add it to the appropriate `tex/cb-chapter*.tex` file, following the existing
pattern in that file. Minimal skeleton:

```latex
\newpage
\RecipeNameAndYield{Name=Recipe Name, Cuisine=..., Yield=Yield: N servings}

\begin{IngredientsAndSteps}
\ListIngredientsAndSteps
{
    1 cup ingredient one

    2 \Tbl[s] ingredient two
}
{
  First step.

  Second step.
}
\end{IngredientsAndSteps}

\SideBySide[LeftCaption={Recipe Name}, RightCaption={short caption for the ingredients photo}]{mc-recipe-name}{mc-recipe-name-ingredients}
```

Notes:
- `Name=...` can have a trailing `(qualifier)` — it's automatically split
  onto its own smaller line under the main heading (see `cb-preamble.tex`'s
  `\RecipeNameAndYield`). Don't put the parenthetical in the middle of the
  name unless you mean for it to stay on one line.
- Keep the whole `\SideBySide[...]{...}{...}` call on **one line**. A
  multi-line call will be invisible to any script that scans the chapter
  files for image references (this has bitten us once already — see
  `CHANGES.md`/session history).
- If a recipe only has one photo, you can call `\SideBySide` with the same
  slot for both, or ask whoever's doing the photo work how the existing
  single-photo recipes in the book handle it.

## 3. Process the photo(s)

Photos you get (from your phone, a download, wherever) usually won't be
500×500 already. `tools/process_photo.py` handles that: it center-crops (or
uses an explicit crop box), resizes to 500×500, converts to JPEG regardless
of the source format (PNG, HEIC, whatever Pillow can open), and compresses
under 80KB.

```bash
cd /Users/rkumar/GDrive_Home/docs/food/mycookbook

# derive the slot name from the recipe name automatically:
python3 tools/process_photo.py <path-to-dish-photo> --name "Recipe Name" --kind dish
python3 tools/process_photo.py <path-to-ingredients-photo> --name "Recipe Name" --kind ingredients

# or give the slot explicitly if you prefer:
python3 tools/process_photo.py <path-to-photo> mc-recipe-name
```

If the subject isn't centered in the source photo (so a plain center-crop
would cut it off), open the photo first, note a crop box in source-pixel
coordinates, and pass it:

```bash
python3 tools/process_photo.py <path-to-photo> mc-recipe-name --box L,T,R,B
```

Check the printed output — it tells you the final dimensions and size, and
warns if it couldn't get under 80KB (rare; would mean an unusually noisy
image).

## 4. Rebuild and check

```bash
xelatex -interaction=nonstopmode makecookbook.tex > /tmp/mycb_build.log 2>&1
grep -c "^!" /tmp/mycb_build.log        # compare to the pre-existing
                                         # font-loading-error baseline, not 0
grep -iE "img/|mc-" /tmp/mycb_build.log | grep -iE "not found|missing|unable to load"
                                         # must be empty
```

This project has a long-standing, unrelated font-loading issue that produces
a constant number of `! Font ... not loadable` errors on every build — not
something to fix as part of adding a recipe. What matters: the error count
doesn't grow beyond that baseline, and no `img/mc-*` file is reported
missing or unloadable.

Run `makeindex -s cb-idxstyle.ist makecookbook.idx` and rebuild once more if
you added `\index{...}` entries and want the index itself up to date.

## Reference

- `tools/process_photo.py <source> <slot> [--box L,T,R,B]` or
  `tools/process_photo.py <source> --name "<Recipe Name>" --kind dish|ingredients [--box L,T,R,B]`
  — one photo in, `img/mc-<slot>.jpg` out. No arguments beyond that; it
  doesn't track credits/licensing (unlike old-cookbook's equivalent tool —
  this project doesn't need that).
