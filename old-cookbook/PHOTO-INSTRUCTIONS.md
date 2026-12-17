# Instructions: find, download and link photos for the old cookbook

Read this whole file before starting. It is written for a Claude session running on
the cookbook owner's Mac, inside the cookbook folder (the folder that contains
`makeoldcookbook.tex`, `cb-preamble.tex`, `tex/` and `img/`).

## 1. The task in one paragraph

Each of the 190 recipes in the old cookbook (`makeoldcookbook.tex` → `tex/oc-chapter*.tex`)
ends with a `\SideBySide` command that shows two photos. Right now both are grey
placeholder JPEGs that say **PHOTO NEEDED**. Replace each placeholder with a real photo:

| File | What it should show | Caption in the .tex |
|---|---|---|
| `img/<base>.jpg` | the **finished dish**, served | the recipe name (already set) |
| `img/<base>-ingredients.jpg` | the **raw ingredients**, or the dish being made | `Ingredients` (change it if the photo shows something else, see §5) |

The images are already linked by file name, so for most recipes you only need to put
a correctly named JPEG in `img/`. You edit `.tex` files only to fix a caption, to
record photo credits (§6), or when a recipe keeps a placeholder (§7).

## 2. Ground rules

1. **This is a private family collection** (shared only with family and friends, not
   published or sold). Within that scope, use images in this order of preference:
   1. **Openly licensed images.** Try these first: **Wikimedia Commons**,
      **Openverse** (`https://api.openverse.org/v1/images/?q=...`, no API key needed),
      **Unsplash**, **Pexels**, and **Google Images with the Creative Commons filter**
      (Tools → Usage rights → Creative Commons licenses; in a URL, add `&tbm=isch&tbs=sur:cl`).
   2. **Any other web image** (normal Google Images search, recipe blogs and so on), as a
      fallback when nothing suitable turns up in step 1. Mark these `web` in the credits CSV
      (§6), so they can be found and replaced if the book is ever shared more widely.
   - In every case, skip images with watermarks, visible logos or text, or people's faces,
     and skip anything from paid stock-photo sites (Getty, Shutterstock, Adobe Stock and similar).
2. **Record every image's source** in `img/oc-photo-credits.csv` (§6). CC BY and CC BY-SA
   images require a credit; for the others it is good practice and makes replacing them easy.
3. **No people's faces**, no brand logos or packaging, no text or watermarks in the frame.
4. **Never touch files that do not start with `oc-`.** The `cb-*` files and images belong to
   the new cookbook.
5. **Work in batches, one chapter at a time,** and keep `img/oc-photo-credits.csv` up to date
   after each image, so the work can be resumed if the session stops.
6. Ask the owner before deleting anything or changing recipe text. Captions and the credits
   page are the only text changes you should make.

## 3. Image specifications

- JPEG, **500 × 500 pixels**, square, center-cropped. Quality about 75; aim for **under 80 KB**.
- sRGB colour, no EXIF location data (resizing with the commands below strips most metadata).
- Name exactly as in the manifest (§8): `img/<base>.jpg` and `img/<base>-ingredients.jpg`,
  lower-case, `.jpg` extension (not `.jpeg`, not `.png`).
- Overwrite the placeholder that has the same name. Do not leave extra copies in `img/`;
  keep downloaded originals in a scratch folder outside the book, for example `~/cookbook-photo-downloads/`.

### Resizing on macOS

Prefer ImageMagick if it is installed (`brew install imagemagick`; ask the owner before installing):

```sh
magick "$SRC" -auto-orient -resize 500x500^ -gravity center -extent 500x500 \
       -strip -colorspace sRGB -quality 75 "img/$NAME.jpg"
```

Without ImageMagick, use the built-in `sips` (center crop to a square, then resize):

```sh
w=$(sips -g pixelWidth  "$SRC" | awk '/pixelWidth/{print $2}')
h=$(sips -g pixelHeight "$SRC" | awk '/pixelHeight/{print $2}')
s=$(( w < h ? w : h ))
sips -s format jpeg "$SRC" --out /tmp/oc-tmp.jpg >/dev/null
sips --cropToHeightWidth $s $s /tmp/oc-tmp.jpg >/dev/null
sips -z 500 500 -s formatOptions 75 /tmp/oc-tmp.jpg --out "img/$NAME.jpg" >/dev/null
```

Check the result: `sips -g pixelWidth -g pixelHeight img/$NAME.jpg` should report 500 × 500.
Look at the image too (open it, or read it if you can view images) to make sure the crop
did not cut off the food.

## 4. Finding the right photo

- **Finished dish.** Search the dish name first, then the English description: for
  example "adai dosa", then "lentil rice pancake". Many dishes have Wikimedia Commons
  categories (for example *Category:Sambar*, *Category:Idli*, *Category:Rasam*,
  *Category:Biryani*). The photo must actually show this dish; a generic "Indian curry"
  photo is not acceptable for a specific recipe. For a variant such as Tomato Rice (Baked),
  a good photo of the dish family is fine.
- **Ingredients.** Ideally a photo of the raw ingredients together. If there isn't one, use
  a clear photo of the one or two most characteristic ingredients from the "Key ingredients"
  column (for example tamarind and toor dhal for sambar, aval/poha for aval dosai), or a
  photo of the dish being made (batter on a griddle, tempering in a pan). Then change the
  caption (§5).
- Prefer bright, appetizing, well-lit photos taken from above or at 45°, with plain
  backgrounds, so the book looks consistent.
- Spend a few queries on the open sources first. If none fits, do a normal Google Images
  search and take the best clear, unwatermarked photo of the right dish.
- If even that turns up nothing suitable (for a dish that is genuinely obscure), leave the placeholder, set the status to `needs-photo` in the
  credits CSV, and move on (§7).

## 5. Editing captions (only when needed)

The command at the end of each recipe looks like this:

```latex
\SideBySide[LeftCaption={Adai}, RightCaption={Ingredients}]{oc-adai}{oc-adai-ingredients}
```

- If the right-hand photo is not the full set of ingredients, change `RightCaption` to say
  what it shows: `RightCaption={Tamarind and toor dhal}` or `RightCaption={Spreading the batter}`.
- Leave `LeftCaption` and the two file names alone.
- Keep captions short (under about 35 characters) so they fit on one line.

## 6. Photo credits

Create `img/oc-photo-credits.csv` (UTF-8) with this header and one row per image file:

```
file,status,source_url,author,licence,licence_url,notes
oc-adai.jpg,done,https://commons.wikimedia.org/wiki/File:Adai.jpg,Jane Doe,CC BY-SA 4.0,https://creativecommons.org/licenses/by-sa/4.0/,
oc-adai-ingredients.jpg,needs-photo,,,,,"no suitable image found"
```

`status` is one of `done` (openly licensed), `web` (fallback web image; fill in `source_url`
and put the website name in `author` if the photographer is unknown, and set `licence` to
`unknown`), `needs-photo`, or `owner-photo` (the owner will supply a photo).

When all chapters are finished, generate a credits page from the CSV:

1. Write `tex/oc-photocredits.tex` containing `\chapter*{Photo Credits}`, then
   `\addcontentsline{toc}{chapter}{Photo Credits}`, then one line per `done` image in a
   `description` list for every `done` and `web` image: the recipe name, "dish" or
   "ingredients", the author or website, the licence (omit it if unknown), and the source URL in `\url{...}`. (hyperref is already loaded by the preamble,
   so `\url` works.) Escape LaTeX special characters (`& % $ # _ { } ~ ^`) in authors and URLs.
2. In `makeoldcookbook.tex`, add `\include{./tex/oc-photocredits}` right after `\backmatter`
   and before `\CookbookIndex{}`.

## 7. Recipes left without a photo

Leave the placeholder JPEG in place, so the book still builds. Do not remove the `\SideBySide`
line. At the end, give the owner a short list of every `needs-photo` file, grouped by chapter,
so they can take those photos themselves.

## 8. Building and checking

After each chapter, build the book from the cookbook folder:

```sh
xelatex -interaction=nonstopmode makeoldcookbook
makeindex -s cb-idxstyle.ist makeoldcookbook.idx
xelatex -interaction=nonstopmode makeoldcookbook
```

- The build must finish with no `!` errors. `grep -n "^!" makeoldcookbook.log` should print nothing.
- Check that no image is reported missing: `grep -i "not found" makeoldcookbook.log`.
- Open the PDF and page through the chapter to check the photos match their recipes and the
  captions read well.
- Check every image is 500 × 500 and reasonably small:

```sh
for f in img/oc-*.jpg; do
  printf "%s %s\n" "$(sips -g pixelWidth -g pixelHeight "$f" | awk '/pixel/{printf $2" "}')" "$f"
done | grep -v "^500 500 "          # should print nothing
du -ch img/oc-*.jpg | tail -1        # total size; expect roughly 15-30 MB
```

When everything is done, report: how many photos were filled (split into `done` and `web`),
how many are `needs-photo`,
any captions you changed, and confirm the build is clean.

## 9. Manifest

Every recipe, in book order. "Base name" is the file name without `.jpg`: the dish photo
is `<base>.jpg` and the ingredients photo is `<base>-ingredients.jpg`. "Key ingredients"
suggests what to show in the ingredients photo.


### Breakfast (`tex/oc-chapterBreakfast.tex`)

| Base name | Recipe | Key ingredients |
|---|---|---|
| `oc-adai` | Adai (Lentil and Rice Pancakes) | rice, chana dhal, urad dhal, toor dhal, dried red chillies, green chillies |
| `oc-appam` | Appam (Fermented Rice Hoppers) | rice, fenugreek seeds, cooked rice, coconut milk, baking soda |
| `oc-chappathi` | Chappathi (Whole-Wheat Flatbread) | whole-wheat flour |
| `oc-dosai` | Dosai (Fermented Rice and Lentil Crepes) | rice, urad dhal, fenugreek seeds, cooked rice, egg per dosai, onion |
| `oc-masala-dosai` | Masala Dosai (Dosai with Spiced Potato Filling) | potatoes, frozen carrots and peas, mustard seeds, urad dhal, chana dhal, onions |
| `oc-aval-dosai` | Aval Dosai (Rice-Flake Pancakes) | rice, thick aval, yogurt or buttermilk |
| `oc-instant-dosai` | Instant Dosai (All-Purpose Flour Dosai) | all-purpose flour, whole-wheat flour, rice flour, cream of wheat, cream of rice, cumin seeds |
| `oc-idli` | Idli (Steamed Rice Cakes) | rice, urad dhal, cooked rice |
| `oc-rava-idli` | Rava Idli (Cream of Wheat Idli) | urad dhal, cream of wheat |
| `oc-kichadi` | Kichadi (Spiced Rice-Noodle Stir-Fry) | rice sticks, potato, tomato, frozen peas and carrots, green chillies, onion |
| `oc-paratta` | Paratta (Flaky Layered Flatbread) | all-purpose flour |
| `oc-poori` | Poori (Puffed Fried Bread) | all-purpose flour, whole-wheat flour |
| `oc-puttu` | Puttu (Steamed Rice Flour with Coconut) | rice flour, grated coconut, cardamom pods |
| `oc-uppuma` | Uppuma (Savory Semolina Porridge) | cream of wheat, mustard seeds, cashews, split urad dhal, ginger, onion |
| `oc-ven-pongal` | Ven Pongal (Peppery Rice and Moong Dhal) | moong dhal, rice, whole black peppercorns, cashews, cumin seeds |
| `oc-idli-vegetable-sandwich` | Idli Vegetable Sandwich (Vegetable-Stuffed Idli) | rice, urad dhal, cauliflower, carrot, potato, onion |
| `oc-tomato-bread-uppuma` | Tomato Bread Uppuma (Spiced Bread Cubes with Tomato) | slices white bread, mustard seeds, onions, green chillies, garlic, coriander powder |
| `oc-masala-bread` | Masala Bread (Spice-Paste Fried Bread) | grated coconut, pottu kadalai, coriander seeds, poppy seeds, dried red chillies, fresh turmeric |

### Soups (`tex/oc-chapterSoups.tex`)

| Base name | Recipe | Key ingredients |
|---|---|---|
| `oc-new-england-clam-chowder` | New England Clam Chowder — American | bacon, clams, onions, stalks celery, potatoes, bay leaves |
| `oc-sancocho` | Sancocho (Hearty Dominican Meat and Root Vegetable Stew) — Dominican | beef stew meat, goat meat, pork stew meat, chicken, ribs, sausage |
| `oc-italian-chicken-soup` | Italian Chicken Soup (with Sausage, Barley and Lentils) — Italian | chicken, chicken  sausage, onion, garlic, barley, chickpeas |
| `oc-pho-ga` | Pho Ga (Vietnamese Chicken Noodle Soup) — Vietnamese | onions, ginger, chicken, fish sauce, bunch coriander leaves, star anise pods |
| `oc-three-melon-soup` | Three-Melon Soup (Chilled) | honeydew, lime juice, lemon juice, cantaloupe, orange juice, strawberries |

### Vegetables (`tex/oc-chapterVeg.tex`)

| Base name | Recipe | Key ingredients |
|---|---|---|
| `oc-avial` | Avial (Mixed Vegetables in Coconut and Yogurt) | fresh coconut, green chillies, rice, green beans, carrots, cucumbers |
| `oc-beans-poriyal` | Beans Poriyal (Green Beans with Coconut) | green beans, sambar powder, shredded coconut, mustard seeds, urad dhal, onion |
| `oc-broccoli-or-asparagus-kootu` | Broccoli or Asparagus Kootu (Vegetables with Moong Dhal) | green chilli, shredded coconut, cumin seeds, moong dhal, broccoli or asparagus |
| `oc-brussels-sprouts-kootu` | Brussels Sprouts Kootu (Brussels Sprouts with Chana Dhal) | Brussels sprouts, chana dhal, green chillies, cumin powder, mustard seeds, urad dhal |
| `oc-cabbage-poriyal` | Cabbage Poriyal (Cabbage with Dhal and Coconut) | cabbage, green chillies, moong dhal or chana dhal, mustard seeds, urad dhal, onion |
| `oc-cabbage-thoran` | Cabbage Thoran (Cabbage with Peas and Coconut) | cabbage, peas or lima beans, turmeric, mustard seeds, dried red or green chillies, urad dhal |
| `oc-cabbage-rolls` | Cabbage Rolls (Stuffed Cabbage Fritters) | cabbage, leftover curried vegetables or meat, gram flour, chilli powder |
| `oc-carrot-poriyal` | Carrot Poriyal (Stir-Fried Shredded Carrots) | carrots, urad dhal, mustard seeds, onion, green chillies, shredded coconut |
| `oc-carrot-salad` | Carrot Salad | carrots, lime juice, green chillies |
| `oc-cauliflower-poriyal` | Cauliflower Poriyal (Spiced Cauliflower) | cauliflower, urad dhal, mustard seeds, onion, turmeric, coriander powder |
| `oc-cauliflower-fritters` | Cauliflower Fritters (Egg-Battered Cauliflower) | cauliflower, eggs, gram flour, chilli powder |
| `oc-cauliflower-with-egg` | Cauliflower with Egg (Cauliflower Scrambled with Egg) | cauliflower, onion, chilli powder, eggs |
| `oc-stuffed-baby-eggplants` | Stuffed Baby Eggplants (Pan-Fried with Spiced Dhal Stuffing) | coriander seeds, cumin seeds, dried red chillies, chana dhal, onions, eggplants |
| `oc-ennai-kathirikkai-varuval` | Ennai Kathirikkai Varuval (Eggplants Stuffed with Coconut Masala) | chana dhal, coriander seeds, dried red chillies, grated coconut, asafoetida, tamarind paste |
| `oc-paruppu-usili` | Paruppu Usili (Crumbled Spiced Lentils with Cabbage) | cauliflower or cabbage, toor dhal, asafoetida powder, dried red chillies, mustard seeds, urad dhal |
| `oc-potato-fry` | Potato Fry (Spiced Diced Potatoes) | potatoes, mustard seeds, urad dhal, onion, turmeric, chilli powder |
| `oc-potato-poriyal` | Potato Poriyal (Boiled Potatoes with Tempering) | potatoes, cumin seeds, mustard seeds, urad dhal, onion, green chilli |
| `oc-spinach-poriyal` | Spinach Poriyal (Stir-Fried Spinach with Coconut) | spinach, mustard seeds, urad dhal, onion, green chilli, shredded coconut |
| `oc-keerai-masiyal` | Keerai Masiyal (Mashed Spinach) | spinach, tomato, garlic, onion, green chillies, tamarind extract |
| `oc-vegetable-cutlets` | Vegetable Cutlets (Spiced Potato and Vegetable Patties) | potatoes, onion, coriander powder, ground cinnamon, ground cloves, garlic powder |
| `oc-cucumber-kosumalli` | Cucumber Kosumalli (Cucumber and Moong Dhal Salad) | cucumbers, moong dhal, asafoetida, mustard seeds, juice of 1 lemon, coriander leaves |

### Chutneys, Pickles and Pachadis (`tex/oc-chapterDips.tex`)

| Base name | Recipe | Key ingredients |
|---|---|---|
| `oc-coconut-chutney` | Coconut Chutney | coconut, green chillies, coriander leaves, fresh ginger, garlic, mustard seeds |
| `oc-coriander-chutney` | Coriander Chutney (Kothamalli Chutney) | coriander leaves, dried red chillies, asafoetida, urad dhal, shredded coconut, tamarind paste |
| `oc-onion-chutney` | Onion Chutney | onions, dried red chillies, tamarind extract, mustard seeds, urad dhal |
| `oc-sesame-chutney` | Sesame Chutney (Ellu Chutney) | sesame seeds, or 3 dried red chillies, coconut, tamarind paste, garlic, mustard seeds |
| `oc-kothamalli-pudina-thuvayal` | Kothamalli Pudina Thuvayal (Coriander and Mint Relish) | coriander leaves, mint leaves, dried red chillies, tamarind extract, garlic |
| `oc-kathirikkai-thuvayal` | Kathirikkai Thuvayal (Roasted Eggplant Relish) | asafoetida, dried red chillies, urad dhal, eggplant, tamarind paste, coconut |
| `oc-paruppu-thuvayal` | Paruppu Thuvayal (Roasted Lentil Relish) | toor dhal, or 3 dried red chillies, coconut |
| `oc-squash-thuvayal` | Squash Thuvayal (Squash and Coconut Relish) | squash, urad dhal, or 3 dried red chillies, shredded coconut |
| `oc-thengai-pachadi` | Thengai Pachadi (Coconut and Potato in Yogurt) | potato, shredded coconut, green chillies, yogurt, mustard seeds, urad dhal |
| `oc-kathirikkai-pachadi` | Kathirikkai Pachadi (Roasted Eggplant in Yogurt) | eggplant, yogurt, mustard seeds, urad dhal, onion, green chilli |
| `oc-squash-pachadi` | Squash Pachadi (Squash in Tamarind and Coconut) | shredded coconut, mustard seeds, green chillies, rice, tamarind paste |
| `oc-thakkali-pachadi` | Thakkali Pachadi (Tomato and Pea Relish) | tomatoes, frozen peas, turmeric, sambar powder, rice flour, mustard seeds |
| `oc-vengaya-pachadi` | Vengaya Pachadi (Onion Yogurt Raita) | onions, green chilli, tomato, yogurt, coriander leaves |
| `oc-cranberry-pickle` | Cranberry Pickle | cranberries, sesame oil or other vegetable oil, mustard seeds, pinches asafoetida powder, chilli powder, fenugreek seeds |
| `oc-eggplant-pickle` | Eggplant Pickle (Sweet and Sour, with Vinegar) | ginger, head garlic, turmeric, mustard seeds, fenugreek seeds, green chillies |
| `oc-kathirikkai-oorugai` | Kathirikkai Oorugai (Eggplant Pickle in Sesame Oil) | eggplants, sesame oil, mustard seeds, asafoetida powder, chilli powder, tamarind paste |
| `oc-lemon-pickle` | Lemon Pickle (Elumichai Oorugai) | lemons or limes, chilli powder, mustard seeds, fenugreek seeds, asafoetida |
| `oc-vegetable-pickle` | Vegetable Pickle (Mixed Vegetable Oorugai) | green chillies, carrots, green beans, beets, peas, potatoes |
| `oc-thakkali-thokku` | Thakkali Thokku (Tomato Pickle) | fenugreek seeds, curry leaves, tomatoes, asafoetida, chilli powder, jaggery or brown sugar |

### Rice (`tex/oc-chapterRice.tex`)

| Base name | Recipe | Key ingredients |
|---|---|---|
| `oc-plain-rice` | Plain Rice | rice |
| `oc-bisi-bele-bath` | Bisi Bele Bath (Spiced Rice, Lentil and Vegetable Pot) | chana dhal, coriander seeds, dried red chillies, asafoetida, inches cinnamon stick, cloves |
| `oc-coconut-rice` | Coconut Rice (Thengai Sadam) | rice, mustard seeds, urad dhal, chana dhal, cumin seeds, cashews |
| `oc-lemon-rice` | Lemon Rice (Elumichai Sadam) | rice, mustard seeds, urad dhal, chana dhal, cumin seeds, raw cashews |
| `oc-tamarind-rice` | Tamarind Rice (Puliyodarai) | rice, chana dhal, mustard seeds, split urad dhal, curry leaves, dried red chillies |
| `oc-yogurt-rice` | Yogurt Rice (Thayir Sadam) | rice, yogurt, sour cream, mustard seeds, urad dhal, curry leaves |
| `oc-sesame-rice` | Sesame Rice (Ellu Sadam) | rice, sesame seeds, dried red chillies, urad dhal, asafoetida |
| `oc-eggplant-rice` | Eggplant Rice (Vangi Bath) | chana dhal, urad dhal, coriander seeds, dried red chillies, rice, mustard seeds |
| `oc-tomato-rice` | Tomato Rice (Stovetop) | rice, cumin seeds, mustard seeds, chana dhal, onion, tomatoes |
| `oc-tomato-rice-baked` | Tomato Rice (Baked) | or 3 garlic, poppy seeds, coriander powder, ground black pepper, dried red chilli, cinnamon |
| `oc-peas-rice` | Peas Rice (Pattani Sadam) | green chillies, sprigs coriander leaves, basmati rice, coconut milk, fresh peas, onions |
| `oc-ghee-rice` | Ghee Rice (Nei Choru) | basmati rice, cinnamon stick, cloves, cardamom pods, onion, garlic powder |
| `oc-cauliflower-pulav` | Cauliflower Pulav (Spiced Basmati with Cauliflower) | basmati rice, frozen cauliflower, ground black pepper, chilli powder, onions, garlic |
| `oc-vegetable-pulav` | Vegetable Pulav (Spiced Rice with Vegetables) | green chillies, ginger, garlic, cloves, stick cinnamon, poppy seeds |
| `oc-biriyani` | Biriyani (Game Hen, Lamb or Chicken) | basmati rice, saffron, hot milk, yogurt, mint leaves, coriander leaves |
| `oc-chicken-biriyani` | Chicken Biriyani (Coconut Milk Biriyani) | ginger, heads garlic, green chillies, mint leaves, coriander leaves, cashews |
| `oc-chettinad-biriyani` | Chettinad Biriyani (Spiced Coconut Biriyani) | fennel seeds, cinnamon, cloves, cardamom pods, dried red chillies or chilli powder, ginger |
| `oc-meat-biriyani` | Meat Biriyani (Baked Meat and Rice) | meat, yogurt, pieces cinnamon stick, bay leaves, cardamom pods, cloves |

### Stews (`tex/oc-chapterStews.tex`)

| Base name | Recipe | Key ingredients |
|---|---|---|
| `oc-sambar` | Sambar (Lentil and Vegetable Stew) | tamarind, toor dhal, turmeric, mustard seeds, fenugreek seeds |
| `oc-coconut-sambar` | Coconut Sambar (Sambar with Roasted Coconut Masala) | shredded coconut, coriander seeds, chana dhal, fenugreek seeds, dried red chillies, asafoetida |
| `oc-tomato-and-carrot-sambar` | Tomato and Carrot Sambar | toor dhal, tamarind, tomatoes, carrot, onion, mustard seeds |
| `oc-tomato-rasam` | Tomato Rasam (Peppery Tomato Broth) | toor dhal, mustard seeds, dried red chilli, cumin seeds, black pepper, curry leaves |
| `oc-tamarind-tomato-rasam` | Tamarind-Tomato Rasam (Garlic Rasam) | tamarind, toor dhal, ground black pepper, cumin seeds, garlic |
| `oc-lemon-rasam` | Lemon Rasam | toor dhal, turmeric, mustard seeds, ginger, green chillies, tomatoes |
| `oc-mor-kulambu` | Mor Kulambu (Buttermilk Stew with Vegetables) | cumin seeds, toor dhal or chana dhal, rice, grated coconut, green chilli, cucumber |
| `oc-milagu-kulambu` | Milagu Kulambu (Black Pepper Stew) | dried red chilli, whole black peppercorns, fenugreek seeds, toor dhal, shredded coconut, tamarind paste |
| `oc-vathal-kulambu` | Vathal Kulambu (Tamarind Stew with Sun-Dried Vegetables) | tamarind, dried vegetables, mustard seeds, chana dhal, curry leaves |
| `oc-eggplant-puli-kulambu` | Eggplant Puli Kulambu (Eggplant in Tamarind Gravy) | dried red chillies, coriander seeds, cumin seeds, turmeric, shredded coconut, tamarind |
| `oc-paruppu-urundai-kulambu` | Paruppu Urundai Kulambu (Lentil Dumplings in Tamarind Gravy) | toor dhal, dried red chillies, tamarind, mustard seeds, split urad dhal |
| `oc-paruppu` | Paruppu (Plain Dhal) | toor dhal, turmeric, asafoetida powder, mustard seeds, urad dhal, green chilli |
| `oc-keerai-mor-kootu` | Keerai Mor Kootu (Spinach in Spiced Yogurt) | spinach or mustard greens, grated coconut, turmeric, rice, dried red chilli, cumin seeds |
| `oc-ennai-kathirikkai` | Ennai Kathirikkai (Stuffed Eggplant in Tamarind Sauce) | chana dhal, urad dhal, coconut, dried red chillies, asafoetida powder, dried curry leaves |
| `oc-thakkali-curry` | Thakkali Curry (Tomatoes in Coconut Milk) | tomatoes, onion, mustard seeds, urad dhal, thick coconut milk, chilli powder |
| `oc-mushroom-kurma` | Mushroom Kurma (Vegetables in Coconut-Spice Gravy) | coriander seeds, cashews, chana dhal, or 3 dried red chillies, cinnamon, or 5 cardamom pods |
| `oc-potato-curry` | Potato Curry (Potato and Pea Masala) | mustard seeds, green chillies, ginger, onions, potatoes, green peas |
| `oc-chole` | Chole (Punjabi Chickpea Curry) | mustard seeds, cumin seeds, onion, tomatoes, ground coriander, ground cumin |
| `oc-kondakadalai-curry` | Kondakadalai Curry (Chickpeas with Onion-Chilli Paste) | dried chickpeas, turmeric, ginger, dried red chillies, coriander seeds, masala powder |
| `oc-chickpea-and-potato-curry` | Chickpea and Potato Curry | mustard seeds, onion, green chillies, garlic, ginger, turmeric |

### Meat and Eggs (`tex/oc-chapterMeat.tex`)

| Base name | Recipe | Key ingredients |
|---|---|---|
| `oc-kozhi-kulambu` | Kozhi Kulambu (Chicken Curry in Coconut Milk) | chicken, cashews, cumin seeds, coriander seeds, whole black peppercorns, dried red chillies |
| `oc-beef-vindaloo` | Beef Vindaloo (Goan Vinegar and Spice Curry) | dried red chillies, cumin seeds, mustard seeds, turmeric, curry powder, black peppercorns |
| `oc-mutton-curry` | Mutton Curry (Goat or Lamb with Potatoes and Yogurt) | mutton, dried red chillies, coriander seeds, cumin seeds, turmeric, onions |
| `oc-pork-curry` | Pork Curry (Pork in Saffron-Yogurt Masala) | pork, cardamom pods, cinnamon stick, cloves, black peppercorns, coriander seeds |
| `oc-pork-or-lamb-curry` | Pork or Lamb Curry (Fennel and Coconut Masala) | poppy seeds, fennel seeds, cloves, shredded coconut, onion, ginger |
| `oc-kheema` | Kheema (Spiced Ground Meat with Peas) | onion, cumin powder, turmeric, ginger powder, ground black pepper, garlic powder |
| `oc-masala-meat-fry` | Masala Meat Fry (Pepper-Cumin Beef Fry) | whole peppercorns, whole cumin seeds, stewing beef, turmeric, onions |
| `oc-meat-fry` | Meat Fry (Dry-Cooked Spiced Meat) | meat, onions, chilli powder, coriander powder, cumin powder, turmeric |
| `oc-lamb-meatballs` | Lamb Meatballs (Kola Urundai) | ground lamb, green chillies, fresh ginger, garlic, pottu kadalai, onion |
| `oc-lamb-kebab` | Lamb Kebab (Lamb and Chana Dhal Patties) | lamb, chana dhal, onion, green chillies, yogurt, chilli powder |
| `oc-tandoori-chicken` | Tandoori Chicken (Spiced and Vinegar-Marinated) | chicken, garlic, ginger, cloves, cinnamon, black peppercorns |
| `oc-tandoori-chicken-yogurt` | Tandoori Chicken (Yogurt-Marinated) | chicken, lemon juice, coriander leaves, garlic, ginger, cloves |
| `oc-egg-curry` | Egg Curry (Eggs in Coconut Gravy) | onion, chilli powder, cumin powder, coriander powder, thick coconut milk, turmeric |
| `oc-egg-and-potato-curry` | Egg and Potato Curry | coriander seeds, grated coconut, dried red chilli, turmeric, garlic, ginger |

### Fish and Seafood (`tex/oc-chapterFish.tex`)

| Base name | Recipe | Key ingredients |
|---|---|---|
| `oc-meen-kulambu` | Meen Kulambu (Tamarind Fish Curry) | tamarind, sesame oil, fenugreek seeds, fennel seeds, cumin seeds |
| `oc-meen-kulambu-with-ground-masala` | Meen Kulambu with Ground Masala (Fish in Roasted Tomato-Coconut Gravy) | sesame oil, black pepper, cumin seeds, garlic cloves, shallots or onions, tomatoes |
| `oc-simple-fish-curry` | Simple Fish Curry (One-Pot Tamarind Fish) | tamarind, coriander seeds, dried red chillies, shredded coconut, cumin seeds |
| `oc-eral-kulambu` | Eral Kulambu (Shrimp in Tomato and Coconut Milk) | shrimp, lemon juice, turmeric, chilli powder, sesame oil, green chillies |
| `oc-eral-puli-kulambu` | Eral Puli Kulambu (Spicy, Tart Shrimp Curry) | shrimp, tamarind, sesame oil, mustard seeds, fenugreek seeds |
| `oc-shrimp-masala-fry` | Shrimp Masala Fry | shrimp, onions, green chillies, tomatoes, turmeric |
| `oc-meen-varuval` | Meen Varuval (Pan-Fried Spiced Fish) | fish, lemon juice, chilli powder, turmeric, cumin powder, coriander powder |
| `oc-fish-cutlets` | Fish Cutlets (Spiced Fish and Potato Croquettes) | mackerel or salmon, onion, mashed boiled potatoes, lemon juice, chilli powder, ground black pepper |

### Snacks (`tex/oc-chapterSnacks.tex`)

| Base name | Recipe | Key ingredients |
|---|---|---|
| `oc-bajji` | Bajji (Vegetable Fritters) | gram flour, rice flour, chilli powder, asafoetida powder, baking soda, onions |
| `oc-bonda` | Bonda (Spiced Potato Fritters) | gram flour, baking soda, potatoes, urad dhal, mustard seeds, ginger |
| `oc-uppu-cheedai` | Uppu Cheedai (Crisp Rice-Flour Balls) | rice flour, urad dhal flour, shredded coconut, asafoetida powder, cumin seeds |
| `oc-quick-cheedai` | Quick Cheedai (Semolina and Rice-Flour Balls) | rice flour, cream of wheat, Bisquick mix, shredded coconut, asafoetida powder, cumin seeds |
| `oc-kara-boondi` | Kara Boondi (Crisp Spiced Gram-Flour Pearls) | gram flour, rice flour, chilli powder |
| `oc-kara-sev` | Kara Sev (Spiced Gram-Flour Sticks) | gram flour, rice flour, ground black pepper, garlic powder, chilli powder |
| `oc-omapodi` | Omapodi (Fine Gram-Flour Noodles) | gram flour |
| `oc-mixture` | Mixture (Savoury Snack Mix) | chana dhal, curry leaves, kara boondi, omapodi, peanuts |
| `oc-murukku` | Murukku (Rice and Lentil Spirals) | rice flour, urad dhal flour, sesame seeds |
| `oc-pakkoda` | Pakkoda (Onion and Cashew Fritters) | gram flour, rice flour, ginger, green chillies, onions, cashews |
| `oc-ribbon-pakkoda` | Ribbon Pakkoda (Spiced Gram-Flour Ribbons) | gram flour, rice flour, chilli powder, fennel seeds, curry leaves, shortening |
| `oc-masala-vadai` | Masala Vadai (Lentil Fritters with Onion) | chana dhal, urad dhal, yellow split peas, asafoetida, onions, green chillies |
| `oc-cabbage-vadai` | Cabbage Vadai (Cabbage and Lentil Fritters) | rice, chana dhal, urad dhal, split moong dhal, green chillies, onion |
| `oc-aval-vadai` | Aval Vadai (Rice-Flake and Potato Patties) | aval, potatoes, roasted peanuts, gram flour, grated coconut, green chillies |
| `oc-vegetable-samosas` | Vegetable Samosas | all-purpose flour, mustard seeds, onion, green chillies, fresh ginger, turmeric |
| `oc-meat-samosas` | Meat Samosas (with Egg-Roll Wrappers) | ground beef, cabbage, coriander powder, cumin powder, chilli powder, ginger powder |
| `oc-vadagam` | Vadagam (Sun-Dried Rice Crisps) | green chillies, asafoetida, tapioca pearls, rice flour, lime juice |

### Desserts (`tex/oc-chapterDessert.tex`)

| Base name | Recipe | Key ingredients |
|---|---|---|
| `oc-payasam` | Payasam (Vermicelli and Tapioca Pudding) | vermicelli, raisins, cashews, small tapioca pearls, milk, drops rose essence |
| `oc-carrot-payasam` | Carrot Payasam (Carrot Milk Pudding) | carrots, milk, can  evaporated milk, raisins, cashews, drops rose essence |
| `oc-aval-payasam` | Aval Payasam (Beaten-Rice Milk Pudding) | aval, milk, cashews, cardamom pods |
| `oc-sakkarai-pongal` | Sakkarai Pongal (Sweet Rice and Moong Dhal) | moong dhal, rice, grated coconut, cashews, raisins, brown sugar |
| `oc-basundi` | Basundi (Thickened Sweet Milk with Nuts) | almonds, cashews, pistachios, milk, drop yellow food coloring, ground cardamom |
| `oc-basundi-with-cream` | Basundi with Cream (Reduced Half-and-Half Pudding) | half-and-half, saffron, pistachios, cashews, almonds, cardamom pods |
| `oc-badam-kheer` | Badam Kheer (Almond Milk Pudding) | blanched almonds, milk, saffron, pistachios, cashews, cardamom pods |
| `oc-gulab-jamun` | Gulab Jamun (Fried Milk Balls in Rose Syrup) | dry milk powder, Bisquick mix, self-rising flour, whole milk, rose water |
| `oc-rasagulla` | Rasagulla (Cheese Balls in Syrup) | milk, juice of 1 lemon, cardamom seeds |
| `oc-rasamalai` | Rasamalai (Baked Ricotta in Sweet Cream) | ricotta cheese, half-and-half, rose water, cardamom pods, pistachios, saffron |
| `oc-ricotta-cheesecake` | Ricotta Cheesecake (Quick Kalakand) | ricotta cheese, ricotta-container measure  sugar, ricotta-container measure  dry milk powder, ground cardamom |
| `oc-ricotta-burfi` | Ricotta Burfi (Milk Fudge with Coconut) | ricotta cheese, grated coconut, dry milk powder, ground cardamom, drops food coloring |
| `oc-milk-burfi` | Milk Burfi (Milk Powder Fudge) | milk, unsalted almonds or cashews, drops food coloring, dry milk powder, ground cardamom, saffron |
| `oc-almond-burfi` | Almond Burfi (Badam Burfi) | almonds, milk |
| `oc-almond-burfi-with-almond-flour` | Almond Burfi with Almond Flour (Quick Badam Burfi) | blanched almonds, ground cardamom, drops food coloring |
| `oc-cashew-burfi` | Cashew Burfi (Kaju Burfi) | raw cashews, milk, ground cardamom |
| `oc-flour-burfi` | Flour Burfi (Maida or Besan Burfi) | all-purpose flour, drop food coloring |
| `oc-coconut-burfi` | Coconut Burfi (Thengai Burfi) | fresh grated coconut, ground cardamom |
| `oc-coconut-chocolate-burfi` | Coconut Chocolate Burfi | grated coconut, almonds, Ovaltine, dry milk powder, sweetened condensed milk |
| `oc-mysore-pak` | Mysore Pak (Gram-Flour and Ghee Fudge) | gram flour |
| `oc-carrot-halva` | Carrot Halva (Gajar Halwa) | milk, carrots, ground cardamom, almonds or pistachios |
| `oc-baked-carrot-halva` | Baked Carrot Halva (for a Crowd) | carrots, nuts, milk, ground cardamom |
| `oc-beet-halva` | Beet Halva (Beetroot Halwa) | beets, ricotta cheese, unsalted butter |
| `oc-cashew-halva` | Cashew Halva (Kaju Halwa) | raw cashews, about 1/2 cup milk, unsalted butter |
| `oc-wheat-halva` | Wheat Halva (Godhumai Halwa) | cracked wheat, drops yellow food coloring, cashews |
| `oc-kesari` | Kesari (Saffron-Colored Semolina Sweet) | cream of wheat, cashews, raisins, drops yellow food coloring, ground cardamom |
| `oc-rava-laddu` | Rava Laddu (Semolina Balls) | cream of wheat, ground cardamom, cashews, raisins |
| `oc-boondi-laddu-sweet` | Boondi Laddu Sweet (Sweet Boondi) | drops yellow food coloring, cardamom pods, saffron, gram flour, rice flour, baking soda |
| `oc-badusha` | Badusha (Glazed Flaky Pastries) | all-purpose flour, baking soda, yogurt |
| `oc-jangiri` | Jangiri (Urad Dhal Swirls in Syrup) | urad dhal, rice, drops yellow food coloring |
| `oc-jangiri-with-yeast` | Jangiri with Yeast (Flour Jalebi) | all-purpose flour, yeast, yogurt, saffron powder, drops food coloring |
| `oc-achu-murukku` | Achu Murukku (Rose Cookies) | rice flour, all-purpose flour, milk or coconut milk |
| `oc-poli` | Poli (Sweet Lentil-Stuffed Flatbread) | all-purpose flour, chana dhal, brown sugar, shredded coconut, cardamom pods |
| `oc-suhiyan` | Suhiyan (Sweet Coconut Fritters) | urad dhal, rice flour, coconut, brown sugar, ground cardamom |
| `oc-coconut-kisses` | Coconut Kisses (Coconut Meringue Drops) | egg whites, vanilla, coconut flakes, crisp rice cereal, candied fruit or M\&M's |
| `oc-custard-bread-pudding` | Custard Bread Pudding (Spiced Egg Custard) | eggs, slices bread, evaporated milk, whole milk, brown sugar, ground cardamom |
| `oc-new-orleans-bread-pudding` | New Orleans Bread Pudding (with Lemon Sauce and Chantilly Cream) — Creole | eggs, vanilla, ground nutmeg, ground cinnamon, milk, very stale French bread |

### Drinks (`tex/oc-chapterDrinks.tex`)

| Base name | Recipe | Key ingredients |
|---|---|---|
| `oc-mango-fruit-punch` | Mango Fruit Punch | canned mango pulp, Hawaiian Punch, frozen lemonade concentrate, crushed pineapple, orange sherbet, 7-Up |
| `oc-lime-sherbet-punch` | Lime Sherbet Punch | lime sherbet, crushed pineapple, ginger ale, 7-Up, orange slices |
| `oc-apple-cider-punch` | Apple-Cider Punch (with Whiskey) | apple cider, orange juice, ginger ale, lemon juice, whiskey, oranges |

### From Other Kitchens (`tex/oc-chapterInternational.tex`)

| Base name | Recipe | Key ingredients |
|---|---|---|
| `oc-moussaka` | Moussaka (Baked Eggplant and Lamb) — Greek | eggplant, onions, ground lamb, tomatoes, white wine or vermouth, dried herbs |
| `oc-balsamic-chicken` | Balsamic Chicken (Braised with Vegetables and Dried Fruit) — Italian | chicken, strips bacon, balsamic vinegar, wine vinegar, onions, carrots |
| `oc-hummus` | Hummus (Chickpea and Tahini Dip) — Middle Eastern | tahini, lemon juice, garlic, olive oil, chickpeas |
| `oc-cauliflower-gratin` | Cauliflower Gratin (with Tomato and Goat Cheese) — French | cauliflower, olive oil, onion, garlic, chopped tomatoes, ground cinnamon |
| `oc-spaghetti-squash-with-lemongrass-beef` | Spaghetti Squash with Lemongrass Beef — Vietnamese-inspired | beef, garlic, ginger, soy sauce, honey, lemongrass |
| `oc-jambalaya` | Jambalaya (Creole Rice with Shrimp, Chicken and Sausage) — Creole | shrimp, boneless chicken, onion, green bell pepper, stalks celery, garlic |

### Seasonings (`tex/oc-chapterSeasonings.tex`)

| Base name | Recipe | Key ingredients |
|---|---|---|
| `oc-dosai-podi` | Dosai Podi (Spice Powder for Idli and Dosai) | urad dhal, chana dhal, dried red chillies, asafoetida, sesame seeds |
| `oc-thengai-podi` | Thengai Podi (Coconut Spice Powder) | coconut flakes, dried red chillies, mustard seeds, urad dhal, asafoetida |
| `oc-paruppu-podi` | Paruppu Podi (Lentil Powder for Rice) | chana dhal, urad dhal, toor dhal, sesame seeds, dried red chillies |
| `oc-creole-seasoning` | Creole Seasoning — Creole | paprika, garlic powder, ground black pepper, onion powder, cayenne pepper, dried oregano |

_190 recipes, 380 image files._
