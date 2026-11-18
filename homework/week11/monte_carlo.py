"""
蒙地卡羅積分（單變數 + n 變數）
================================

只使用 Python 標準庫（random、math、statistics）。

核心概念：
    積分 ≈ 體積 × f(隨機點) 的平均值

誤差大約是 1/sqrt(N)，跟「維度」無關，所以特別適合高維積分。

執行方式：
    python monte_carlo.py
"""

from __future__ import annotations

import math
import random
import statistics
from typing import Callable, Sequence

Vector = Sequence[float]
NDFunc = Callable[[list[float]], float]


# ---------------------------------------------------------------------------
# 2. 單變數蒙地卡羅積分
# ---------------------------------------------------------------------------
def mc_integrate_1d(
    f: Callable[[float], float],
    a: float,
    b: float,
    n_samples: int = 100_000,
    seed: int | None = None,
) -> tuple[float, float]:
    """
    用蒙地卡羅法估算 ∫a^b f(x) dx。

    回傳 (估計值, 估計標準差)。
    seed 給定時結果可以重現。
    """
    if n_samples < 1:
        raise ValueError("n_samples 必須 >= 1")
    if b < a:
        raise ValueError("必須满足 a <= b")

    rng = random.Random(seed)
    values = [f(rng.uniform(a, b)) for _ in range(n_samples)]

    estimate = (b - a) * statistics.fmean(values)
    if n_samples < 2:
        return estimate, float("nan")

    std_f = statistics.stdev(values)
    stderr = abs(b - a) * std_f / math.sqrt(n_samples)
    return estimate, stderr


# ---------------------------------------------------------------------------
# 4 / 6. n 變數蒙地卡羅積分（超體積）
# ---------------------------------------------------------------------------
def mc_integrate_nd(
    f: NDFunc,
    low: Vector,
    high: Vector,
    n_samples: int = 100_000,
    seed: int | None = None,
) -> tuple[float, float]:
    """
    用蒙地卡羅法估算 n 維積分 ∫...∫ f(x) dx1...dxn。

    low, high 是長度為 n 的序列，代表每一維的上下界。
    回傳 (估計值, 估計標準差)。

    做法：
      1. 在 [low, high] 的超長方體中均勻亂數取 N 個點
      2. 計算每個點的 f 值
      3. 估計值 = 超體積 × f 的平均值
    """
    low, high = list(low), list(high)
    if len(low) != len(high):
        raise ValueError("low 與 high 的長度必須相同")
    if n_samples < 1:
        raise ValueError("n_samples 必須 >= 1")

    widths = [hi - lo for lo, hi in zip(low, high)]
    if any(w < 0 for w in widths):
        raise ValueError("每一維都必須满足 low <= high")
    volume = math.prod(widths)

    rng = random.Random(seed)
    total = 0.0
    total_sq = 0.0
    for _ in range(n_samples):
        point = [rng.uniform(lo, hi) for lo, hi in zip(low, high)]
        value = f(point)
        total += value
        total_sq += value * value

    mean = total / n_samples
    estimate = volume * mean

    # 用 Welford 等價的公式算變異數 var = E[f^2] - E[f]^2
    variance = max(0.0, total_sq / n_samples - mean * mean)
    stderr = volume * math.sqrt(variance / n_samples)
    return estimate, stderr


# ---------------------------------------------------------------------------
# 範例
# ---------------------------------------------------------------------------
def main() -> None:
    print("=" * 60)
    print("2. 單變數蒙地卡羅積分")
    print("=" * 60)
    square = lambda x: x * x
    for n in (1_000, 10_000, 100_000):
        est, err = mc_integrate_1d(square, 0, 1, n_samples=n, seed=42)
        print(f"  N={n:>7,}  INT0^1 x^2 dx ~= {est:.6f} +/- {err:.6f}  (精確值 {1/3:.6f})")

    print("\n" + "=" * 60)
    print("4. n 變數蒙地卡羅積分")
    print("=" * 60)
    f2 = lambda xs: xs[0] ** 2 + xs[1] ** 2
    est, err = mc_integrate_nd(f2, [0, 0], [1, 1], n_samples=100_000, seed=42)
    print(f"  2 維 (x1^2+x2^2) ~= {est:.6f} +/- {err:.6f}  (精確值 {2/3:.6f})")

    f5 = lambda xs: sum(x * x for x in xs)
    est, err = mc_integrate_nd(f5, [0] * 5, [1] * 5, n_samples=100_000, seed=42)
    print(f"  5 維 sum(xi^2)    ~= {est:.6f} +/- {err:.6f}  (精確值 {5/3:.6f})")


if __name__ == "__main__":
    main()
