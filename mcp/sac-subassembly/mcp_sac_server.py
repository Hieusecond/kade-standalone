#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kade Standalone MCP Server Wrapper — Autodesk Civil 3D Subassembly Composer (.pkt) cho Kade."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from sac_mcp.server import main

if __name__ == "__main__":
    main()
