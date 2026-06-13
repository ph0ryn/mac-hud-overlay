# mac-hud-overlay

Create small click-through macOS HUD overlays from Python.

```python
from time import sleep

from mac_hud_overlay import HUD, HUDStyle, Text, TextStyle

hud_style = HUDStyle(
  width=720,
  height=96,
  vertical_position="top",
  y_offset=96,
  background_color="#151515",
  background_alpha=0.82,
  corner_radius=24,
)

text_style = TextStyle(
  color="#f8f8f8",
  font_size=32,
  padding_x=32,
)

with HUD(Text("Click-through overlay", style=text_style), style=hud_style):
  sleep(3)
```

The overlay is shown while the context manager is open and closes automatically
when the block exits, including exception exits.

Call `HUD` methods from the Python main thread.

You can also provide a custom AppKit view.

```python
from time import sleep

import AppKit

from mac_hud_overlay import CustomView, HUD, HUDStyle


def make_view(context):
  view = AppKit.NSView.alloc().initWithFrame_(AppKit.NSMakeRect(0, 0, context.width, context.height))
  view.setWantsLayer_(True)
  view.layer().setBackgroundColor_(AppKit.NSColor.systemBlueColor().CGColor())
  return view


style = HUDStyle(
  width=240,
  height=72,
  horizontal_position="right",
  vertical_position="bottom",
  x_offset=32,
  y_offset=32,
  corner_radius=18,
)

with HUD(CustomView(make_view), style=style):
  sleep(1)
```
