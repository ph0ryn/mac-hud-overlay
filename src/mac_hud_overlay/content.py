from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Literal

from mac_hud_overlay.style import ColorValue

type FontWeight = Literal["regular", "bold"]
type TextAlignment = Literal["left", "center", "right"]


@dataclass(frozen=True, kw_only=True)
class TextStyle:
  color: ColorValue = "#ffffff"
  font_size: float = 34
  font_name: str | None = None
  font_weight: FontWeight = "bold"
  alignment: TextAlignment = "center"
  padding_x: float = 0
  padding_y: float = 0


@dataclass(frozen=True)
class Text:
  value: str
  style: TextStyle = field(default_factory=TextStyle)


@dataclass(frozen=True, kw_only=True)
class ContentContext:
  width: float
  height: float


@dataclass(frozen=True)
class CustomView:
  factory: Callable[[ContentContext], Any]


type HUDContent = Text | CustomView
