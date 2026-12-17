#!/usr/bin/env python3
"""Convert the compact recipe source files (src/*.txt) into makecookbook-style
LaTeX chapter files (tex/oc-chapter*.tex), plus a change log and placeholder
photos.

Source format (one file per chapter):
    chapter: Title
    file: oc-chapterName           (output file name, without .tex)
    intro: Chapter introduction text (one line)

    # Recipe Name (Explanation)
    yield: 8 pancakes              -> Yield={Yield: 8 pancakes}
    equipment: Pressure cooker     -> Equipment={...}
    cuisine: Greek                 -> Cuisine={...}
    story: One-line story/heads-up -> \\RecipeStory{...}
    photo: slug                    -> override photo file base name
    ? change note                  -> goes to CHANGES.md only
    ## Section title               -> new \\ListIngredientsAndSteps[Section title]
    ##                             -> new untitled list
    ! Sub heading                  -> \\IngredientsSubHeading[1]{Sub heading}
    >>                             -> switch from ingredients to steps
    tip: text                      -> Tip box ("Note")
    opt: text                      -> ChefNotes box ("Options")
Every other non-blank line is one ingredient or one step.
"""
import re, sys, os, glob, json

UNIT_MACROS = [  # (regex for the word, macro)
    (r"Tbsp\.?", r"\Tbl"),
    (r"tsp\.?", r"\tsp"),
    (r"lbs?\.?", r"\Pd"),
    (r"oz\.?", r"\Ounce"),
]

def qty_value(txt):
    """Return the numeric value of the quantity just before a unit, or None."""
    m = re.search(r"(\d+)\s+(\d+)/(\d+)\s*$", txt)
    if m:
        return int(m.group(1)) + int(m.group(2)) / int(m.group(3))
    m = re.search(r"(\d+)/(\d+)\s*$", txt)
    if m:
        return int(m.group(1)) / int(m.group(2))
    m = re.search(r"(\d+(?:\.\d+)?)\s*$", txt)
    if m:
        return float(m.group(1))
    return None

def f_to_c(f):
    c = (f - 32) * 5 / 9
    return int(5 * round(c / 5))

def texify(s):
    """Apply cookbook macro conventions to a line of text."""
    # straight double quotes -> TeX quotes
    s = re.sub(r'"([^"]*)"', r"``\1''", s)
    # escapes
    s = re.sub(r"(?<!\\)%", r"\\%", s)
    s = re.sub(r"(?<!\\)&", r"\\&", s)
    # temperatures: 350F -> 350°F (175°C)
    s = re.sub(r"\b(\d{3})F\b",
               lambda m: f"{m.group(1)}\\Degrees[]F ({f_to_c(int(m.group(1)))}\\Degrees[]C)", s)
    # numeric ranges 15-20 -> 15--20
    s = re.sub(r"(\d)-(\d)", r"\1--\2", s)
    # units (needs plural decision from preceding text)
    for word, macro in UNIT_MACROS:
        out, pos = [], 0
        for m in re.finditer(r"(?<![\\\w])" + word + r"(?![\w])", s):
            before = s[:m.start()]
            v = qty_value(before.replace("--", " to ").split(" to ")[-1]) if before else None
            plural = v is not None and v > 1
            out.append(s[pos:m.start()])
            out.append(macro + ("[s]" if plural else "[]"))
            pos = m.end()
        out.append(s[pos:])
        s = "".join(out)
    # fractions: a/b followed by space -> \fr a/b<space>; otherwise \frx a/b<space>
    def frac(m):
        a, b, nxt = m.group(1), m.group(2), m.group(3)
        if nxt == " ":
            return f"\\fr{a}/{b} "
        return f"\\frx{a}/{b} {nxt}"
    s = re.sub(r"(?<![\w\\/])(\d+)/(\d+)( |[^\d]|$)", frac, s)
    return s

def slugify(name):
    base = name.split(" (")[0]
    s = re.sub(r"[^a-z0-9]+", "-", base.lower()).strip("-")
    return "oc-" + s

class Recipe:
    def __init__(self, name):
        self.name = name
        self.meta = {}
        self.notes = []
        self.blocks = []  # list of ("list", title, ingredients, steps) or ("tip"|"opt", text)
        self.cur = None
        self.mode = "ing"

    def new_list(self, title):
        self.cur = ["list", title, [], []]
        self.blocks.append(self.cur)
        self.mode = "ing"

    def add_line(self, line):
        if self.cur is None:
            self.new_list(None)
        if line == ">>":
            self.mode = "steps"
            return
        if self.mode == "ing":
            self.cur[2].append(line)
        else:
            self.cur[3].append(line)

def parse(path):
    chap = {"recipes": []}
    r = None
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip("\n").strip()
        if not line:
            continue
        if r is None and re.match(r"^(chapter|file|intro):", line):
            k, v = line.split(":", 1)
            chap[k] = v.strip()
            continue
        if line.startswith("# "):
            r = Recipe(line[2:].strip())
            chap["recipes"].append(r)
            continue
        m = re.match(r"^(yield|equipment|cuisine|story|photo):\s*(.*)$", line)
        if m and r is not None and not r.blocks:
            r.meta[m.group(1)] = m.group(2)
            continue
        if line.startswith("?"):
            r.notes.append(line[1:].strip())
            continue
        if line.startswith("##"):
            r.new_list(line[2:].strip() or None)
            continue
        m = re.match(r"^(tip|opt):\s*(.*)$", line)
        if m:
            r.blocks.append((m.group(1), m.group(2)))
            r.cur = None
            continue
        r.add_line(line)
    return chap

def render(chap):
    o = []
    o.append(f"\\chapter{{{chap['chapter']}}}")
    if chap.get("intro"):
        o.append("\\ChapterIntro{")
        o.append("  " + texify(chap["intro"]))
        o.append("}")
        o.append("\\FinishChapterIntro{}")
    o.append("")
    for i, r in enumerate(chap["recipes"]):
        if i > 0:
            o.append("\\newpage")
        keys = [f"Name={{{r.name}}}"]
        if "cuisine" in r.meta:
            keys.append(f"Cuisine={{{r.meta['cuisine']}}}")
        if "equipment" in r.meta:
            keys.append(f"Equipment={{{r.meta['equipment']}}}")
        if "yield" in r.meta:
            keys.append(f"Yield={{Yield: {r.meta['yield']}}}")
        o.append("\\RecipeNameAndYield{" + ", ".join(keys) + "}")
        if "story" in r.meta:
            o.append("\\RecipeStory{" + texify(r.meta["story"]) + "}")
        o.append("")
        o.append("\\begin{IngredientsAndSteps}")
        o.append("")
        for b in r.blocks:
            if b[0] == "list":
                _, title, ings, steps = b
                o.append("  \\ListIngredientsAndSteps" + (f"[{title}]" if title else ""))
                o.append("  {")
                for ing in ings:
                    if ing.startswith("! "):
                        o.append(f"    \\IngredientsSubHeading[1]{{{texify(ing[2:])}}}%")
                    else:
                        o.append("    " + texify(ing))
                    o.append("")
                if o[-1] == "":
                    o.pop()
                if o[-1] == "  {":
                    o[-1] = "  {}"
                else:
                    o.append("  }")
                o.append("  {")
                for st in steps:
                    o.append("    " + texify(st))
                    o.append("")
                if o[-1] == "":
                    o.pop()
                o.append("  }")
            else:
                env = "Tip" if b[0] == "tip" else "ChefNotes"
                o.append(f"  \\begin{{{env}}}{{")
                o.append("    " + texify(b[1]))
                o.append(f"  }}")
                o.append(f"  \\end{{{env}}}")
        o.append("\\end{IngredientsAndSteps}")
        o.append("")
        slug = r.meta.get("photo", slugify(r.name))
        short = r.name.split(" (")[0]
        o.append(f"\\SideBySide[LeftCaption={{{short}}}, RightCaption={{Ingredients}}]"
                 f"{{{slug}}}{{{slug}-ingredients}}")
        o.append("")
    return "\n".join(o) + "\n"

def main(srcdir, outdir):
    os.makedirs(os.path.join(outdir, "tex"), exist_ok=True)
    changes, photos = [], []
    for path in sorted(glob.glob(os.path.join(srcdir, "*.txt"))):
        chap = parse(path)
        with open(os.path.join(outdir, "tex", chap["file"] + ".tex"), "w") as f:
            f.write(render(chap))
        changes.append(f"\n## {chap['chapter']}  (`tex/{chap['file']}.tex`)\n")
        for r in chap["recipes"]:
            slug = r.meta.get("photo", slugify(r.name))
            photos.append((slug, r.name, chap["chapter"]))
            if r.notes:
                changes.append(f"\n**{r.name}**\n")
                for n in r.notes:
                    changes.append(f"- {n}")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "changes_body.md"), "w") as f:
        f.write("\n".join(changes) + "\n")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "photos.json"), "w") as f:
        json.dump(photos, f, indent=1)
    print(f"{len(photos)} recipes")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
