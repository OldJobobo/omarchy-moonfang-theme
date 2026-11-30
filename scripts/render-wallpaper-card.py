#!/usr/bin/env python3
"""Render Moonfang's wallpaper folio to wallpapers.png.

Run: python scripts/render-wallpaper-card.py
Optional --display / --italic / --body / --mono arguments pin font files.

Folio XXV of the fenwarden's register: the six wallpapers mounted as plates,
each with its register caption, and a plate register naming the files.
See folio.py for how the book itself is drawn.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image

from folio import COL, Folio, ROOT, load_scheme, parse_fonts

OUTPUT = ROOT / "wallpapers.png"
BACKGROUNDS = ROOT / "backgrounds"

# Plate number, file, title, the warden's note.
PLATES = [
    ("I", "01-reed-walker-at-the-sluice.webp", "The reed-walker at the sluice",
     "Seen from the south bank at full moon."),
    ("II", "02-far-bank-at-low-water.webp", "The far bank at low water",
     "Crossing the flats before fog closed the channel."),
    ("III", "03-shape-of-it-from-memory.webp", "The shape of it, from memory",
     "Sumi brush study drawn the next morning."),
    ("IV", "04-night-it-did-not-come.webp", "The night it did not come",
     "Crescent moon over quiet reeds."),
    ("V", "05-reeds-and-moons.webp", "Reeds and moons",
     "Repeating woodcut pattern for the endpapers."),
    ("VI", "06-moon-and-the-fang.webp", "The moon and the fang",
     "Ink crescent and rust-red slash on fen black."),
]

# Two full-width plates on the left leaf, four in a grid on the right.
LEFT = [(160, 400, 1196, 950), (160, 1056, 1196, 1606)]
RIGHT = [(1404, 300, 1910, 585), (1934, 300, 2440, 585),
         (1404, 712, 1910, 997), (1934, 712, 2440, 997)]


def render() -> None:
    fonts = parse_fonts(__doc__)
    source, scheme, p, _ = load_scheme()
    f = Folio(p, fonts)
    lx0, lx1 = COL["left"]
    rx0, rx1 = COL["right"]
    boxes = LEFT + RIGHT

    # ---- stage ---------------------------------------------------------------------
    for (_, file, _, _), box in zip(PLATES, boxes):
        f.plate(box, BACKGROUNDS / file, ticks=box in LEFT)
    f.moons(rx0 + 18, 1664)
    f.diamond(rx1, 1136)
    f.diamond((rx0 + rx1) // 2, 1590, 6)
    f.finish()

    # ---- left leaf: the two painted plates ------------------------------------------
    f.header("left", "FENWARDEN'S FIELD LEDGER")
    f.text(lx0 - 4, 176, "Views of the Low Fen", 100, "display", p["base07"])
    f.text(lx0 + 2, 302, "Six plates logged between dusk and first light.", 31, "italic", f.dim)
    f.tracked(lx0 + 2, 360, "LOW FEN  ·  PLATES I–VI  ·  6K WEBP", size=14, spacing=1)

    def caption(box, plate, name_size=30, note_size=22, gap=16, with_file=True):
        number, file, title, note = plate
        l, _, r, b = box
        f.rect((l - 1, box[1] - 1, r, b), "#3A3328")
        y = b + gap
        f.text(l, y + 9, f"Plate {number}", 15, "mono", f.gold)
        f.text(l + f.width(f"Plate {number}", 15, "mono") + 22, y, title, name_size, "display")
        if with_file:
            f.text(r, y + 12, file, 13, "mono", f.dim, "rt")
        f.text(l, y + name_size + 8, note, note_size, "italic", f.dim)

    for box, plate in zip(LEFT, PLATES[:2]):
        caption(box, plate)

    # ---- right leaf: the remaining plates and the plate index -----------------------
    f.header("right", "PLATE INDEX", "FOLIO XXV")
    f.text(rx0 - 4, 176, "Table studies & cuts", 78, "display", p["base06"])
    for box, plate in zip(RIGHT, PLATES[2:]):
        caption(box, plate, name_size=26, note_size=19, gap=12, with_file=False)

    f.text(rx0, 1100, "Plate index", 42, "display")
    f.line((rx0, 1136, rx1 - 8, 1136))
    for i, (number, file, title, _) in enumerate(PLATES):
        y = 1160 + i * 44
        f.text(rx0, y + 8, number, 15, "mono", f.gold)
        f.text(rx0 + 58, y + 2, title, 23)
        f.text(rx1 - 184, y + 9, file, 13, "mono", f.dim, "rt")
        with Image.open(BACKGROUNDS / file) as plate_image:
            size = "%d × %d" % plate_image.size
        f.text(rx1, y + 9, size, 13, "mono", f.dim, "rt")
        if i < 5:
            f.line((rx0, y + 40, rx1, y + 40), "#2E2922")
    f.text(rx0 + 2, 1452, "Plates I–II painted from the south bank by moonlight.",
           21, "italic", f.dim)
    f.text(rx0 + 2, 1484, "Plates III–VI inked at the desk from rough charcoal notes.",
           21, "italic", f.dim)
    mid = (rx0 + rx1) // 2
    f.line((mid - 110, 1590, mid + 110, 1590))
    f.text(rx1, 1636, "O. Jobobo", 40, "italic", f.ink, "rt")
    f.text(rx1, 1688, "Low Fen watch", 18, "italic", f.dim, "rt")

    f.colophon("THE LOW FEN PAPERS", "25",
               "MOONFANG  ·  OLDJOBOBO  ·  SIX WALLPAPERS  ·  AN OMARCHY THEME", "26")
    f.save(OUTPUT, "Moonfang / The Low Fen Papers / Folio XXV",
           "Fictional field folio; the theme's six wallpapers mounted as plates.",
           source, scheme["author"], Path(__file__))


if __name__ == "__main__":
    render()
