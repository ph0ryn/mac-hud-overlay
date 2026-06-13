from __future__ import annotations

import threading
import time
from dataclasses import dataclass, replace
from types import TracebackType
from typing import Any, Literal, Self

import AppKit as _AppKit
import Quartz as _Quartz

AppKit: Any = _AppKit
Quartz: Any = _Quartz

EVENT_POLL_SECONDS = 0.001
EVENT_PUMP_SECONDS = 0.05
TEXT_ALIGNMENTS = {
  "left": 0,
  "right": 1,
  "center": 2,
}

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
    self._style = _merge_style(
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
    panel = self._make_panel()
    label = self._make_label()
    panel.contentView().addSubview_(label)
    panel.orderFrontRegardless()

    self._panel = panel
    _pump_events(app)

  def close(self) -> None:
    self._require_main_thread()
    if self._panel is None:
      return

    panel = self._panel
    self._panel = None
    panel.close()
    _pump_events(self._get_app())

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
      self._app = AppKit.NSApplication.sharedApplication()
      self._app.setActivationPolicy_(AppKit.NSApplicationActivationPolicyAccessory)
    return self._app

  def _make_panel(self) -> Any:
    style = self._style
    screen_frame = AppKit.NSScreen.mainScreen().frame()
    x = _position_x(screen_frame, style)
    y = _position_y(screen_frame, style)

    panel = AppKit.NSPanel.alloc().initWithContentRect_styleMask_backing_defer_(
      AppKit.NSMakeRect(x, y, style.width, style.height),
      AppKit.NSWindowStyleMaskBorderless | AppKit.NSWindowStyleMaskNonactivatingPanel,
      AppKit.NSBackingStoreBuffered,
      False,
    )

    panel.setOpaque_(False)
    panel.setBackgroundColor_(AppKit.NSColor.clearColor())
    panel.setHasShadow_(style.has_shadow)
    panel.setLevel_(AppKit.NSStatusWindowLevel)
    panel.setIgnoresMouseEvents_(style.ignores_mouse_events)
    panel.setCollectionBehavior_(_collection_behavior(style))
    _style_content_view(panel.contentView(), style)
    return panel

  def _make_label(self) -> Any:
    style = self._style
    label = AppKit.NSTextField.labelWithString_(self._message)
    label.setFrame_(
      AppKit.NSMakeRect(
        style.padding_x,
        style.padding_y,
        max(style.width - style.padding_x * 2, 0),
        max(style.height - style.padding_y * 2, 0),
      )
    )
    label.setAlignment_(TEXT_ALIGNMENTS[style.text_alignment])
    label.setFont_(_make_font(style))
    label.setTextColor_(_make_color(style.text_color))
    return label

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


def _merge_style(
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


def _position_x(screen_frame: Any, style: HUDStyle) -> float:
  if style.horizontal_position == "left":
    return screen_frame.origin.x + style.x_offset
  if style.horizontal_position == "right":
    return screen_frame.origin.x + screen_frame.size.width - style.width - style.x_offset
  return screen_frame.origin.x + (screen_frame.size.width - style.width) / 2 + style.x_offset


def _position_y(screen_frame: Any, style: HUDStyle) -> float:
  if style.vertical_position == "bottom":
    return screen_frame.origin.y + style.y_offset
  if style.vertical_position == "center":
    return screen_frame.origin.y + (screen_frame.size.height - style.height) / 2 + style.y_offset
  return screen_frame.origin.y + screen_frame.size.height - style.height - style.y_offset


def _collection_behavior(style: HUDStyle) -> int:
  behavior = 0
  if style.can_join_all_spaces:
    behavior |= AppKit.NSWindowCollectionBehaviorCanJoinAllSpaces
  if style.fullscreen_auxiliary:
    behavior |= AppKit.NSWindowCollectionBehaviorFullScreenAuxiliary
  return behavior


def _style_content_view(content_view: Any, style: HUDStyle) -> None:
  content_view.setWantsLayer_(True)
  layer = content_view.layer()
  layer.setBackgroundColor_(_make_cg_color(style.background_color, style.background_alpha))
  layer.setCornerRadius_(style.corner_radius)
  layer.setMasksToBounds_(style.corner_radius > 0)


def _make_font(style: HUDStyle) -> Any:
  if style.font_name is not None:
    font = AppKit.NSFont.fontWithName_size_(style.font_name, style.font_size)
    if font is not None:
      return font

  if style.font_weight == "regular":
    return AppKit.NSFont.systemFontOfSize_(style.font_size)
  return AppKit.NSFont.boldSystemFontOfSize_(style.font_size)


def _make_color(color: ColorValue, alpha: float | None = None) -> Any:
  red, green, blue, color_alpha = _color_components(color)
  return AppKit.NSColor.colorWithCalibratedRed_green_blue_alpha_(
    red,
    green,
    blue,
    color_alpha if alpha is None else alpha,
  )


def _make_cg_color(color: ColorValue, alpha: float | None = None) -> Any:
  red, green, blue, color_alpha = _color_components(color)
  return Quartz.CGColorCreateGenericRGB(red, green, blue, color_alpha if alpha is None else alpha)


def _color_components(color: ColorValue) -> tuple[float, float, float, float]:
  if isinstance(color, str):
    return _hex_color_components(color)

  if len(color) == 3:
    red, green, blue = color
    return red, green, blue, 1.0

  red, green, blue, alpha = color
  return red, green, blue, alpha


def _hex_color_components(color: str) -> tuple[float, float, float, float]:
  value = color.removeprefix("#")
  if len(value) not in {6, 8}:
    raise ValueError("hex colors must use #RRGGBB or #RRGGBBAA")

  red = int(value[0:2], 16) / 255
  green = int(value[2:4], 16) / 255
  blue = int(value[4:6], 16) / 255
  alpha = int(value[6:8], 16) / 255 if len(value) == 8 else 1.0
  return red, green, blue, alpha


def _pump_events(app: Any) -> None:
  deadline = time.monotonic() + EVENT_PUMP_SECONDS
  while time.monotonic() < deadline:
    event = app.nextEventMatchingMask_untilDate_inMode_dequeue_(
      AppKit.NSAnyEventMask,
      AppKit.NSDate.dateWithTimeIntervalSinceNow_(EVENT_POLL_SECONDS),
      AppKit.NSDefaultRunLoopMode,
      True,
    )
    if event is not None:
      app.sendEvent_(event)
    app.updateWindows()
