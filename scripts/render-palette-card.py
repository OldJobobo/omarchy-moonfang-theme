#!/usr/bin/env python3
"""Render Moonfang's palette folio to palette.png.

Run: python scripts/render-palette-card.py
Optional --display / --italic / --body / --mono arguments pin font files.

Folio XXIV of the fenwarden's register: the sighting on the left leaf and the
24 colours taken from it on the right, as exact sRGB chips. See folio.py for
how the book itself is drawn and verified.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from folio import COL, Folio, ROOT, load_scheme, luminance, parse_fonts

WALLPAPER = ROOT / "backgrounds/01-reed-walker-at-the-sluice.webp"
OUTPUT = ROOT / "palette.png"

ART = (160, 430, 1196, 1290)
CHIP_W, CHIP_H, CHIP_GAP, ROW_PITCH, GROUP_PITCH, GROUP_TOP = 244, 78, 20, 150, 388, 300
TRIALS = (1404, 1456, 2440, 1636)
GROUPS = ["Peat, water & bone", "Reed, blood & steel", "Moonlit & deep tones"]
PAIRS = [("08", "12", "blood"), ("0A", "13", "gold"), ("0B", "14", "lichen"),
         ("0C", "15", "bark"), ("0D", "16", "steel"), ("0E", "17", "pelt")]


def chip_boxes():
    boxes = []
    for group in range(3):
        top = GROUP_TOP + group * GROUP_PITCH
        for index in range(8):
            x = COL["right"][0] + (index % 4) * (CHIP_W + CHIP_GAP)
            y = top + 66 + (index // 4) * ROW_PITCH
            boxes.append((f"base{group * 8 + index:02X}", (x, y, x + CHIP_W, y + CHIP_H)))
    return boxes


def render() -> None:
    fonts = parse_fonts(__doc__)
    source, scheme, p, names = load_scheme()
    for normal, bright, _ in PAIRS:
        assert luminance(p["base" + bright]) > luminance(p["base" + normal])
    f = Folio(p, fonts)
    lx0, lx1 = COL["left"]
    rx0, rx1 = COL["right"]

    # ---- stage ---------------------------------------------------------------------
    f.plate(ART, WALLPAPER, crop=(100, 300, 3900, 3455))
    f.wash((ART[0] + 20, ART[1] + 20, ART[0] + 330, ART[1] + 88))
    f.moons(lx0 + 18, 1664)
    f.diamond((lx0 + lx1) // 2, 1590, 6)
    for group in range(3):
        f.diamond(rx1, GROUP_TOP + group * GROUP_PITCH + 46)
    for _, box in chip_boxes():
        f.shadow(box, 3, 130, (2, 3))
    f.shadow(TRIALS, 4, 120, (0, 3))
    f.fill(TRIALS, p["base00"])
    rng = np.random.default_rng(7)
    for i, (normal, bright, _) in enumerate(PAIRS):
        x = TRIALS[0] + 28 + i * 172
        f.dab(x, 1534, 62, p["base" + normal], rng)
        f.dab(x + 76, 1534, 62, p["base" + bright], rng)
    f.finish()

    # ---- left leaf: the ledger entry ---------------------------------------------
    f.header("left", "FENWARDEN'S FIELD LEDGER")
    f.text(lx0 - 4, 176, "MOONFANG", 128, "display", p["base07"])
    f.text(lx0 + 2, 326, "Low fen study, third night of the Hunter's Moon.", 31, "italic", f.dim)
    f.tracked(lx0 + 2, 384, "LOW FEN  ·  SLUICE GATE  ·  FULL MOON", size=14, spacing=1)
    f.rect((ART[0] - 1, ART[1] - 1, ART[2], ART[3]), "#3A3328")
    f.text(ART[0] + 36, ART[1] + 39, "Fig. 1", 22, "italic", f.gold)
    f.text(ART[0] + 106, ART[1] + 39, "sluice crossing", 22, "italic")
    f.text(lx0 + 2, 1332, "Sighting note — south sluice", 30, "italic", p["base06"])
    f.line((lx0, 1386, lx1, 1386))
    for i, row in enumerate((
        "Spotted waist-deep below the wooden sluice at high moon,",
        "heading east along the reed line. Stayed on the bank with",
        "the lantern shuttered until it cleared the far dike.",
    )):
        f.text(lx0 + 2, 1418 + i * 38, row, 24, color=f.dim)
    mid = (lx0 + lx1) // 2
    f.line((mid - 110, 1590, mid + 110, 1590))
    f.text(lx1, 1636, "O. Jobobo", 40, "italic", f.ink, "rt")
    f.text(lx1, 1688, "Low Fen watch", 18, "italic", f.dim, "rt")

    # ---- right leaf: the palette -------------------------------------------------
    f.header("right", "PALETTE RECORD", "FOLIO XXIV")
    f.text(rx0 - 4, 176, "Swatches from the fen", 78, "display", p["base06"])
    boxes = chip_boxes()
    for group, title in enumerate(GROUPS):
        top = GROUP_TOP + group * GROUP_PITCH
        f.text(rx0, top + 10, ("I", "II", "III")[group], 18, "mono", f.gold)
        f.text(rx0 + 58, top - 2, title, 42, "display")
        f.line((rx0, top + 46, rx1 - 8, top + 46))
        for index in range(8):
            slot, box = boxes[group * 8 + index]
            x, y = box[0], box[1]
            f.chip(box, p[slot])
            assert f.width(names[slot], 23) <= CHIP_W
            f.text(x, y + CHIP_H + 10, names[slot], 23)
            f.text(x, y + CHIP_H + 40, slot, 13, "mono", f.steel)
            f.text(x + CHIP_W, y + CHIP_H + 40, p[slot], 13, "mono", f.dim, "rt")
    f.rect(TRIALS, "#3B342A")
    f.text(TRIALS[0] + 22, TRIALS[1] + 16, "Shade / moonlight", 22, "italic", f.dim)
    for i, (_, _, word) in enumerate(PAIRS):
        x = TRIALS[0] + 28 + i * 172
        f.text(x + 69, 1572, word, 26, "italic", f.dim, "mt")
        if i < 5:
            f.line((x + 160, 1508, x + 160, 1598), "#2A2620")

    f.colophon("THE LOW FEN PAPERS", "23",
               "MOONFANG  ·  OLDJOBOBO  ·  BASE24  ·  AN OMARCHY THEME", "24")
    f.save(OUTPUT, "Moonfang / The Low Fen Papers / Folio XXIV",
           "Fictional field folio; exact sRGB palette chips and ink trials.",
           source, scheme["author"], Path(__file__))


if __name__ == "__main__":
    render()
