#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
老鼠走迷宮問題 —— 深度優先搜尋 (Depth-First Search, DFS)

迷宮用二維陣列表示：
    0 = 可以走的格子
    1 = 牆壁

DFS 的想法：
    從起點開始，先選一個方向一直走，能走就一直走；
    走到死路就「退回上一個路口」，再換下一個方向。
    這種「一條路走到底，碰到牆再回頭」的策略就是 DFS。
"""

from __future__ import annotations

from typing import List, Optional, Tuple

Cell = Tuple[int, int]

# 迷宮地圖：0 是通道，1 是牆壁
MAZE: List[List[int]] = [
    [0, 1, 0, 0, 0, 0, 0],
    [0, 1, 0, 1, 1, 1, 0],
    [0, 0, 0, 1, 0, 0, 0],
    [1, 1, 0, 1, 0, 1, 1],
    [0, 0, 0, 0, 0, 1, 0],
    [0, 1, 1, 1, 0, 0, 0],
    [0, 0, 0, 1, 0, 1, 0],
]

START: Cell = (0, 0)
GOAL: Cell = (6, 6)

# 嘗試方向的順序：上、右、下、左。
# 改變這個順序，DFS 找到的路徑可能不一樣。
# 這個順序會讓 DFS 先繞到右上角，再回到終點，
# 正好可以示範「DFS 找到的路不一定是捷徑」。
DIRECTIONS: List[Cell] = [(-1, 0), (0, 1), (1, 0), (0, -1)]


def in_bounds(maze: List[List[int]], cell: Cell) -> bool:
    """判斷座標是否還在迷宮範圍內。"""
    row, col = cell
    return 0 <= row < len(maze) and 0 <= col < len(maze[0])


def is_walkable(maze: List[List[int]], cell: Cell) -> bool:
    """判斷這一格是不是可以走的通道。"""
    row, col = cell
    return in_bounds(maze, cell) and maze[row][col] == 0


def find_path_dfs(
    maze: List[List[int]],
    start: Cell,
    goal: Cell,
) -> Tuple[Optional[List[Cell]], List[Cell]]:
    """
    用 DFS 尋找從 start 到 goal 的一條路徑。

    回傳：
        (path, explored)
        path     = 找到的路徑（座標串列）；找不到時是 None
        explored = DFS 實際拜訪過的格子順序
    """
    visited: set[Cell] = {start}
    path: List[Cell] = [start]
    explored: List[Cell] = [start]

    def dfs(current: Cell) -> bool:
        # 抵達目標，沿著目前的 path 回傳成功
        if current == goal:
            return True

        # 依序嘗試四個方向
        for dr, dc in DIRECTIONS:
            nxt = (current[0] + dr, current[1] + dc)

            if not is_walkable(maze, nxt) or nxt in visited:
                continue

            visited.add(nxt)
            explored.append(nxt)
            path.append(nxt)

            if dfs(nxt):
                return True

            # 這條路走不通：退回上一步（回溯）
            path.pop()

        return False

    if dfs(start):
        return path, explored
    return None, explored


def print_maze(maze: List[List[int]], path: Optional[List[Cell]]) -> None:
    """把迷宮與找到的路徑畫成文字圖。"""
    path_set = set(path) if path else set()

    for row in range(len(maze)):
        line = []
        for col in range(len(maze[0])):
            cell = (row, col)
            if cell == START:
                line.append("S")
            elif cell == GOAL:
                line.append("E")
            elif maze[row][col] == 1:
                line.append("#")
            elif cell in path_set:
                line.append("*")
            else:
                line.append(".")
        print(" ".join(line))


def main() -> None:
    print("=" * 60)
    print("老鼠走迷宮問題 —— DFS 深度優先搜尋")
    print("=" * 60)

    path, explored = find_path_dfs(MAZE, START, GOAL)

    print(f"起點：{START}，終點：{GOAL}")
    print(f"DFS 總共拜訪了 {len(explored)} 個格子。")

    if path is None:
        print("很抱歉，這個迷宮沒有路徑。")
        print_maze(MAZE, None)
        return

    print(f"找到路徑！路徑長度 = {len(path)} 格（包含起點與終點）。")
    print()
    print("圖例：S=起點、E=終點、*=路徑、#=牆壁、.=通道")
    print_maze(MAZE, path)
    print()
    print("路徑座標：")
    print(" -> ".join(str(cell) for cell in path))


if __name__ == "__main__":
    main()
