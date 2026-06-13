from __future__ import annotations

import threading
from types import TracebackType
from typing import Any, Self

from mac_hud_overlay.native import get_app, make_label, make_panel, pump_events
from mac_hud_overlay.style import (
  ColorValue,
  FontWeight,
  HorizontalPosition,
  HUDStyle,
  TextAlignment,
  VerticalPosition,
  merge_style,
)


class HUD:
  """A click-through macOS HUD overlay."""

  def __init__(
    self,
    message: str,
    *,
    style: HUDStyle | None = None,
    width: float | None = None,
    height: float | None = None,
    horizontal_position: HorizontalPosition | None = None,
    vertical_position: VerticalPosition | None = None,
    x_offset: float | None = None,
    y_offset: float | None = None,
    background_color: ColorValue | None = None,
    background_alpha: float | None = None,
    text_color: ColorValue | None = None,
    font_size: float | None = None,
    font_name: str | None = None,
    font_weight: FontWeight | None = None,
    text_alignment: TextAlignment | None = None,
    padding_x: float | None = None,
    padding_y: float | None = None,
    corner_radius: float | None = None,
    has_shadow: bool | None = None,
    ignores_mouse_events: bool | None = None,
    can_join_all_spaces: bool | None = None,
    fullscreen_auxiliary: bool | None = None,
  ) -> None:
    self._message = message
    self._style = merge_style(
      style,
      width=width,
      height=height,
      horizontal_position=horizontal_position,
      vertical_position=vertical_position,
      x_offset=x_offset,
      y_offset=y_offset,
      background_color=background_color,
      background_alpha=background_alpha,
      text_color=text_color,
      font_size=font_size,
      font_name=font_name,
      font_weight=font_weight,
      text_alignment=text_alignment,
      padding_x=padding_x,
      padding_y=padding_y,
      corner_radius=corner_radius,
      has_shadow=has_shadow,
      ignores_mouse_events=ignores_mouse_events,
      can_join_all_spaces=can_join_all_spaces,
      fullscreen_auxiliary=fullscreen_auxiliary,
    )
    self._app: Any | None = None
    self._panel: Any | None = None

  @property
  def is_visible(self) -> bool:
    return self._panel is not None

  def show(self) -> None:
    self._require_main_thread()
    if self.is_visible:
      return

    app = self._get_app()
    panel = make_panel(self._style)
    label = make_label(self._message, self._style)
    panel.contentView().addSubview_(label)
    panel.orderFrontRegardless()

    self._panel = panel
    pump_events(app)

  def close(self) -> None:
    self._require_main_thread()
    if self._panel is None:
      return

    panel = self._panel
    self._panel = None
    panel.close()
    pump_events(self._get_app())

  def __enter__(self) -> Self:
    self.show()
    return self

  def __exit__(
    self,
    exc_type: type[BaseException] | None,
    exc_value: BaseException | None,
    traceback: TracebackType | None,
  ) -> None:
    self.close()

  def _get_app(self) -> Any:
    if self._app is None:
      self._app = get_app()
    return self._app

  def _require_main_thread(self) -> None:
    if threading.current_thread() is not threading.main_thread():
      raise RuntimeError("mac-hud-overlay must be used from the main thread")


def create(
  message: str,
  *,
  style: HUDStyle | None = None,
  width: float | None = None,
  height: float | None = None,
  horizontal_position: HorizontalPosition | None = None,
  vertical_position: VerticalPosition | None = None,
  x_offset: float | None = None,
  y_offset: float | None = None,
  background_color: ColorValue | None = None,
  background_alpha: float | None = None,
  text_color: ColorValue | None = None,
  font_size: float | None = None,
  font_name: str | None = None,
  font_weight: FontWeight | None = None,
  text_alignment: TextAlignment | None = None,
  padding_x: float | None = None,
  padding_y: float | None = None,
  corner_radius: float | None = None,
  has_shadow: bool | None = None,
  ignores_mouse_events: bool | None = None,
  can_join_all_spaces: bool | None = None,
  fullscreen_auxiliary: bool | None = None,
) -> HUD:
  return HUD(
    message,
    style=style,
    width=width,
    height=height,
    horizontal_position=horizontal_position,
    vertical_position=vertical_position,
    x_offset=x_offset,
    y_offset=y_offset,
    background_color=background_color,
    background_alpha=background_alpha,
    text_color=text_color,
    font_size=font_size,
    font_name=font_name,
    font_weight=font_weight,
    text_alignment=text_alignment,
    padding_x=padding_x,
    padding_y=padding_y,
    corner_radius=corner_radius,
    has_shadow=has_shadow,
    ignores_mouse_events=ignores_mouse_events,
    can_join_all_spaces=can_join_all_spaces,
    fullscreen_auxiliary=fullscreen_auxiliary,
  )
