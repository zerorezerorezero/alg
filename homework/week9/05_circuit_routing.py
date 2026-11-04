#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IC 設計中的電路繞線問題 —— 多種搜尋法比較

什麼是電路繞線？
    晶片上有許多電子元件，元件之間要用金屬線連接。
    我們不能讓線穿過障礙物，也不能讓兩條線在同一個格子重疊。
    繞線（routing）的工作，就是替每一條「線路（net）」找到一條合法路徑。

這個程式用格子（grid）模擬繞線空間：
    . = 可以走
    # = 障礙物（其他元件或不能走的地方）
    A/B/C = 線路的端點

實作的方法：
    1. BFS（Lee 演算法）：像水波一樣一層一層擴散，保證最短。
    2. A*：用曼哈頓距離當估價函數，通常比 BFS 少拜訪很多格子。
    3. Dijkstra + 轉彎成本：把「轉彎」也當成一種花費，
       讓路徑盡量少轉彎（IC 佈局通常喜歡少轉彎、少 via）。
    4. 多條線路依序繞線 + Rip-up & Reroute：
       先到的線路先走，後到的線路被擋住時，
       把先前的線路「拆掉重繞」，換一個順序再試。
"""

from __future__ import annotations

import heapq
from collections import deque
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Sequence, Set, Tuple

Cell = Tuple[int, int]


@dataclass(frozen=True)
class Net:
    """一條要連接的線路：從 start 連到 goal。"""

    label: str
    start: Cell
    goal: Cell


Router = Callable[[List[str], Cell, Cell, Set[Cell]], Tuple[Optional[List[Cell]], int]]

DIRECTIONS: List[Cell] = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # 上、下、左、右

# 繞線空間。中間的牆壁故意留一個「走廊」，讓兩條線路競爭。
GRID: List[str] = [
    "...........",
    "...........",
    "...........",
    "...........",
    "...##.##...",  # 走廊上方牆壁，中間 (4,5) 留給 B 線進入
    "...........",  # 走廊：row 5
    "...#####...",  # 走廊下方牆壁
    "...........",
    "...........",
    "...........",
    "...........",
]

# 三條線路：每條線路有名稱、起點、終點
NETS: List[Net] = [
    Net("A", (5, 0), (5, 10)),
    Net("B", (3, 5), (7, 9)),
    Net("C", (9, 1), (9, 9)),
]


def in_bounds(grid: List[str], cell: Cell) -> bool:
    row, col = cell
    return 0 <= row < len(grid) and 0 <= col < len(grid[0])


def is_walkable(grid: List[str], cell: Cell, blocked: Set[Cell]) -> bool:
    row, col = cell
    return (
        in_bounds(grid, cell)
        and grid[row][col] != "#"
        and cell not in blocked
    )


def neighbors(
    grid: List[str],
    cell: Cell,
    blocked: Set[Cell],
) -> List[Cell]:
    row, col = cell
    result: List[Cell] = []

    for dr, dc in DIRECTIONS:
        nxt = (row + dr, col + dc)
        if is_walkable(grid, nxt, blocked):
            result.append(nxt)

    return result


def manhattan(a: Cell, b: Cell) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def reconstruct_path(
    parent: Dict[Cell, Optional[Cell]],
    goal: Cell,
) -> List[Cell]:
    path: List[Cell] = []
    current: Optional[Cell] = goal

    while current is not None:
        path.append(current)
        current = parent[current]

    path.reverse()
    return path


# ---------------------------------------------------------------------------
# 方法 1：BFS / Lee 演算法
# ---------------------------------------------------------------------------
def route_bfs(
    grid: List[str],
    start: Cell,
    goal: Cell,
    blocked: Set[Cell],
) -> Tuple[Optional[List[Cell]], int]:
    """
    用 BFS 找最短路徑。

    Lee 演算法的概念和 BFS 一樣：
    從起點開始一圈一圈往外標記距離，第一次碰到終點就是最短距離。
    """
    queue: deque[Cell] = deque([start])
    parent: Dict[Cell, Optional[Cell]] = {start: None}
    expanded = 0

    while queue:
        current = queue.popleft()
        expanded += 1

        if current == goal:
            return reconstruct_path(parent, goal), expanded

        for nxt in neighbors(grid, current, blocked):
            if nxt not in parent:
                parent[nxt] = current
                queue.append(nxt)

    return None, expanded


# ---------------------------------------------------------------------------
# 方法 2：A*
# ---------------------------------------------------------------------------
def route_astar(
    grid: List[str],
    start: Cell,
    goal: Cell,
    blocked: Set[Cell],
) -> Tuple[Optional[List[Cell]], int]:
    """
    用 A* 找最短路徑。

    f(n) = g(n) + h(n)
    g(n) = 從起點走到 n 的步數
    h(n) = 曼哈頓距離（樂觀預估，保證不會高估）
    """
    open_heap: List[Tuple[int, int, Cell]] = [(manhattan(start, goal), 0, start)]
    g_score: Dict[Cell, int] = {start: 0}
    parent: Dict[Cell, Optional[Cell]] = {start: None}
    closed: Set[Cell] = set()
    expanded = 0

    while open_heap:
        _, current_g, current = heapq.heappop(open_heap)

        if current in closed:
            continue

        closed.add(current)
        expanded += 1

        if current == goal:
            return reconstruct_path(parent, goal), expanded

        for nxt in neighbors(grid, current, blocked):
            tentative_g = current_g + 1

            if tentative_g < g_score.get(nxt, float("inf")):
                g_score[nxt] = tentative_g
                parent[nxt] = current
                heapq.heappush(
                    open_heap,
                    (tentative_g + manhattan(nxt, goal), tentative_g, nxt),
                )

    return None, expanded


# ---------------------------------------------------------------------------
# 方法 3：Dijkstra + 轉彎成本
# ---------------------------------------------------------------------------
def route_dijkstra_with_turn_cost(
    grid: List[str],
    start: Cell,
    goal: Cell,
    blocked: Set[Cell],
    turn_cost: int = 3,
) -> Tuple[Optional[List[Cell]], int]:
    """
    Dijkstra 搜尋，但「轉彎」要額外付費。

    狀態除了 (row, col)，還要記住「目前往哪個方向走」。
    這樣才能判斷下一步是不是轉彎。

    適合 IC 繞線的原因：
        轉彎通常代表更多的寄生電容、電阻，或需要 via，
        所以我們希望路徑越直越好。
    """
    # 方向編號：0=上、1=下、2=左、3=右、4=還沒開始走
    start_state = (start[0], start[1], 4)

    dist: Dict[Tuple[int, int, int], int] = {start_state: 0}
    parent: Dict[Tuple[int, int, int], Optional[Tuple[int, int, int]]] = {
        start_state: None
    }
    heap: List[Tuple[int, int, int, int]] = [(0, start[0], start[1], 4)]

    expanded = 0
    goal_state: Optional[Tuple[int, int, int]] = None

    while heap:
        cost, row, col, direction = heapq.heappop(heap)
        state = (row, col, direction)

        if cost != dist.get(state):
            continue

        expanded += 1

        if (row, col) == goal:
            goal_state = state
            break

        for next_dir, (dr, dc) in enumerate(DIRECTIONS):
            nxt = (row + dr, col + dc)
            if not is_walkable(grid, nxt, blocked):
                continue

            # 如果已經在走，而且方向改變，就要付轉彎成本
            step_cost = 1
            if direction != 4 and next_dir != direction:
                step_cost += turn_cost

            next_state = (nxt[0], nxt[1], next_dir)
            next_cost = cost + step_cost

            if next_cost < dist.get(next_state, float("inf")):
                dist[next_state] = next_cost
                parent[next_state] = state
                heapq.heappush(
                    heap,
                    (next_cost, nxt[0], nxt[1], next_dir),
                )

    if goal_state is None:
        return None, expanded

    # 把「狀態路徑」還原成「格子路徑」
    states: List[Tuple[int, int, int]] = []
    current: Optional[Tuple[int, int, int]] = goal_state
    while current is not None:
        states.append(current)
        current = parent[current]
    states.reverse()

    path = [(row, col) for row, col, _ in states]
    return path, expanded


# ---------------------------------------------------------------------------
# 多條線路繞線
# ---------------------------------------------------------------------------
def route_all(
    grid: List[str],
    nets: Sequence[Net],
    router: Router,
    order: Optional[Sequence[Net]] = None,
) -> Tuple[Dict[str, List[Cell]], Optional[Net]]:
    """
    依序替每一條線路繞線。

    已經繞好的線路會佔用格子，後面的線路不能再走。
    其他線路的端點也會先保留下來，避免被別人穿過。

    回傳：
        (routes, failed_net)
        routes     = {線路名稱: 路徑}
        failed_net = 繞線失敗的線路；全部成功時是 None
    """
    if order is None:
        order = nets

    blocked: Set[Cell] = set()
    routes: Dict[str, List[Cell]] = {}

    for net in order:
        # 保留「其他線路」的端點，避免這條線穿過別人的接腳
        other_terminals: Set[Cell] = set()
        for other in nets:
            if other.label == net.label:
                continue
            other_terminals.add(other.start)
            other_terminals.add(other.goal)

        path, _ = router(grid, net.start, net.goal, blocked | other_terminals)

        if path is None:
            return routes, net

        routes[net.label] = path
        blocked.update(path)

    return routes, None


def route_all_with_ripup(
    grid: List[str],
    nets: Sequence[Net],
    router: Router,
    max_rounds: int = 10,
) -> Tuple[
    Optional[Dict[str, List[Cell]]],
    List[Net],
    List[Tuple[int, List[str], Optional[str]]],
]:
    """
    多條線路 + Rip-up & Reroute。

    做法：
        1. 先照目前順序繞線。
        2. 如果有線路失敗，就把失敗的線路「拉到最前面」，
           讓它在下一輪優先使用資源（等於把別人的線拆掉重繞）。
        3. 重複直到全部成功，或超過最大輪數。

    回傳：
        (routes, final_order, history)
        routes      = 成功時的路徑表；失敗時是 None
        final_order = 最後一輪使用的順序
        history     = 每一輪的紀錄 (輪次, 順序, 失敗的線路)
    """
    order: List[Net] = list(nets)
    history: List[Tuple[int, List[str], Optional[str]]] = []

    for round_no in range(1, max_rounds + 1):
        routes, failed = route_all(grid, nets, router, order)
        labels = [net.label for net in order]
        failed_label = failed.label if failed is not None else None
        history.append((round_no, labels, failed_label))

        if failed is None:
            return routes, order, history

        # Rip-up：把失敗的線路拉到最前面，下一輪讓它先繞
        order = [failed] + [net for net in order if net.label != failed.label]

    return None, order, history


# ---------------------------------------------------------------------------
# 輸出
# ---------------------------------------------------------------------------
def print_routes(
    grid: List[str],
    routes: Dict[str, List[Cell]],
    nets: Sequence[Net],
) -> None:
    """把多條線路畫在同一張圖上。"""
    canvas: List[List[str]] = [list(row) for row in grid]

    for label, path in routes.items():
        for row, col in path:
            if canvas[row][col] == ".":
                canvas[row][col] = label
            elif canvas[row][col] != label:
                canvas[row][col] = "X"  # 理論上不該重疊，X 代表衝突

    # 端點最後畫，讓它們比較明顯
    for net in nets:
        for row, col in (net.start, net.goal):
            canvas[row][col] = net.label

    print("圖例：A/B/C=各線路與端點、#=障礙物、X=衝突、.=空位")
    for line in canvas:
        print("".join(line))


def print_single_net_comparison() -> None:
    """比較三種單一線路繞線方法。"""
    net = NETS[0]
    blocked: Set[Cell] = set()

    print("=" * 60)
    print("單一線路（Net A）三種方法比較")
    print("=" * 60)
    print(f"起點：{net.start}，終點：{net.goal}")
    print()

    methods: List[Tuple[str, Router]] = [
        ("BFS / Lee", route_bfs),
        ("A*", route_astar),
        ("Dijkstra + 轉彎成本", route_dijkstra_with_turn_cost),
    ]

    for name, router in methods:
        path, expanded = router(GRID, net.start, net.goal, blocked)
        if path is None:
            print(f"{name:<22} 找不到路徑")
            continue
        print(
            f"{name:<22} 路徑長度 = {len(path) - 1:>2} 步，"
            f"展開節點 = {expanded:>3}"
        )

    print()


def print_sequential_demo() -> None:
    """示範「先後順序」對多條線路繞線的影響。"""
    print("=" * 60)
    print("多條線路：順序很重要")
    print("=" * 60)
    print()

    # 故意先繞 A 再繞 B：A 會把中間走廊整條佔住，B 就過不去了
    original_order = list(NETS)
    routes, failed = route_all(GRID, NETS, route_astar, original_order)

    print(f"第一輪順序：{[net.label for net in original_order]}")
    if failed is None:
        print("全部成功。")
    else:
        print(f"線路 {failed.label} 繞線失敗，因為前面的線路把路擋住了。")
        print("目前已成功的線路：", list(routes.keys()))
    print()

    # 使用 Rip-up & Reroute：把失敗的線路拉到最前面重試
    routes, final_order, history = route_all_with_ripup(GRID, NETS, route_astar)

    print("Rip-up & Reroute 過程：")
    for round_no, labels, failed_label in history:
        result = "全部成功" if failed_label is None else f"{failed_label} 失敗"
        print(f"  第 {round_no} 輪：順序 {labels} -> {result}")

    print()
    if routes is None:
        print("超過最大輪數，仍然無法全部繞線成功。")
        return

    print(f"最終成功順序：{[net.label for net in final_order]}")
    print()
    print_routes(GRID, routes, NETS)
    print()
    for label in ("A", "B", "C"):
        print(f"線路 {label} 路徑長度：{len(routes[label]) - 1} 步")


def main() -> None:
    print_single_net_comparison()
    print_sequential_demo()


if __name__ == "__main__":
    main()
