#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
一次執行 week9 的五個搜尋法範例。

使用方式：
    python run_all.py
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

FILES = [
    "01_mouse_maze_dfs.py",
    "02_river_crossing_bfs.py",
    "03_eight_queens_dfs.py",
    "04_npc_astar.py",
    "05_circuit_routing.py",
]


def main() -> None:
    base_dir = Path(__file__).resolve().parent

    # 如果目前終端機是 UTF-8，就讓子程序也用 UTF-8；
    # 否則沿用系統原本的編碼（例如 Windows 繁體中文的 cp950）。
    env = os.environ.copy()
    if (sys.stdout.encoding or "").lower().replace("-", "") == "utf8":
        env["PYTHONIOENCODING"] = "utf-8"

    for filename in FILES:
        print()
        print("=" * 70, flush=True)
        print(f"執行：{filename}", flush=True)
        print("=" * 70, flush=True)
        subprocess.run(
            [sys.executable, str(base_dir / filename)],
            check=True,
            env=env,
        )

    print()
    print("=" * 70)
    print("五個範例全部執行完畢。")
    print("=" * 70)


if __name__ == "__main__":
    main()
