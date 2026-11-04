#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
八皇后問題 —— 深度優先搜尋 (DFS) + 回溯 (Backtracking)

問題：
    在 8 x 8 的棋盤上放 8 個皇后，
    任兩個皇后不能在同一列、同一行、同一條斜線上。
    請問總共有幾種放法？其中一種怎麼放？

DFS + 回溯的想法：
    一列一列往下放。每列挑一個位置放皇后，
    如果這個位置會和前面的皇后互相攻擊，就換下一個位置。
    如果一整列都找不到安全的位置，就退回上一列，換一個位置重試。

    這就像走迷宮：先往一個方向走，走不通就退回上一個路口。
"""

from __future__ import annotations

from typing import List


def solve_n_queens(n: int, find_all: bool = False) -> List[List[int]]:
    """
    求解 n 皇后問題。

    參數：
        n         = 棋盤大小
        find_all  = True 表示找出所有解；False 表示找到第一組就停

    回傳：
        每個解都是一個長度 n 的串列，
        solution[row] = 皇后放在第 row 列的第幾個 column。
    """
    solutions: List[List[int]] = []
    queens: List[int] = []          # queens[row] = 這一列皇后所在的欄位
    used_columns: set[int] = set()  # 已經被佔用的欄
    used_diag1: set[int] = set()    # 左上到右下的斜線：row - col
    used_diag2: set[int] = set()    # 右上到左下的斜線：row + col

    def backtrack(row: int) -> bool:
        """嘗試在第 row 列放一個皇后；回傳 True 表示可以停止搜尋。"""
        if row == n:
            solutions.append(queens.copy())
            # 如果只要找第一組，就在找到時回傳 True，讓遞迴提早結束
            return not find_all

        for col in range(n):
            diag1 = row - col
            diag2 = row + col

            # 這個位置會被攻擊，跳過（剪枝）
            if col in used_columns or diag1 in used_diag1 or diag2 in used_diag2:
                continue

            # 放下皇后
            queens.append(col)
            used_columns.add(col)
            used_diag1.add(diag1)
            used_diag2.add(diag2)

            if backtrack(row + 1):
                return True

            # 回溯：拿起皇后，換下一個欄位試試看
            queens.pop()
            used_columns.remove(col)
            used_diag1.remove(diag1)
            used_diag2.remove(diag2)

        return False

    backtrack(0)
    return solutions


def print_board(solution: List[int]) -> None:
    """把一組解畫成棋盤。Q 代表皇后，. 代表空格。"""
    n = len(solution)

    # 上方欄位編號
    print("    " + " ".join(str(col) for col in range(n)))
    print("   " + "-" * (2 * n + 1))

    for row in range(n):
        cells = ["Q" if solution[row] == col else "." for col in range(n)]
        print(f"{row} | " + " ".join(cells))


def main() -> None:
    print("=" * 60)
    print("八皇后問題 —— DFS + 回溯")
    print("=" * 60)
    print()

    # 先找第一組解，示範棋盤長什麼樣子
    first_solutions = solve_n_queens(8, find_all=False)

    if not first_solutions:
        print("找不到任何解。")
        return

    first = first_solutions[0]
    print("找到的第一組解（Q = 皇后）：")
    print_board(first)
    print()
    print(f"每一列的皇后欄位：{first}")
    print()

    # 再找全部的解，驗證總數
    all_solutions = solve_n_queens(8, find_all=True)
    print(f"8 皇后總共有 {len(all_solutions)} 組解。")
    print()

    # 用 4 皇后做小測試，方便驗證程式是否正確
    four_queen_solutions = solve_n_queens(4, find_all=True)
    print(f"小測試：4 皇后總共有 {len(four_queen_solutions)} 組解。")
    for index, solution in enumerate(four_queen_solutions, start=1):
        print(f"\n4 皇后第 {index} 組解：")
        print_board(solution)


if __name__ == "__main__":
    main()
