"""Entry point: `python -m sunday` launches the local text chat app."""

from __future__ import annotations

import sys

from sunday.core.config import load_settings
from sunday.core.errors import ConfigError


def main() -> int:
    try:
        settings = load_settings()
    except ConfigError as exc:
        print(f"SUNDAY configuration error: {exc}", file=sys.stderr)
        return 2
    from sunday.ui.app import SundayApp

    app = SundayApp(settings)
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
