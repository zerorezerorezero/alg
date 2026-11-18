"""
數值微分與數值積分（單變數 + n 變數）
========================================

只使用 Python 標準庫，不需要安裝任何套件。

這個檔案包含：
  1. 單變數數值微分：derivative()
  2. 單變數數值積分：trapezoid()、simpson()
  3. n 變數數值微分（梯度）：gradient()
  4. n 變數數值積分（超體積）：integrate_nd()

執行方式：
    python numerical.py

約定：
  - 單變數函數：f(x) 中的 x 是「純量」（一個數字）。
  - n 變數函數：f(x) 中的 x 是「list」，例如 x = [0.2, 0.5, ...]。
"""

from __future__ import annotations

import math
from itertools import product
from typing import Callable, Sequence

Vector = Sequence[float]
NDFunc = Callable[[list[float]], float]


# ---------------------------------------------------------------------------
# 1. 單變數數值微分
# ---------------------------------------------------------------------------
def derivative(
    f: Callable[[float], float],
    x: float,
    h: float = 1e-5,
    method: str = "central",
) -> float:
    """
    用有限差分逼近 f'(x)。

    method:
      "forward" : (f(x+h) - f(x)) / h，誤差 O(h)
      "backward": (f(x) - f(x-h)) / h，誤差 O(h)
      "central" : (f(x+h) - f(x-h)) / (2h)，誤差 O(h^2)，最準，預設用這個。
    """
    if h <= 0:
        raise ValueError("h 必須是正數")

    if method == "forward":
        return (f(x + h) - f(x)) / h
    if method == "backward":
        return (f(x) - f(x - h)) / h
    if method == "central":
        return (f(x + h) - f(x - h)) / (2 * h)
    raise ValueError("method 只能是 forward / backward / central")


# ---------------------------------------------------------------------------
# 2. 單變數數值積分
# ---------------------------------------------------------------------------
def trapezoid(f: Callable[[float], float], a: float, b: float, n: int = 1000) -> float:
    """
    複合梯形法：把 [a, b] 切 n 段，每段的面積用梯形近似。

    公式： h * ( 0.5*f(x0) + f(x1) + ... + f(x_{n-1}) + 0.5*f(xn) )
    其中 h = (b-a)/n。
    """
    if n < 1:
        raise ValueError("n 必須 >= 1")
    h = (b - a) / n
    total = 0.5 * f(a) + 0.5 * f(b)
    for i in range(1, n):
        total += f(a + i * h)
    return total * h


def simpson(f: Callable[[float], float], a: float, b: float, n: int = 1000) -> float:
    """
    複合 Simpson 法：每兩段用一個二次拋物線近似，精確度比梯形法高。

    n 必須是偶數。
    公式： h/3 * [ f(x0) + 4*f(x1) + 2*f(x2) + 4*f(x3) + ... + f(xn) ]
    """
    if n < 2 or n % 2 != 0:
        raise ValueError("Simpson 法的 n 必須是偶數且 >= 2")
    h = (b - a) / n
    total = f(a) + f(b)
    for i in range(1, n):
        total += (4 if i % 2 else 2) * f(a + i * h)
    return total * h / 3


# ---------------------------------------------------------------------------
# 3. n 變數數值微分：梯度
# ---------------------------------------------------------------------------
def gradient(f: NDFunc, x: Vector, h: float = 1e-5) -> list[float]:
    """
    梯度 ∇f(x) = [∂f/∂x1, ∂f/∂x2, ..., ∂f/∂xn]。

    每一維都用中央差分：
        ∂f/∂xi ≈ (f(x + h*ei) - f(x - h*ei)) / (2h)
    其中 ei 是第 i 維為 1、其他為 0 的單位向量。
    """
    if h <= 0:
        raise ValueError("h 必須是正數")

    point = list(x)
    n = len(point)
    if n == 0:
        return []

    grad = []
    for i in range(n):
        plus = point.copy()
        minus = point.copy()
        plus[i] += h
        minus[i] -= h
        grad.append((f(plus) - f(minus)) / (2 * h))
    return grad


# ---------------------------------------------------------------------------
# 4. n 變數數值積分（超體積）
# ---------------------------------------------------------------------------
def integrate_nd(f: NDFunc, low: Vector, high: Vector, steps: int = 20) -> float:
    """
    用「張量積梯形法」計算 n 維積分。

    每一維都切 steps 段，總共 (steps+1)^n 個取樣點。
    這在維度很高時會爆炸（維度災難），只適合低維度使用。

    1 維時結果等同 trapezoid()。
    """
    low, high = list(low), list(high)
    if len(low) != len(high):
        raise ValueError("low 與 high 的長度必須相同")
    if steps < 1:
        raise ValueError("steps 必須 >= 1")

    n = len(low)
    if n == 0:
        return f([])

    widths = [hi - lo for lo, hi in zip(low, high)]
    if any(w < 0 for w in widths):
        raise ValueError("每一維都必須满足 low <= high")

    # 梯形法權重：兩端 0.5，中間 1.0
    weights = [0.5] + [1.0] * (steps - 1) + [0.5]
    cell_volume = math.prod(w / steps for w in widths)

    total = 0.0
    for idx in product(range(steps + 1), repeat=n):
        point = [lo + i * w / steps for lo, w, i in zip(low, widths, idx)]
        weight = math.prod(weights[i] for i in idx)
        total += weight * f(point)
    return total * cell_volume


def grid_point_count(n: int, steps: int) -> int:
    """回傳 n 維、每維 steps 段時需要的取樣點數 (steps+1)^n。"""
    return (steps + 1) ** n


# ---------------------------------------------------------------------------
# 範例
# ---------------------------------------------------------------------------
def main() -> None:
    print("=" * 60)
    print("1. 單變數數值微分")
    print("=" * 60)
    square = lambda x: x * x
    exact_d = 2 * 3  # f(x)=x^2 在 x=3 的微分 = 6
    for method in ("forward", "backward", "central"):
        approx = derivative(square, 3, method=method)
        print(f"  f(x)=x^2, f'(3), {method:8s} = {approx:.8f}  (精確值 {exact_d})")

    print("\n" + "=" * 60)
    print("2. 單變數數值積分")
    print("=" * 60)
    exact_i = 1 / 3  # ∫0^1 x^2 dx = 1/3
    print(f"  梯形法  INT0^1 x^2 dx = {trapezoid(square, 0, 1, 1000):.8f}  (精確值 {exact_i:.8f})")
    print(f"  Simpson INT0^1 x^2 dx = {simpson(square, 0, 1, 1000):.8f}  (精確值 {exact_i:.8f})")

    print("\n" + "=" * 60)
    print("3. n 變數數值微分（梯度）")
    print("=" * 60)
    f2 = lambda xs: xs[0] ** 2 + xs[1] ** 2 + xs[2] ** 2
    point = [1.0, 2.0, 3.0]
    print(f"  f(x)=x1^2+x2^2+x3^2 在 {point} 的梯度")
    print(f"  gradient = {[round(g, 6) for g in gradient(f2, point)]}  (精確值 [2, 4, 6])")

    print("\n" + "=" * 60)
    print("4. n 變數數值積分（超體積）")
    print("=" * 60)
    print(f"  INTINT_(0..1)^2 (x1^2+x2^2) = {integrate_nd(f2, [0, 0], [1, 1], 50):.8f}  (精確值 0.66666667)")
    print(f"  2 維、每維 10 段需要 {grid_point_count(2, 10)} 個點")
    print(f"  5 維、每維 10 段需要 {grid_point_count(5, 10)} 個點")
    print(f"  100 維、每維 10 段需要 {grid_point_count(100, 10)} 個點  <-- 不可能算完！")


if __name__ == "__main__":
    main()
