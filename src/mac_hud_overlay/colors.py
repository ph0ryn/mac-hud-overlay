from __future__ import annotations

from mac_hud_overlay.style import ColorValue


def color_components(color: ColorValue) -> tuple[float, float, float, float]:
  if isinstance(color, str):
    return hex_color_components(color)

  if len(color) == 3:
    red, green, blue = color
    return red, green, blue, 1.0

  red, green, blue, alpha = color
  return red, green, blue, alpha


def hex_color_components(color: str) -> tuple[float, float, float, float]:
  value = color.removeprefix("#")
  if len(value) not in {6, 8}:
    raise ValueError("hex colors must use #RRGGBB or #RRGGBBAA")

  red = int(value[0:2], 16) / 255
  green = int(value[2:4], 16) / 255
  blue = int(value[4:6], 16) / 255
  alpha = int(value[6:8], 16) / 255 if len(value) == 8 else 1.0
  return red, green, blue, alpha
