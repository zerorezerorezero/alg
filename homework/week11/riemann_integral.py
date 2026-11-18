"""
黎曼積分 integral(f, low, high)
=================================

题目要求的函数：integral(f, low, high)
    n 由 low / high 阵列的长度自动决定，不需要另外传入。

做法（中点黎曼和）：
    1. 每一维切成 steps 段（可用关键字参数调整，预设 10）
    2. 取每一小格的中点
    3. 把中点代入 f，全部加起来
    4. 乘以每一小格的体积 = (各维宽度的乘积) / steps^n

注意：
    需要 steps^n 次函数评估。
    2^100 ≈ 1.27e30，就算全世界的电脑算到宇宙毁灭也算不完，
    这就是所谓的「维度灾难」。高维请改用蒙地卡罗法。

执行方式：
    python riemann_integral.py
"""

from __future__ import annotations

import math
from itertools import product
from typing import Callable, Sequence

Vector = Sequence[float]
NDFunc = Callable[[list[float]], float]


def integral(
    f: NDFunc,
    low: Vector,
    high: Vector,
    steps: int = 10,
) -> float:
    """
    以中点黎曼和计算 n 维积分。

    参数：
        f     : 函数，输入是 list 坐标，例如 f([x1, x2, ..., xn])
        low   : 每一维的下界，长度 = n
        high  : 每一维的上界，长度 = n
        steps : 每一维切的段数（预设 10），总评估次数 = steps^n

    回传：
        积分的近似值
    """
    low, high = list(low), list(high)
    if len(low) != len(high):
        raise ValueError("low 與 high 的長度必須相同（n 由它們決定）")
    n = len(low)
    if n == 0:
        raise ValueError("至少需要 1 維")
    if steps < 1:
        raise ValueError("steps 必須 >= 1")

    widths = [hi - lo for lo, hi in zip(low, high)]
    if any(w < 0 for w in widths):
        raise ValueError("每一維都必須满足 low <= high")

    box_volume = math.prod(widths)
    cell_volume = box_volume / (steps ** n)

    total = 0.0
    for idx in product(range(steps), repeat=n):
        # 每一格的中点：low + (i + 0.5) * width / steps
        point = [lo + (i + 0.5) * w / steps
                 for lo, w, i in zip(low, widths, idx)]
        total += f(point)

    return total * cell_volume


def grid_point_count(n: int, steps: int) -> int:
    """計算 n 維、每維 steps 段需要評估幾個點：steps^n。"""
    return steps ** n


# ---------------------------------------------------------------------------
# 題目指定的測試函數
# ---------------------------------------------------------------------------
def sum_of_squares(x: list[float]) -> float:
    """f(x) = x1^2 + x2^2 + ... + xn^2"""
    return sum(xi * xi for xi in x)


# ---------------------------------------------------------------------------
# 主題 5：1 維、2 維、5 維、100 維
# ---------------------------------------------------------------------------
def main() -> None:
    print("=" * 78)
    print("主題 5：黎曼積分 integral(f, low, high)")
    print("f(x) = x1^2 + ... + xn^2 ,  low = [0]*n , high = [1]*n")
    print("精確解 = n/3  （因為每一維的 INT0^1 xi^2 dxi = 1/3）")
    print("=" * 78)
    print(f"{'維度':>4} {'steps':>6} {'取樣點數':>16} {'估計值':>14} {'精確值':>12} {'誤差':>10}")
    print("-" * 78)

    for n in (1, 2, 5, 100):
        low = [0.0] * n
        high = [1.0] * n

        if n <= 2:
            steps = 100
        elif n == 5:
            steps = 10          # 10^5 = 100,000 個點，還可以接受
        else:
            # 100 維時，steps=2 就需要 2^100 ≈ 1.27e30 個點，根本不可能。
            # 唯一跑得動的是 steps=1（只取超立方體正中央一點）。
            steps = 1

        points = grid_point_count(n, steps)
        estimate = integral(sum_of_squares, low, high, steps=steps)
        exact = n / 3
        print(f"{n:>4} {steps:>6} {points:>16,} {estimate:>14.6f} {exact:>12.6f} {abs(estimate-exact):>10.6f}")

    print("\n注意：100 維時 steps=2 需要", f"{grid_point_count(100, 2):,}", "個點")
    print("     -> 不可能算完，因此黎曼法在高維度會失效。")


if __name__ == "__main__":
    main()
