# Replacing or adding a cookbook photo

Two scripts in `tools/` do the work: `process_photo.py` (crop/resize/compress
one image and record its credit) and `gen_photocredits.py` (rebuild the
printed Photo Credits chapter from the credits CSV). Both are self-contained
(stdlib + Pillow) so they work in a brand-new session with no other state.

## For the owner (you)

1. Find or take the new photo. Any size/shape/format is fine (JPEG, PNG,
   whatever your phone or download gives you) — the script normalizes it.

2. Figure out the **slot name** for the recipe/photo you're replacing. Either:
   - ask Claude "what's the image slot for <recipe name>'s dish/ingredients
     photo?", or
   - grep it yourself: `grep -i "<recipe name>" tex/oc-chapter*.tex` and look
     for the `\SideBySide[...]{slot}{slot-ingredients}` line — the first
     `{...}` is the dish photo's slot, the second is the ingredients photo's.

3. Have ready, for the new photo:
   - **If it's your own photo**: nothing else needed, just say so.
   - **If you found it online**: the page URL, the photographer/uploader's
     name, and the licence (e.g. "CC BY-SA 4.0", "CC0", "Public domain") —
     same as the openly-licensed-sources rule the rest of the book follows.

4. Tell Claude (new session or not) something like: *"Replace the Squash
   Pachadi dish photo with this new one: `<path to your file>`. It's
   [my own photo / from this URL, author X, licence Y]."* Point it at this
   file if it's a new session — the instructions below are written so it can
   run the whole thing itself.

5. Ask for a rebuild (`xelatex`) when you want to see it in the PDF.

## For a new Claude session: step-by-step

1. **Resolve the slot.** `grep -n "<recipe name>" tex/oc-chapter*.tex` to find
   the `\SideBySide[LeftCaption={...}, RightCaption={...}]{dish-slot}{ing-slot}`
   line. The dish photo's file is `img/<dish-slot>.jpg`; the ingredients
   photo's is `img/<ing-slot>.jpg`.

2. **Look at the new source image** (Read tool — it's multimodal, you can see
   it) before processing:
   - No people's faces, no brand logos/packaging, no watermarks or leftover
     UI chrome (Pinterest/Instagram overlays, play-button icons, etc.) — if
     present, note the pixel region to crop out.
   - Note where the main subject sits in the frame. A **plain center-crop**
     (no `--box`) is correct whenever the subject is already centered. Only
     pass `--box L,T,R,B` (source-pixel coordinates) when a center-crop would
     cut off the subject or leave an unwanted edge artifact in-frame — figure
     out that box by cropping a test strip and viewing it, same as you would
     for any other image inspection.

3. **Run the processor:**

   ```bash
   cd /Users/rkumar/GDrive_Home/docs/food/old-cookbook
   python3 tools/process_photo.py <source_image> <slot> \
     --status done \
     --source-url "<page URL, or empty string for a personal photo>" \
     --author "<name, or 'Family photo' for a personal photo>" \
     --licence "<e.g. CC BY-SA 4.0, or 'Personal photo (owner-supplied, not externally licensed)'>" \
     --licence-url "<licence URL, or empty string>" \
     --notes "<optional free text, e.g. why a substitute dish was used>"
   ```

   Use `--status web` instead of `done` only for the project's existing
   "web fallback" case (a non-Commons/Openverse source, per
   `PHOTO-INSTRUCTIONS.md`) — personal photos and Commons/Openverse photos
   are both `done`.

   This single command crops to a square (center, or your `--box`), resizes
   to exactly 500×500, compresses under 80KB, strips EXIF (so no embedded
   GPS/location data survives), and **overwrites/updates the row** for that
   slot in `img/oc-photo-credits.csv` — whether it's a brand-new fill or a
   replacement of an existing photo.

4. **Verify** what it printed: dimensions should read `500x500` and size
   should be comfortably under 80KB. If the script warns it's still over
   80KB, open an issue — that would mean the image is unusually noisy and
   needs a lower starting quality or a different crop.

5. **View the installed result** (`img/<slot>.jpg`) to confirm the crop looks
   right — don't skip this, it's the only way to catch a bad crop.

6. **If the photo content no longer matches its caption** (e.g. the new
   ingredients photo doesn't show the full ingredient list the original did,
   or shows something more/different), update the `RightCaption={...}` (or
   `LeftCaption={...}`) text in that same `\SideBySide[...]` line in the
   chapter `.tex` file.

7. **Regenerate the Photo Credits chapter:**

   ```bash
   python3 tools/gen_photocredits.py
   ```

   This rebuilds `tex/oc-photocredits.tex` from scratch from the current CSV
   and the `\SideBySide` lines across all mainmatter chapters (it reads the
   chapter include list straight out of `makeoldcookbook.tex`, so it stays
   correct even if chapters are added/removed/reordered later). Always run
   this after touching the CSV, even for a single-photo swap — it's cheap and
   keeps the printed credits chapter from drifting out of sync.

8. **Rebuild and sanity-check:**

   ```bash
   xelatex -interaction=nonstopmode makeoldcookbook.tex > /tmp/xelatex.log 2>&1
   grep -c "^!" /tmp/xelatex.log        # compare to the known pre-existing
                                        # font-loading-error baseline, not to 0
   grep -i "img/oc-" /tmp/xelatex.log | grep -iE "not found|missing|error"
                                        # must be empty
   ```

   This repo has a long-standing, unrelated font-loading issue (Cardo/Mali/
   Lato/Adobe Garamond `.ttf`s not loading under `xelatex` on this machine)
   that produces a large, constant number of `! Font ... not loadable`
   errors on every build — that's expected and not something to fix as part
   of a photo swap. What matters is that the error count doesn't *grow*
   beyond that baseline, and that no `img/oc-*` file is reported missing.

## Reference: the two tools

- `tools/process_photo.py <source> <slot> --status ... --source-url ...
  --author ... --licence ... --licence-url ... [--notes ...] [--box L,T,R,B]`
  — one image in, `img/<slot>.jpg` + a CSV row out.
- `tools/gen_photocredits.py` — rebuilds `tex/oc-photocredits.tex` from
  `img/oc-photo-credits.csv` + the chapter files. No arguments.

Both scripts only touch `img/`, `img/oc-photo-credits.csv`, and
`tex/oc-photocredits.tex` — never `cb-*` files, and never any other chapter
file except the one caption edit in step 6 above, which you do by hand.
