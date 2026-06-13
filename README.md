# mac-hud-overlay

Create a small click-through macOS HUD overlay from Python.

```python
from time import sleep

from mac_hud_overlay import create

with create("Click-through overlay") as hud:
  sleep(3)

print("closed")
```

The overlay is shown while the context manager is open and closes automatically
when the block exits, including exception exits.

Call `create()` and `HUD` methods from the Python main thread.
