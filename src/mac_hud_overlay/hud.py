from __future__ import annotations

import threading
import time
from types import TracebackType
from typing import Any, Self

import AppKit as _AppKit

AppKit: Any = _AppKit

HUD_WIDTH = 560
HUD_HEIGHT = 120
HUD_TOP_OFFSET = 120
HUD_BACKGROUND_ALPHA = 0.72
HUD_FONT_SIZE = 34
TEXT_CENTER_ALIGNMENT = 2
EVENT_POLL_SECONDS = 0.001
EVENT_PUMP_SECONDS = 0.05


class HUD:
  """A click-through macOS HUD overlay."""

  def __init__(self, message: str) -> None:
    self._message = message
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
    screen_frame = AppKit.NSScreen.mainScreen().frame()
    x = screen_frame.origin.x + (screen_frame.size.width - HUD_WIDTH) / 2
    y = screen_frame.origin.y + screen_frame.size.height - HUD_HEIGHT - HUD_TOP_OFFSET

    panel = AppKit.NSPanel.alloc().initWithContentRect_styleMask_backing_defer_(
      AppKit.NSMakeRect(x, y, HUD_WIDTH, HUD_HEIGHT),
      AppKit.NSWindowStyleMaskBorderless | AppKit.NSWindowStyleMaskNonactivatingPanel,
      AppKit.NSBackingStoreBuffered,
      False,
    )

    panel.setOpaque_(False)
    panel.setBackgroundColor_(AppKit.NSColor.blackColor().colorWithAlphaComponent_(HUD_BACKGROUND_ALPHA))
    panel.setHasShadow_(True)
    panel.setLevel_(AppKit.NSStatusWindowLevel)
    panel.setIgnoresMouseEvents_(True)
    panel.setCollectionBehavior_(
      AppKit.NSWindowCollectionBehaviorCanJoinAllSpaces | AppKit.NSWindowCollectionBehaviorFullScreenAuxiliary
    )
    return panel

  def _make_label(self) -> Any:
    label = AppKit.NSTextField.labelWithString_(self._message)
    label.setFrame_(AppKit.NSMakeRect(0, 0, HUD_WIDTH, HUD_HEIGHT))
    label.setAlignment_(TEXT_CENTER_ALIGNMENT)
    label.setFont_(AppKit.NSFont.boldSystemFontOfSize_(HUD_FONT_SIZE))
    label.setTextColor_(AppKit.NSColor.whiteColor())
    return label

  def _require_main_thread(self) -> None:
    if threading.current_thread() is not threading.main_thread():
      raise RuntimeError("mac-hud-overlay must be used from the main thread")


def create(message: str) -> HUD:
  return HUD(message)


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
