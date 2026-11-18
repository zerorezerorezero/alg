"""
一次執行全部 6 個主題的範例
============================

執行方式：
    python examples.py
"""

from numerical import derivative, gradient, trapezoid, simpson, integrate_nd
from monte_carlo import mc_integrate_1d, mc_integrate_nd
from riemann_integral import integral, sum_of_squares, grid_point_count


def line(title: str) -> None:
    print("\n" + "=" * 76)
    print(title)
    print("=" * 76)


def sum_of_squares_1d(x: float) -> float:
    return x * x


def main() -> None:
    # ------------------------------------------------------------------
    line("主題 1：單變數數值微分與積分")
    # ------------------------------------------------------------------
    f = lambda x: x * x                       # f(x) = x^2, f'(x) = 2x
    print("f(x) = x^2, 在 x=3 的微分（精確值 6）")
    for method in ("forward", "backward", "central"):
        print(f"  {method:8s} 差分 = {derivative(f, 3, method=method):.8f}")

    print("\nINT0^1 x^2 dx（精確值 0.333333）")
    print(f"  梯形法  = {trapezoid(f, 0, 1, 1000):.8f}")
    print(f"  Simpson = {simpson(f, 0, 1, 1000):.8f}")

    # ------------------------------------------------------------------
    line("主題 2：單變數蒙地卡羅積分")
    # ------------------------------------------------------------------
    for n in (1_000, 10_000, 100_000):
        est, err = mc_integrate_1d(sum_of_squares_1d, 0, 1, n_samples=n, seed=42)
        print(f"  N={n:>7,}  INT0^1 x^2 dx ~= {est:.6f} +/- {err:.6f}")

    # ------------------------------------------------------------------
    line("主題 3：n 變數數值微分（梯度）與積分")
    # ------------------------------------------------------------------
    f3 = lambda xs: xs[0] ** 2 + xs[1] ** 2 + xs[2] ** 2
    point = [1.0, 2.0, 3.0]
    print(f"f(x) = x1^2+x2^2+x3^2 在 {point} 的梯度（精確值 [2, 4, 6]）")
    print(f"  gradient = {[round(g, 6) for g in gradient(f3, point)]}")

    val = integrate_nd(f3, [0, 0, 0], [1, 1, 1], steps=50)
    print(f"\n3 維超體積 INT_(0..1)^3 (x1^2+x2^2+x3^2) = {val:.6f}（精確值 1.000000）")
    print(f"取樣點數 = {grid_point_count(3, 50):,}")

    # ------------------------------------------------------------------
    line("主題 4：n 變數蒙地卡羅積分")
    # ------------------------------------------------------------------
    for n in (2, 5, 100):
        est, err = mc_integrate_nd(sum_of_squares, [0] * n, [1] * n,
                                   n_samples=100_000, seed=42)
        print(f"  {n:>3} 維  sum(xi^2) ~= {est:>10.4f} +/- {err:>7.4f}"
              f"   （精確值 {n/3:>10.4f}）")

    # ------------------------------------------------------------------
    line("主題 5：黎曼積分 integral(f, low, high)，1/2/5/100 維")
    # ------------------------------------------------------------------
    print(f"{'維度':>4} {'steps':>6} {'取樣點數':>18} {'估計值':>12} {'精確值':>12}")
    print("-" * 76)
    for n in (1, 2, 5, 100):
        steps = 100 if n <= 2 else (10 if n == 5 else 1)
        est = integral(sum_of_squares, [0] * n, [1] * n, steps=steps)
        print(f"{n:>4} {steps:>6} {grid_point_count(n, steps):>18,} "
              f"{est:>12.6f} {n/3:>12.6f}")
    print("\n100 維即使 steps=2 也需要 2^100 ~= 1.27e30 個點 -> 算不完！")
    print("所以 100 維只能用 steps=1（只取中點），誤差很大。")

    # ------------------------------------------------------------------
    line("主題 6：蒙地卡羅法做 n 變數積分，1/2/5/100 維")
    # ------------------------------------------------------------------
    print(f"{'維度':>4} {'樣本數':>10} {'估計值':>12} {'精確值':>12} {'絕對誤差':>10}")
    print("-" * 76)
    for n in (1, 2, 5, 100):
        est, err = mc_integrate_nd(sum_of_squares, [0] * n, [1] * n,
                                   n_samples=100_000, seed=2024)
        print(f"{n:>4} {100_000:>10,} {est:>12.6f} {n/3:>12.6f} "
              f"{abs(est - n/3):>10.6f}")

    print("\n結論：維度從 1 增加到 100，蒙地卡羅的誤差沒有明顯變大，")
    print("      但黎曼法直接爆炸。這就是『維度災難』。")


if __name__ == "__main__":
    main()
