"""Entry point of xbox-elite-controller.exe (PyInstaller) and of `python main.py`: the plugin's composition root is in
src/elite_controller/main.py.

xbox-elite-controller.exe -port <port> -pluginUUID <uuid> -registerEvent <event> -info <json>
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from elite_controller.main import main  # noqa: E402

if __name__ == "__main__":
    main()
