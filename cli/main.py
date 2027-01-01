#!/usr/bin/env python3
"""Entrypoint local para ejecutar extension-spec desde el repositorio."""

import sys
from pathlib import Path

CLI_DIR = Path(__file__).resolve().parent
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec.__main__ import main

if __name__ == "__main__":
    raise SystemExit(main())
