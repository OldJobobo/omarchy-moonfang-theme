# Omarchy Moonfang Theme

A dark, low-glare Omarchy 4.5+ theme built around peat charcoal, warm moonbone text, tarnished steel focus, and muted marsh gold, paired with six 6K WebP wallpapers.

## Preview

![Moonfang desktop preview — Neovim, btop, Cava, ANSI color swatches, and The reed-walker at the sluice](preview.png)

*Captured on Omarchy 4 with `backgrounds/01-reed-walker-at-the-sluice.webp`. Window layout and applications are for preview only; the theme does not change your window layout.*

## Palette

![Moonfang Base24 palette folio — Peat, water & bone, Reed, blood & steel, and Moonlit & deep tones](palette.png)

`colors.toml` holds the runtime palette and mirrors `moonfang-base24.yaml` slot for slot. Neutrals run warm from `#0A0A09` and `#141311` (Fen Night) up to `#C6C1B8` (Old Moonbone) and `#E2DDD3` (Full Moon). Tarnished Steel (`#8A949E`) marks focus and active borders. Every bright ANSI slot (`base12`–`base17`) lifts lightness by `+0.13` in OKLab while keeping its base hue.

## Install

For **Omarchy 4.5+**:

```bash
omarchy theme install https://github.com/OldJobobo/omarchy-moonfang-theme
```

Switch to it later with:

```bash
omarchy theme set moonfang
```

## Wallpapers

![Moonfang wallpaper folio — Views of the Low Fen, Plates I through VI](wallpapers.png)

Six 6K WebP files in `backgrounds/` (~3.2 MiB total). `01-reed-walker-at-the-sluice.webp` is the default.

| Plate | File | Title | Resolution |
| :---: | :--- | :--- | :--- |
| I | `backgrounds/01-reed-walker-at-the-sluice.webp` | The reed-walker at the sluice *(default)* | 6145 × 3455 |
| II | `backgrounds/02-far-bank-at-low-water.webp` | The far bank at low water | 6145 × 3455 |
| III | `backgrounds/03-shape-of-it-from-memory.webp` | The shape of it, from memory | 6144 × 3456 |
| IV | `backgrounds/04-night-it-did-not-come.webp` | The night it did not come | 6144 × 3456 |
| V | `backgrounds/05-reeds-and-moons.webp` | Reeds and moons | 6144 × 3456 |
| VI | `backgrounds/06-moon-and-the-fang.webp` | The moon and the fang | 6144 × 3456 |

## What's Included

- **Omarchy shell (`shell.toml`):** Opaque Fen Night surfaces (`1.0` bar, popups, notifications, menu, polkit; `0.95` launcher; `0.80` lock card) with Old Moonbone text, Tarnished Steel borders, and Dried Blood error states.
- **Hyprland styling (`hyprland.lua`):** Square corners (`rounding = 0`), 2px steel/peat borders, `0.14` inactive-window dimming, crisp shadows with blur disabled, and `moonfangEase` animations.
- **Custom `btop` theme (`btop.theme`):** Marsh gold, lichen, and dried-blood telemetry ramps.
- **Base24 source (`moonfang-base24.yaml`) and card renderers (`scripts/`):** Reproducible scripts for `palette.png` and `wallpapers.png`.
- **Optional GTK override (`gtk.css`):** Matching Fen Night surfaces and accents for setups that load theme GTK CSS.
- **Icon theme (`icons.theme`):** `Yaru-wartybrown`.

## Compatibility and Notes

- **Omarchy 4.5+ target:** Shell surfaces (`shell.toml`), `btop.theme`, wallpapers, and generated terminal/editor palettes derive from `colors.toml`.
- **Git installs vs. local working copies:** `omarchy theme install` ignores theme-supplied `*.lua` files and generates Hyprland borders from `colors.toml`. Moonfang sets `hyprland_active_border` (`#8a949e`) and `hyprland_inactive_border` (`#4e4740`) in `colors.toml` so Git installs keep the right border colors; dimming, shadows, opacity, and animations in `hyprland.lua` apply only from a local working copy (or via [theme-link](https://github.com/ministry-of-taste/theme-link) for trusted repos).
- Legacy Omarchy 3.8 files (Waybar, Walker, Mako, SwayOSD, Hyprlock) are omitted.
- `gtk.css` applies only if your setup explicitly loads it.

## Credits

Created by OldJobobo.
