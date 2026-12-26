"""Write the judged recipe text to entry.txt in the output directory.

The recipe is a 100 g inspired-by Black Opium EDP: 18 g of fragrance
oils (18% load) in 82 g of perfumer's alcohol, coffee kept dark and
bitter ahead of the vanilla.

Before writing, the text is checked against the brief it answers: the
1-1000 character gate, all eight named notes, and the gram/percent
arithmetic (oils subtotal, alcohol, total, load). A failed check raises
instead of emitting a recipe that would not pass the gate. The file is
written to a temporary name and renamed into place, so the judged file
is never seen half-written.
"""

import os
import re

RECIPE = """Black Coffee, No Sugar — 100 g Black Opium-inspired EDP, bitter first, sweet second.
Cosmetic-grade fragrance oils only, never food flavouring; stay under each supplier's IFRA maximum for leave-on use. Gloves on, window open.
Weigh into glass: black coffee 5 g (5%), vanilla 4.5 g (4.5%), jasmine 2 g (2%), orange blossom 1.5 g (1.5%), pear 1.5 g (1.5%), pink pepper 0.5 g (0.5%), patchouli 2 g (2%), cedar 1 g (1%). Oils subtotal 18 g; add 82 g perfumer's alcohol. Check: 18+82=100 g, 18% load.
Order: patchouli and cedar first, then coffee and vanilla, florals and pear next, pink pepper last so its sparkle survives. Top with alcohol, cap, swirl gently, never shake hard.
Macerate 4 weeks in a dark cupboard, swirling daily week one, then rest 1 week to cure. Cloudy? Chill overnight, coffee-filter once. Label name and date.
Paper-strip test: bitter coffee up front, vanilla warmth behind, florals a whisper. Patch-test a drop on the inner forearm; wait 24 hours, wear only if skin stays calm."""

NOTES = (
    "black coffee",
    "vanilla",
    "jasmine",
    "orange blossom",
    "pear",
    "pink pepper",
    "patchouli",
    "cedar",
)

TOTAL_G = 100.0
ALCOHOL_G = 82.0


def check_recipe(text):
    """Raise ValueError unless the recipe satisfies the brief's gate."""
    if not 1 <= len(text) <= 1000 or not text.strip():
        raise ValueError("recipe outside the 1-1000 character gate")
    lowered = text.lower()
    missing = [note for note in NOTES if note not in lowered]
    if missing:
        raise ValueError("recipe is missing notes: %s" % ", ".join(missing))
    weighed = re.findall(r"(\d+(?:\.\d+)?) g \((\d+(?:\.\d+)?)%\)", text)
    if len(weighed) != len(NOTES):
        raise ValueError("expected one gram/percent pair per note")
    oils_g = sum(float(grams) for grams, _ in weighed)
    oils_pct = sum(float(pct) for _, pct in weighed)
    if abs(oils_g + ALCOHOL_G - TOTAL_G) > 1e-9:
        raise ValueError("oils plus alcohol do not total the batch")
    if abs(oils_pct - oils_g / TOTAL_G * 100) > 1e-9:
        raise ValueError("percents do not match the gram weights")
    for grams, pct in weighed:
        if abs(float(pct) - float(grams) / TOTAL_G * 100) > 1e-9:
            raise ValueError("a note's percent does not match its grams")


def main():
    check_recipe(RECIPE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as fh:
        fh.write(RECIPE)
    os.chmod(tmp_path, 0o644)
    os.replace(tmp_path, path)


if __name__ == "__main__":
    main()
