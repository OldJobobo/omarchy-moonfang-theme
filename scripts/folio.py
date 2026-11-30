"""Shared renderer for Moonfang's folio cards: an open book on a lit desk.

Everything physical (desk, leather cover, fanned page block, leaves curling
into the gutter, ribbon, plates, marginalia) is drawn on a 2x stage and
downsampled, so no curve or diagonal is aliased. Text and exact-colour chips
are drawn afterwards at 1x so type stays crisp and chip interiors stay the
exact sRGB values from moonfang-base24.yaml.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import re
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, PngImagePlugin
import yaml

ROOT = Path(__file__).resolve().parents[1]
SCHEME = ROOT / "moonfang-base24.yaml"

W, H = 2820, 2060
S = 2  # supersampling factor for the stage layer
OX, OY = 110, 80  # book layout coordinates are offset onto the desk by this much

# Book geometry (1x, before the desk offset). The spine is centred.
COVER = (40, 40, 2560, 1812)
SPINE = 1300
LEAVES = {"left": (84, 72, 1288, 1780), "right": (1312, 72, 2516, 1780)}
# Content columns: 1036 wide, set further from the gutter than the fore-edge.
COL = {"left": (160, 1196), "right": (1404, 2440)}
LEAF_TONE = (35, 32, 27)
RULE = "#5E5547"

FONT_PREFERENCES = {
    "display": ["Instrument Serif:style=Regular", "Noto Serif Display:style=Regular"],
    "italic": ["Instrument Serif:style=Italic", "Noto Serif:style=Italic"],
    "body": ["IBM Plex Serif:style=Regular", "Noto Serif:style=Regular"],
    "mono": ["BlexMono Nerd Font Mono:style=Regular", "IBM Plex Mono:style=Regular",
             "DejaVu Sans Mono:style=Book"],
}


def font_path(patterns: list[str]) -> str:
    """Return the first fontconfig match whose family really is the one asked for."""
    for pattern in patterns:
        family = pattern.split(":")[0]
        file, matched = subprocess.check_output(
            ["fc-match", "-f", "%{file}\t%{family}", pattern], text=True
        ).split("\t")
        if family.split()[0].lower() in matched.lower():
            return file
    return file


def parse_fonts(doc: str) -> dict[str, str]:
    parser = argparse.ArgumentParser(description=doc)
    for kind in FONT_PREFERENCES:
        parser.add_argument(f"--{kind}", type=Path)
    args = parser.parse_args()
    return {kind: str(getattr(args, kind) or font_path(patterns))
            for kind, patterns in FONT_PREFERENCES.items()}


def load_scheme():
    """Return (yaml source, scheme dict, palette, slot names)."""
    source = SCHEME.read_text()
    scheme = yaml.safe_load(source)
    p = scheme["palette"]
    assert list(p) == [f"base{i:02X}" for i in range(24)]
    assert len(set(p.values())) == 24, "Base24 slots must be distinct"
    names = dict(re.findall(
        r'^  (base[0-9A-F]{2}): "#[0-9A-F]{6}" # (.*?)\s+- ', source, re.M
    ))
    assert set(names) == set(p)
    return source, scheme, p, names


def rgb(color: str) -> tuple[int, int, int]:
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


def luminance(color: str) -> float:
    lin = [v / 255 for v in rgb(color)]
    return sum(w * (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
               for w, v in zip((0.2126, 0.7152, 0.0722), lin))


def o(box):
    """Offset a book-layout box or point onto the desk canvas (1x)."""
    return tuple(v + (OX if i % 2 == 0 else OY) for i, v in enumerate(box))


def sb(box):
    """Offset and scale a book-layout box or point to stage coordinates."""
    return tuple(v * S for v in o(box))


def grain(image: Image.Image, sigma: float, seed: int) -> Image.Image:
    noise = np.random.default_rng(seed).normal(0, sigma, (image.height, image.width, 1))
    pixels = np.asarray(image, dtype=np.float32) + noise.astype(np.float32)
    return Image.fromarray(np.clip(pixels, 0, 255).round().astype(np.uint8))


class Folio:
    """One open spread. Stage-level drawing first, then finish() for 1x text."""

    def __init__(self, palette: dict[str, str], fonts: dict[str, str]):
        self.p = palette
        self.fonts = fonts
        self._cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}
        self.ink, self.dim, self.muted = palette["base05"], palette["base04"], palette["base03"]
        self.gold, self.steel = palette["base0A"], palette["base0D"]
        self.checks: list = []
        self.interiors: list = []
        self._build_stage()

    # ---- stage (2x) ----------------------------------------------------------
    def _build_stage(self):
        ws, hs = W * S, H * S
        yy, xx = np.mgrid[0:hs, 0:ws].astype(np.float32)
        dist = np.hypot((xx - ws * 0.5) / (ws * 0.62), (yy - hs * 0.42) / (hs * 0.75))
        light = 1 - np.clip(dist, 0, 1) ** 1.6
        desk = np.array((30, 27, 22), np.float32) * (0.35 + 1.05 * light)[..., None]
        self.stage = Image.fromarray(desk.round().astype(np.uint8))
        self.sd = ImageDraw.Draw(self.stage)
        sd = self.sd

        # Leather cover, lifted by a cast shadow, with a tooled double border.
        self.shadow(COVER, 22, 200, (8, 16), radius=18)
        cover = Image.new("RGB", (ws, hs), (46, 36, 27))
        cover = grain(cover, 5.5, 11).filter(ImageFilter.GaussianBlur(0.6 * S))
        mask = Image.new("L", (ws, hs), 0)
        ImageDraw.Draw(mask).rounded_rectangle(sb(COVER), radius=18 * S, fill=255)
        self.stage.paste(cover, (0, 0), mask)
        l, t, r, b = COVER
        sd.rounded_rectangle(sb(COVER), radius=18 * S, outline=(70, 56, 42), width=S)
        sd.rounded_rectangle(sb((l + 11, t + 11, r - 11, b - 11)), radius=10 * S,
                             outline=(28, 22, 16), width=S)
        sd.rounded_rectangle(sb((l + 14, t + 14, r - 14, b - 14)), radius=9 * S,
                             outline=(66, 52, 38), width=S)

        # Fanned page block under each leaf: fore-edge and tail.
        for side, (l, t, r, b) in LEAVES.items():
            for k in range(9, 0, -1):
                dx = k * 2 * (1 if side == "right" else -1)
                tone = (52, 48, 42) if k % 2 else (30, 27, 23)
                sd.rectangle(sb((l + dx, t + k * 2, r + dx, b + k * 2)), fill=tone)
            self.shadow((l, t, r, b), 3, 120)

        # The leaves themselves, curling down into the gutter.
        for side, (l, t, r, b) in LEAVES.items():
            w, h = (r - l) * S, (b - t) * S
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            gx = (l * S + xx - SPINE * S) * (1 if side == "right" else -1)
            gutter = 1 - 0.58 * np.clip(1 - gx / (150 * S), 0, 1) ** 1.5
            lift = 1 + 0.06 * np.clip(1 - gx / (900 * S), 0, 1) ** 2 * (gx > 150 * S)
            edge = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) / (40 * S)
            vignette = 0.9 + 0.1 * np.clip(edge, 0, 1) ** 0.7
            leaf = np.array(LEAF_TONE, np.float32)[None, None, :] * (gutter * lift * vignette)[..., None]
            leaf = Image.fromarray(leaf.round().astype(np.uint8))
            self.stage.paste(grain(leaf, 3.2, 3 if side == "left" else 4), sb((l, t)))

        # Spine strip between the leaves, then a ribbon marker lying in the gutter.
        lt, lb = LEAVES["left"][1], LEAVES["left"][3]
        sd.rectangle(sb((LEAVES["left"][2], lt, LEAVES["right"][0], lb)), fill=(16, 13, 10))
        ribbon = rgb(self.p["base08"])
        rx, tail = SPINE + 14, COVER[3]
        self.shadow((rx, lt, rx + 22, tail + 70), 4, 150, (3, 4))
        sd.rectangle(sb((rx, lt, rx + 22, tail + 58)), fill=ribbon)
        sd.polygon([sb((rx, tail + 58)), sb((rx + 22, tail + 58)), sb((rx + 11, tail + 74))],
                   fill=ribbon)
        sd.line(sb((rx + 3, lt, rx + 3, tail + 50)), fill=tuple(int(v * 1.18) for v in ribbon),
                width=S)
        sd.line(sb((rx + 19, lt, rx + 19, tail + 50)), fill=tuple(int(v * 0.7) for v in ribbon),
                width=S)

    def shadow(self, box, blur, alpha, offset=(0, 0), radius=0):
        """Composite a blurred dark shape onto the stage (book coordinates)."""
        blur, pad = blur * S, int(blur * S * 3)
        l, t, r, b = sb(box)
        layer = Image.new("L", (r - l + 2 * pad, b - t + 2 * pad), 0)
        ImageDraw.Draw(layer).rounded_rectangle(
            (pad, pad, pad + r - l, pad + b - t), radius=radius * S, fill=alpha)
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
        self.stage.paste(Image.new("RGB", layer.size, (0, 0, 0)),
                         (l - pad + offset[0] * S, t - pad + offset[1] * S), layer)

    def plate(self, box, source: Path, crop=None, ticks=True):
        """A painted plate set into the leaf with a feathered edge and gold ticks."""
        l, t, r, b = box
        with Image.open(source) as original:
            art = original.convert("RGB")
            if crop:
                art = art.crop(crop)
            art = ImageOps.fit(art, ((r - l) * S, (b - t) * S), Image.Resampling.LANCZOS)
        art = art.filter(ImageFilter.UnsharpMask(radius=1.5, percent=60, threshold=2))
        self.shadow(box, 10, 160, (0, 5))
        feather = Image.new("L", art.size, 0)
        ImageDraw.Draw(feather).rectangle(
            (5 * S, 5 * S, art.width - 5 * S, art.height - 5 * S), fill=255)
        feather = feather.filter(ImageFilter.GaussianBlur(3 * S))
        self.stage.paste(art, sb((l, t)), feather)
        if ticks:
            for x, dx in ((l - 12, 1), (r + 12, -1)):
                for y, dy in ((t - 12, 1), (b + 12, -1)):
                    self.sd.line(sb((x, y + dy * 34, x, y, x + dx * 34, y)),
                                 fill=rgb(self.gold), width=2 * S)

    def wash(self, box, alpha=210):
        """A dark translucent panel for a caption laid over a plate."""
        overlay = Image.new("RGBA", self.stage.size)
        ImageDraw.Draw(overlay).rectangle(sb(box), fill=(16, 15, 13, alpha))
        self.stage.paste(overlay, (0, 0), overlay)

    def fill(self, box, color):
        self.sd.rectangle(sb(box), fill=rgb(color))

    def diamond(self, x, y, r=5):
        self.sd.polygon([sb((x, y - r)), sb((x + r, y)), sb((x, y + r)), sb((x - r, y))],
                        fill=rgb(self.gold))

    def moons(self, x, y, r=16):
        """Lunar marginalia: dark, waxing, full, waning, dark."""
        sd, rule = self.sd, rgb(RULE)
        for i, phase in enumerate(("dark", "waxing", "full", "waning", "dark")):
            cx = x + i * 58
            sd.ellipse(sb((cx - r, y - r, cx + r, y + r)), outline=rule, width=S)
            if phase == "dark":
                continue
            if phase == "full":
                sd.ellipse(sb((cx - r + 3, y - r + 3, cx + r - 3, y + r - 3)), fill=rgb(self.ink))
                continue
            sd.ellipse(sb((cx - r + 2, y - r + 2, cx + r - 2, y + r - 2)), fill=rgb(self.steel))
            shift = r * 0.68 * (1 if phase == "waxing" else -1)
            sd.ellipse(sb((cx - r + shift, y - r + 1, cx + r + shift, y + r - 1)), fill=LEAF_TONE)

    def dab(self, x0, y0, length, color, rng):
        """A brush dab: sweeping body, darker loaded edge, dry-brush tail."""
        sd = self.sd
        body = rgb(color)
        edge = tuple(int(v * 0.78) for v in body)
        steps, points = 90, []
        for i in range(steps):
            u = i / (steps - 1)
            width = 2.5 + 8.5 * np.sin(np.pi * min(u * 1.25, 1)) ** 0.7 * (1 - 0.55 * u)
            cx = x0 + u * length + rng.normal(0, 0.2)
            cy = y0 - 4 * np.sin(np.pi * u) + 1.5 * u + rng.normal(0, 0.25)
            points.append((cx, cy, width))
        for cx, cy, wd in points:
            sd.ellipse(sb((cx - wd, cy - wd + 2.2, cx + wd, cy + wd + 2.2)), fill=edge)
        for cx, cy, wd in points[: int(steps * 0.78)]:
            sd.ellipse(sb((cx - wd, cy - wd, cx + wd, cy + wd)), fill=body)
        for offset, scale in ((-2.6, 0.5), (0.4, 0.42), (3.0, 0.32)):
            for cx, cy, wd in points[int(steps * 0.7):]:
                rr = max(0.6, wd * scale)
                sd.ellipse(sb((cx - rr, cy + offset - rr, cx + rr, cy + offset + rr)), fill=body)

    # ---- 1x layer --------------------------------------------------------------
    def finish(self):
        self.image = self.stage.resize((W, H), Image.Resampling.LANCZOS)
        self.d = ImageDraw.Draw(self.image)
        del self.stage, self.sd

    def font(self, kind, size):
        key = (kind, size)
        if key not in self._cache:
            self._cache[key] = ImageFont.truetype(self.fonts[kind], size)
        return self._cache[key]

    def text(self, x, y, value, size=24, kind="body", color=None, anchor="lt"):
        f = self.font(kind, size)
        x, y = o((x, y))
        box = self.d.textbbox((x, y), value, font=f, anchor=anchor)
        assert box[0] >= 0 and box[2] <= W and box[3] <= H, (value, box)
        self.d.text((x, y), value, font=f, fill=color or self.ink, anchor=anchor)

    def width(self, value, size, kind="body"):
        return self.d.textlength(value, font=self.font(kind, size))

    def tracked(self, x, y, value, size=15, color=None, spacing=3, anchor="lt"):
        f = self.font("mono", size)
        x, y = o((x, y))
        width = sum(self.d.textlength(ch, font=f) + spacing for ch in value) - spacing
        if anchor == "rt":
            x -= width
        for ch in value:
            self.d.text((x, y), ch, font=f, fill=color or self.dim)
            x += self.d.textlength(ch, font=f) + spacing

    def line(self, points, color=RULE, width=1):
        self.d.line(o(points), fill=color, width=width)

    def rect(self, box, outline):
        self.d.rectangle(o(box), outline=outline)

    def chip(self, box, color):
        """A flat, exact-colour chip with a blunt frame, registered for checks."""
        l, t, r, b = o(box)
        self.d.rectangle((l, t, r, b), fill=color, outline=RULE)
        self.interiors.append(((l + 2, t + 2, r - 1, b - 1), color))
        w, h = r - l, b - t
        for fx, fy in ((0.1, 0.25), (0.5, 0.5), (0.9, 0.75)):
            self.checks.append(((l + int(w * fx), t + int(h * fy)), color))

    def header(self, side, left_label, right_label=None):
        """Tracked label(s) and the head rule shared by every leaf."""
        x0, x1 = COL[side]
        self.tracked(x0, 112, left_label, color=self.gold, spacing=2)
        if right_label:
            self.tracked(x1, 112, right_label, spacing=2, anchor="rt")
        self.line((x0, 150, x1, 150))

    def colophon(self, left_label, left_page, right_label, right_page):
        for x0, x1 in (COL["left"], COL["right"]):
            self.line((x0, 1736, x1, 1736))
        lx0, lx1 = COL["left"]
        rx0, rx1 = COL["right"]
        self.tracked(lx0, 1750, left_label, size=13, spacing=1)
        self.text(lx1, 1750, left_page, 13, "mono", self.dim, "rt")
        self.tracked(rx0, 1750, right_label, size=13, spacing=1)
        self.text(rx1, 1750, right_page, 13, "mono", self.dim, "rt")

    def save(self, output: Path, title: str, description: str, scheme_source: str,
             author: str, renderer: Path):
        metadata = PngImagePlugin.PngInfo()
        metadata.add_text("Title", title)
        metadata.add_text("Author", author)
        metadata.add_text("Description", description)
        metadata.add_text("Palette-SHA256", hashlib.sha256(scheme_source.encode()).hexdigest())
        metadata.add_text("Renderer-SHA256", hashlib.sha256(renderer.read_bytes()).hexdigest())
        self.image.save(output, pnginfo=metadata, optimize=True)
        with Image.open(output) as proof:
            for point, color in self.checks:
                assert proof.getpixel(point) == rgb(color), (point, color)
            for bounds, color in self.interiors:
                expected = tuple((v,) * 2 for v in rgb(color))
                assert proof.crop(bounds).getextrema() == expected, (bounds, color)
        print(f"Rendered {output.name}: {W}x{H}; {len(self.interiors)} uniform chip interiors / "
              f"{len(self.checks)} exact pixel checks.")
