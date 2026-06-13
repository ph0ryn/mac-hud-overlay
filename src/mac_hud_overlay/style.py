from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Literal

type ColorValue = str | tuple[float, float, float] | tuple[float, float, float, float]
type FontWeight = Literal["regular", "bold"]
type HorizontalPosition = Literal["left", "center", "right"]
type TextAlignment = Literal["left", "center", "right"]
type VerticalPosition = Literal["top", "center", "bottom"]


@dataclass(frozen=True, kw_only=True)
class HUDStyle:
  width: float = 560
  height: float = 120
  horizontal_position: HorizontalPosition = "center"
  vertical_position: VerticalPosition = "top"
  x_offset: float = 0
  y_offset: float = 120
  background_color: ColorValue = "#000000b8"
  background_alpha: float | None = None
  text_color: ColorValue = "#ffffff"
  font_size: float = 34
  font_name: str | None = None
  font_weight: FontWeight = "bold"
  text_alignment: TextAlignment = "center"
  padding_x: float = 0
  padding_y: float = 0
  corner_radius: float = 0
  has_shadow: bool = True
  ignores_mouse_events: bool = True
  can_join_all_spaces: bool = True
  fullscreen_auxiliary: bool = True


def merge_style(
  style: HUDStyle | None,
  *,
  width: float | None,
  height: float | None,
  horizontal_position: HorizontalPosition | None,
  vertical_position: VerticalPosition | None,
  x_offset: float | None,
  y_offset: float | None,
  background_color: ColorValue | None,
  background_alpha: float | None,
  text_color: ColorValue | None,
  font_size: float | None,
  font_name: str | None,
  font_weight: FontWeight | None,
  text_alignment: TextAlignment | None,
  padding_x: float | None,
  padding_y: float | None,
  corner_radius: float | None,
  has_shadow: bool | None,
  ignores_mouse_events: bool | None,
  can_join_all_spaces: bool | None,
  fullscreen_auxiliary: bool | None,
) -> HUDStyle:
  base = style or HUDStyle()
  overrides = {
    "width": width,
    "height": height,
    "horizontal_position": horizontal_position,
    "vertical_position": vertical_position,
    "x_offset": x_offset,
    "y_offset": y_offset,
    "background_color": background_color,
    "background_alpha": background_alpha,
    "text_color": text_color,
    "font_size": font_size,
    "font_name": font_name,
    "font_weight": font_weight,
    "text_alignment": text_alignment,
    "padding_x": padding_x,
    "padding_y": padding_y,
    "corner_radius": corner_radius,
    "has_shadow": has_shadow,
    "ignores_mouse_events": ignores_mouse_events,
    "can_join_all_spaces": can_join_all_spaces,
    "fullscreen_auxiliary": fullscreen_auxiliary,
  }
  return replace(base, **{key: value for key, value in overrides.items() if value is not None})
