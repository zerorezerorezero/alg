#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NPC 搜尋玩家問題 —— A* 搜尋演算法 (A-Star)

情境：
    遊戲中的 NPC 要在地圖上找到玩家，中間有牆壁不能穿過。
    NPC 每次可以往上下左右走一格。
    我們希望 NPC 不要像無頭蒼蠅一樣亂找，而是「朝玩家方向」優先搜尋。

A* 的核心公式：
    f(n) = g(n) + h(n)

    g(n)：從起點走到 n 的實際花費（這裡每走一格花費 1）
    h(n)：從 n 到目標的「預估」花費（這裡用曼哈頓距離）
    f(n)：經過 n 走到目標的預估總花費

A* 每次從待探索的格子中，挑 f(n) 最小的格子優先展開。
因為 h(n) 是樂觀的預估（不會高估），所以 A* 找到的路徑仍然是最短的，
但通常會比 BFS 少拜訪很多格子。
"""

from __future__ import annotations

import heapq
from collections import deque
from typing import Dict, List, Optional, Tuple

Cell = Tuple[int, int]

# 地圖：
#   # = 牆壁
#   . = 可以走的路
#   N = NPC（搜尋起點）
#   P = 玩家（搜尋目標）
MAP: List[str] = [
    "#############",
    "#N....#.....#",
    "#.##..#.###.#",
    "#.#...#...#.#",
    "#.#.#####.#.#",
    "#...#.....#.#",
    "###.#.###.#.#",
    "#...#.#...#.#",
    "#.###.#.###.#",
    "#.....#....P#",
    "#############",
]

DIRECTIONS: List[Cell] = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # 上、下、左、右


def find_symbol(grid: List[str], symbol: str) -> Cell:
    """找出地圖中某個符號的座標。"""
    for row, line in enumerate(grid):
        col = line.find(symbol)
        if col != -1:
            return (row, col)
    raise ValueError(f"地圖中找不到符號 {symbol}")


def in_bounds(grid: List[str], cell: Cell) -> bool:
    row, col = cell
    return 0 <= row < len(grid) and 0 <= col < len(grid[0])


def is_walkable(grid: List[str], cell: Cell) -> bool:
    row, col = cell
    return in_bounds(grid, cell) and grid[row][col] != "#"


def neighbors(grid: List[str], cell: Cell) -> List[Cell]:
    """回傳上下左右可以走的鄰居。"""
    row, col = cell
    result: List[Cell] = []

    for dr, dc in DIRECTIONS:
        nxt = (row + dr, col + dc)
        if is_walkable(grid, nxt):
            result.append(nxt)

    return result


def manhattan(a: Cell, b: Cell) -> int:
    """曼哈頓距離：只能上下左右走時，兩格之間的最短距離。"""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def reconstruct_path(
    parent: Dict[Cell, Optional[Cell]],
    goal: Cell,
) -> List[Cell]:
    """沿著 parent 指標把路徑還原出來。"""
    path: List[Cell] = []
    current: Optional[Cell] = goal

    while current is not None:
        path.append(current)
        current = parent[current]

    path.reverse()
    return path


def astar(
    grid: List[str],
    start: Cell,
    goal: Cell,
) -> Tuple[Optional[List[Cell]], int]:
    """
    A* 搜尋。

    回傳：
        (path, expanded)
        path     = 找到的最短路徑；找不到時是 None
        expanded = 實際展開（拜訪）的節點數量
    """
    # heap 裡放 (f, g, 座標)，每次弹出 f 最小的節點
    open_heap: List[Tuple[int, int, Cell]] = [(manhattan(start, goal), 0, start)]

    g_score: Dict[Cell, int] = {start: 0}
    parent: Dict[Cell, Optional[Cell]] = {start: None}
    closed: set[Cell] = set()
    expanded = 0

    while open_heap:
        _, current_g, current = heapq.heappop(open_heap)

        # 同一個節點可能被放進 heap 多次，舊的資料直接跳過
        if current in closed:
            continue

        closed.add(current)
        expanded += 1

        if current == goal:
            return reconstruct_path(parent, goal), expanded

        for nxt in neighbors(grid, current):
            tentative_g = current_g + 1  # 每走一格成本為 1

            if tentative_g < g_score.get(nxt, float("inf")):
                g_score[nxt] = tentative_g
                parent[nxt] = current
                f = tentative_g + manhattan(nxt, goal)
                heapq.heappush(open_heap, (f, tentative_g, nxt))

    return None, expanded


def bfs(
    grid: List[str],
    start: Cell,
    goal: Cell,
) -> Tuple[Optional[List[Cell]], int]:
    """
    廣度優先搜尋，用來和 A* 比較。

    回傳 (path, expanded)，意義和 astar() 相同。
    """
    queue: deque[Cell] = deque([start])
    parent: Dict[Cell, Optional[Cell]] = {start: None}
    expanded = 0

    while queue:
        current = queue.popleft()
        expanded += 1

        if current == goal:
            return reconstruct_path(parent, goal), expanded

        for nxt in neighbors(grid, current):
            if nxt not in parent:
                parent[nxt] = current
                queue.append(nxt)

    return None, expanded


def print_map(grid: List[str], path: Optional[List[Cell]]) -> None:
    """把地圖與路徑畫成文字圖。"""
    path_set = set(path) if path else set()

    for row, line in enumerate(grid):
        chars: List[str] = []
        for col, original in enumerate(line):
            cell = (row, col)
            if original == "N":
                chars.append("N")
            elif original == "P":
                chars.append("P")
            elif original == "#":
                chars.append("#")
            elif cell in path_set:
                chars.append("*")
            else:
                chars.append(".")
        print("".join(chars))


def main() -> None:
    print("=" * 60)
    print("NPC 搜尋玩家問題 —— A* 搜尋演算法")
    print("=" * 60)

    start = find_symbol(MAP, "N")
    goal = find_symbol(MAP, "P")

    print(f"NPC 起點：{start}")
    print(f"玩家位置：{goal}")
    print()

    astar_path, astar_expanded = astar(MAP, start, goal)
    bfs_path, bfs_expanded = bfs(MAP, start, goal)

    if astar_path is None:
        print("A* 找不到通往玩家的路徑。")
        return

    print("圖例：N=NPC、P=玩家、*=路徑、#=牆壁、.=通道")
    print_map(MAP, astar_path)
    print()
    print(f"A* 路徑長度：{len(astar_path) - 1} 步")
    print(f"A* 展開節點數：{astar_expanded}")
    print()
    print("和 BFS 比較：")
    print(f"  BFS 路徑長度：{len(bfs_path) - 1 if bfs_path else '無'}")
    print(f"  BFS 展開節點數：{bfs_expanded}")
    print()
    print("路徑座標：")
    print(" -> ".join(str(cell) for cell in astar_path))


if __name__ == "__main__":
    main()
