from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

type ColorValue = str | tuple[float, float, float] | tuple[float, float, float, float]
type HorizontalPosition = Literal["left", "center", "right"]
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
  corner_radius: float = 0
  has_shadow: bool = True
  ignores_mouse_events: bool = True
  can_join_all_spaces: bool = True
  fullscreen_auxiliary: bool = True
