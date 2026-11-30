-- Moonfang — Fen Night / Tarnished Steel

local activeBorderColor = "rgb(8a949e)"
local inactiveBorderColor = "rgb(4e4740)"
local activeShadowColor = "rgba(00000099)"
local inactiveShadowColor = "rgba(00000055)"

hl.config({
  general = {
    col = {
      active_border = activeBorderColor,
      inactive_border = inactiveBorderColor,
    },
    border_size = 2,
    gaps_in = 5,
    gaps_out = 10,
  },
  group = {
    col = {
      border_active = activeBorderColor,
      border_inactive = inactiveBorderColor,
    },
  },
  decoration = {
    rounding = 0,
    dim_inactive = true,
    dim_strength = 0.14,
    active_opacity = 0.96,
    inactive_opacity = 0.9,
    blur = {
      enabled = false,
    },
    shadow = {
      enabled = true,
      range = 14,
      render_power = 3,
      offset = "1 3",
      color = activeShadowColor,
      color_inactive = inactiveShadowColor,
    },
  },
  animations = {
    enabled = true,
  },
})

hl.curve("moonfangEase", { type = "bezier", points = { { 0.22, 0.9 }, { 0.2, 1.0 } } })

hl.animation({
  leaf = "windows",
  enabled = true,
  speed = 4,
  bezier = "moonfangEase",
})
hl.animation({
  leaf = "windowsIn",
  enabled = true,
  speed = 4,
  bezier = "moonfangEase",
  style = "popin 12%",
})
hl.animation({
  leaf = "windowsOut",
  enabled = true,
  speed = 4,
  bezier = "moonfangEase",
  style = "popin 74%",
})
hl.animation({
  leaf = "border",
  enabled = true,
  speed = 5,
  bezier = "moonfangEase",
})
hl.animation({
  leaf = "fade",
  enabled = true,
  speed = 4,
  bezier = "moonfangEase",
})
hl.animation({
  leaf = "workspaces",
  enabled = true,
  speed = 4,
  bezier = "moonfangEase",
})
