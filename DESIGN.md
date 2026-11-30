# Moonfang — Design Notes

## Direction

Moonfang pairs warm peat-charcoal surfaces with unbleached bone text, muted marsh inks, and a cool tarnished-steel focus color. Nothing is pure black, pure white, or fluorescent.

## Color Roles

- **Surfaces:** `#141311` (Fen Night) primary background, `#24211D` (Still Water) raised panels, `#0F0E0D` and `#0A0A09` deeper recesses.
- **Text:** `#C6C1B8` (Old Moonbone) default body text, `#9F948A` (Weathered Hide) secondary text, `#D4CBBF` and `#E2DDD3` emphasis/cursor.
- **Focus & Selection:** `#8A949E` (Tarnished Steel) drives focus and active borders; `#312D28` (Bog Slate) is the neutral Base24 selection surface while UI selection pairs `#8A949E` with `#141311`.
- **Accents:** `#8F4B3A` (Dried Blood), `#B5875E` (Reed Lantern), `#B39B5E` (Marsh Gold), `#9FB07A` (Fen Lichen), `#7A6A58` (Drowned Bark), `#B08A72` (Winter Pelt), and `#5A4E2F` (Sunk Relic).
- **Bright ANSI ramp (`base12`–`base17`):** Lifted `+0.13` in OKLab lightness from each normal slot while keeping `a`/`b` intact.
- **Intentional low-glare red:** Dried Blood (`#8F4B3A`) sits at `2.86:1` against `#141311` to keep error marks understated; bright red (`#B9715F`) carries high-visibility warnings.

## Surfaces & Motion

- `hyprland.lua` keeps corners sharp (`rounding = 0`), uses 2px `#8A949E` / `#4E4740` borders, dims inactive windows (`0.14`), disables blur, and applies a dark offset shadow (`range = 14`).
- `colors.toml` mirrors `hyprland_active_border` and `hyprland_inactive_border` so `omarchy theme install` preserves border colors when `hyprland.lua` is ignored.
- `shell.toml` keeps bar, popups, notifications, menu, and polkit opaque (`1.0`), with `0.95` on launcher and `0.80` on the lock card.
