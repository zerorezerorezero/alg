"""HW2 recurrence verification.

Each function below directly evaluates the recurrence by recursion.
The script then compares the value with the closed-form formula.

Run:
    python recurrence.py
"""


def t1(n: int) -> int:
    """T(n) = T(n-1) + 8, T(1) = 1"""
    if n == 1:
        return 1
    return t1(n - 1) + 8


def t2(n: int) -> int:
    """T(n) = 2T(n-1) + 9, T(1) = 1"""
    if n == 1:
        return 1
    return 2 * t2(n - 1) + 9


def t3(n: int) -> int:
    """T(n) = 2T(n/2) + 1, T(1) = 1 (integer halving)"""
    if n == 1:
        return 1
    return 2 * t3(n // 2) + 1


def t4(n: int) -> int:
    """T(n) = T(n/2) + 1, T(1) = 1 (integer halving)"""
    if n == 1:
        return 1
    return t4(n // 2) + 1


def check(label: str, n: int, actual: int, expected: int) -> None:
    status = "OK" if actual == expected else "MISMATCH"
    print(f"  n={n:<6} T(n)={actual:<24} formula={expected:<24} {status}")


def main() -> None:
    print("1) T(n) = T(n-1) + 8,  formula: 8n - 7")
    for n in range(1, 9):
        check("t1", n, t1(n), 8 * n - 7)
    print(f"  T(100) = {t1(100)}  (8*100-7 = {8 * 100 - 7})")

    print("\n2) T(n) = 2T(n-1) + 9,  formula: 5*2^n - 9")
    for n in range(1, 13):
        check("t2", n, t2(n), 5 * 2**n - 9)
    print(f"  T(100) = {t2(100)}")
    print(f"           (5*2^100-9 = {5 * 2**100 - 9})")

    print("\n3) T(n) = 2T(n/2) + 1,  formula for n=2^k: 2n - 1")
    for k in range(0, 11):
        n = 2**k
        check("t3", n, t3(n), 2 * n - 1)

    print("\n4) T(n) = T(n/2) + 1,  formula for n=2^k: log2(n) + 1")
    for k in range(0, 11):
        n = 2**k
        check("t4", n, t4(n), k + 1)


if __name__ == "__main__":
    main()
