from __future__ import annotations

import threading
from types import TracebackType
from typing import Any, Self

from mac_hud_overlay.content import CustomView, HUDContent, Text
from mac_hud_overlay.style import HUDStyle


class HUD:
  """A click-through macOS HUD overlay."""

  def __init__(
    self,
    content: HUDContent,
    *,
    style: HUDStyle | None = None,
  ) -> None:
    if not isinstance(content, (Text, CustomView)):
      raise TypeError("HUD content must be Text or CustomView")

    self._content = content
    self._style = style or HUDStyle()
    self._backend: Any | None = None
    self._app: Any | None = None
    self._window: Any | None = None

  @property
  def is_visible(self) -> bool:
    return self._window is not None

  def show(self) -> None:
    self._require_main_thread()
    if self.is_visible:
      return

    backend = self._get_backend()
    app = self._get_app()
    window = backend.create_overlay_window(self._style)
    content_view = backend.render_content(self._content, self._style)
    window.contentView().addSubview_(content_view)
    window.orderFrontRegardless()

    self._window = window
    backend.pump_events(app)

  def close(self) -> None:
    self._require_main_thread()
    if self._window is None:
      return

    window = self._window
    self._window = None
    window.close()
    self._get_backend().pump_events(self._get_app())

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
      self._app = self._get_backend().get_app()
    return self._app

  def _get_backend(self) -> Any:
    if self._backend is None:
      from mac_hud_overlay.backend import AppKitBackend

      self._backend = AppKitBackend()
    return self._backend

  def _require_main_thread(self) -> None:
    if threading.current_thread() is not threading.main_thread():
      raise RuntimeError("mac-hud-overlay must be used from the main thread")
