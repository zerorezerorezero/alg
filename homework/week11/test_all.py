"""
簡單測試（不需要 pytest，直接用 python 執行）
==============================================

執行方式：
    python test_all.py
    或
    python -m pytest test_all.py
"""

import math

from numerical import derivative, gradient, trapezoid, simpson, integrate_nd
from monte_carlo import mc_integrate_1d, mc_integrate_nd
from riemann_integral import integral, sum_of_squares, grid_point_count


def test_derivative() -> None:
    f = lambda x: x * x
    assert abs(derivative(f, 3, method="forward") - 6) < 1e-3
    assert abs(derivative(f, 3, method="central") - 6) < 1e-7
    assert abs(derivative(math.sin, 0, method="central") - 1) < 1e-7


def test_trapezoid_and_simpson() -> None:
    f = lambda x: x * x
    assert abs(trapezoid(f, 0, 1, 1000) - 1 / 3) < 1e-5
    assert abs(simpson(f, 0, 1, 100) - 1 / 3) < 1e-10


def test_gradient() -> None:
    f = lambda xs: sum(x * x for x in xs)
    g = gradient(f, [1, 2, 3])
    assert len(g) == 3
    assert all(abs(a - b) < 1e-6 for a, b in zip(g, [2, 4, 6]))


def test_integrate_nd() -> None:
    f = lambda xs: xs[0] ** 2 + xs[1] ** 2
    assert abs(integrate_nd(f, [0, 0], [1, 1], steps=100) - 2 / 3) < 1e-4


def test_monte_carlo_1d() -> None:
    est, err = mc_integrate_1d(lambda x: x * x, 0, 1, n_samples=50_000, seed=42)
    assert abs(est - 1 / 3) < 5 * err
    assert err > 0


def test_monte_carlo_nd() -> None:
    for n in (1, 2, 5, 100):
        est, err = mc_integrate_nd(sum_of_squares, [0] * n, [1] * n,
                                   n_samples=50_000, seed=7)
        assert abs(est - n / 3) < 5 * err, f"{n} 維誤差太大: {est} vs {n/3}"


def test_riemann_integral() -> None:
    # 1 維
    assert abs(integral(sum_of_squares, [0], [1], steps=1000) - 1 / 3) < 1e-5
    # 2 維
    assert abs(integral(sum_of_squares, [0, 0], [1, 1], steps=100) - 2 / 3) < 1e-4
    # 5 維（10^5 = 100,000 個點）
    assert abs(integral(sum_of_squares, [0] * 5, [1] * 5, steps=10) - 5 / 3) < 0.05
    # 100 維只能用 steps=1，至少確認它可以跑完
    est = integral(sum_of_squares, [0] * 100, [1] * 100, steps=1)
    assert abs(est - 25) < 1e-9  # 100 * 0.5^2 = 25


def test_grid_point_count() -> None:
    assert grid_point_count(1, 10) == 10
    assert grid_point_count(2, 10) == 100
    assert grid_point_count(5, 10) == 100_000
    assert grid_point_count(100, 2) == 2 ** 100


def main() -> None:
    tests = [
        test_derivative,
        test_trapezoid_and_simpson,
        test_gradient,
        test_integrate_nd,
        test_monte_carlo_1d,
        test_monte_carlo_nd,
        test_riemann_integral,
        test_grid_point_count,
    ]
    for t in tests:
        t()
        print(f"[OK] {t.__name__}")
    print(f"\n全部 {len(tests)} 項測試通過！")


if __name__ == "__main__":
    main()
