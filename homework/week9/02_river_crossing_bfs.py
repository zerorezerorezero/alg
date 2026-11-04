#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
狼、羊、甘藍菜過河問題 —— 廣度優先搜尋 (Breadth-First Search, BFS)

問題：
    農夫要帶一隻狼、一隻羊、一顆甘藍菜過河。
    船上一次只能載農夫和「一樣東西」（農夫也可以自己划船）。
    如果農夫不在，狼會吃羊，羊會吃甘藍菜。
    請問要怎麼過河，才能讓大家都平安到達對岸？

狀態表示：
    (人, 狼, 羊, 菜)
    0 = 在出發岸
    1 = 在對岸

例如：
    (0, 0, 0, 0) = 一開始全部都在出發岸
    (1, 0, 1, 0) = 人帶羊到了對岸，狼和菜還在出發岸

BFS 的想法：
    像水波一樣，先看「走一步」能到的所有狀態，
    再看「走兩步」能到的狀態，依此類推。
    因為是一層一層往外擴散，所以第一次找到目標時，
    一定就是「最少趟數」的答案。
"""

from __future__ import annotations

from collections import deque
from typing import Dict, Iterator, List, Optional, Tuple

State = Tuple[int, int, int, int]

ROLES = ["人", "狼", "羊", "甘藍菜"]
START: State = (0, 0, 0, 0)
GOAL: State = (1, 1, 1, 1)


def is_safe(state: State) -> bool:
    """
    判斷這個狀態是否安全。

    規則是：
        如果農夫不在羊身邊，羊又不能和狼單獨在一起，
        羊也不能和甘藍菜單獨在一起。
    """
    farmer, wolf, goat, cabbage = state

    if farmer != goat:
        if wolf == goat:
            return False
        if goat == cabbage:
            return False

    return True


def neighbors(state: State) -> Iterator[State]:
    """
    列出這個狀態「走一步」可以到達的所有狀態。

    農夫一定要過河，而且可以選擇：
        1. 自己一個人過去
        2. 帶走一個和他同一岸的東西
    """
    farmer = state[0]
    other_side = 1 - farmer

    # 農夫自己過河
    yield (other_side, state[1], state[2], state[3])

    # 農夫帶走一樣東西（那樣東西必須和農夫在同一岸）
    for index in range(1, 4):
        if state[index] == farmer:
            new_state = list(state)
            new_state[0] = other_side
            new_state[index] = other_side
            yield tuple(new_state)  # type: ignore[return-value]


def bfs(start: State, goal: State) -> Optional[List[State]]:
    """
    用 BFS 找出從 start 到 goal 的最短路徑（最少趟數）。

    回傳狀態串列；找不到時回傳 None。
    """
    queue: deque[State] = deque([start])
    parent: Dict[State, Optional[State]] = {start: None}

    while queue:
        current = queue.popleft()

        if current == goal:
            return reconstruct_path(parent, current)

        for nxt in neighbors(current):
            if nxt in parent or not is_safe(nxt):
                continue
            parent[nxt] = current
            queue.append(nxt)

    return None


def reconstruct_path(
    parent: Dict[State, Optional[State]],
    goal: State,
) -> List[State]:
    """從 goal 沿著 parent 一路往回找，還原出整條路徑。"""
    path: List[State] = []
    current: Optional[State] = goal

    while current is not None:
        path.append(current)
        current = parent[current]

    path.reverse()
    return path


def describe_move(before: State, after: State) -> str:
    """用一句話描述從 before 到 after 這一步做了什麼。"""
    direction = "出發岸 -> 對岸" if after[0] == 1 else "對岸 -> 出發岸"

    moved_item = None
    for index in range(1, 4):
        if before[index] != after[index]:
            moved_item = ROLES[index]
            break

    if moved_item is None:
        return f"人自己划船（{direction}）"
    return f"人帶{moved_item}（{direction}）"


def format_state(state: State) -> str:
    """把狀態轉成人看得懂的文字。"""
    left = [ROLES[i] for i in range(4) if state[i] == 0]
    right = [ROLES[i] for i in range(4) if state[i] == 1]

    left_text = "、".join(left) if left else "（空）"
    right_text = "、".join(right) if right else "（空）"
    return f"出發岸：[{left_text}] ｜ 對岸：[{right_text}]"


def main() -> None:
    print("=" * 60)
    print("狼、羊、甘藍菜過河問題 —— BFS 廣度優先搜尋")
    print("=" * 60)
    print()
    print("狀態格式：(人, 狼, 羊, 甘藍菜)，0=出發岸、1=對岸")
    print()

    path = bfs(START, GOAL)

    if path is None:
        print("找不到安全的過河方法。")
        return

    print(f"最少需要 {len(path) - 1} 趟。")
    print()
    print(f"初始狀態：{format_state(path[0])}  {path[0]}")

    for step in range(1, len(path)):
        before = path[step - 1]
        after = path[step]
        print(f"第 {step} 趟：{describe_move(before, after)}")
        print(f"         {format_state(after)}  {after}")

    print()
    print("每一趟的狀態變化：")
    print(" -> ".join(str(state) for state in path))


if __name__ == "__main__":
    main()
