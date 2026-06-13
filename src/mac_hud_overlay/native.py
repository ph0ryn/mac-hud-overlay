from __future__ import annotations

import time
from typing import Any

import AppKit as _AppKit
import Quartz as _Quartz

from mac_hud_overlay.colors import color_components
from mac_hud_overlay.style import ColorValue, HUDStyle

AppKit: Any = _AppKit
Quartz: Any = _Quartz

EVENT_POLL_SECONDS = 0.001
EVENT_PUMP_SECONDS = 0.05
TEXT_ALIGNMENTS = {
  "left": 0,
  "right": 1,
  "center": 2,
}


def get_app() -> Any:
  app = AppKit.NSApplication.sharedApplication()
  app.setActivationPolicy_(AppKit.NSApplicationActivationPolicyAccessory)
  return app


def make_panel(style: HUDStyle) -> Any:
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


def make_label(message: str, style: HUDStyle) -> Any:
  label = AppKit.NSTextField.labelWithString_(message)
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


def pump_events(app: Any) -> None:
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
  red, green, blue, color_alpha = color_components(color)
  return AppKit.NSColor.colorWithCalibratedRed_green_blue_alpha_(
    red,
    green,
    blue,
    color_alpha if alpha is None else alpha,
  )


def _make_cg_color(color: ColorValue, alpha: float | None = None) -> Any:
  red, green, blue, color_alpha = color_components(color)
  return Quartz.CGColorCreateGenericRGB(red, green, blue, color_alpha if alpha is None else alpha)
