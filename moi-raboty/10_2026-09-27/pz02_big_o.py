# Практическое занятие 2. Оценка асимптотической сложности (Big-O)
# Ульзутуев Тимофей, гр. 9/3-РПО-24/1
import math
import random
import time


# ---------- Задача 1. Квадратное уравнение ax^2 + bx + c = 0 ----------

def solve_quadratic(a, b, c):
    """Возвращает (описание случая, список корней)."""
    # Шаг 2: если a = 0, уравнение не квадратное, а линейное bx + c = 0
    if a == 0:
        if b != 0:
            return "линейное уравнение", [-c / b]
        if c == 0:
            return "любое x является решением", []
        return "решений нет", []

    # Шаг 3: считаем дискриминант
    d = b * b - 4 * a * c

    # Шаги 4-6: выбираем ровно одну из трёх веток
    if d > 0:
        x1 = (-b + math.sqrt(d)) / (2 * a)
        x2 = (-b - math.sqrt(d)) / (2 * a)
        return "D > 0, два корня", [x1, x2]
    if d == 0:
        return "D = 0, один корень", [-b / (2 * a)]
    # D < 0: действительных корней нет, считаем комплексные
    re = -b / (2 * a)
    im = math.sqrt(-d) / (2 * a)
    return "D < 0, действительных корней нет", [complex(re, im), complex(re, -im)]


def check_roots(a, b, c, roots):
    """Проверка подстановкой: значение многочлена в корне должно быть ~0."""
    return all(abs(a * x * x + b * x + c) < 1e-9 for x in roots)


def task1():
    print("=== Задача 1. Квадратное уравнение ===")
    tests = [(1, -3, 2), (1, 2, 1), (1, 0, 1), (2, -7, 3),
             (0, 2, -4), (0, 0, 0), (0, 0, 5)]
    for a, b, c in tests:
        case, roots = solve_quadratic(a, b, c)
        shown = ", ".join(f"{x:.3f}" if isinstance(x, float) else
                          f"{x.real:.3f}{x.imag:+.3f}i" for x in roots)
        ok = "ок" if roots and check_roots(a, b, c, roots) else "-"
        print(f"a={a}, b={b}, c={c}: {case}; корни: [{shown}]; проверка: {ok}")
    return tests


# ---------- Задача 2. Сумма 100 элементов массива ----------

def sum_array(arr):
    """Суммирует элементы и считает число операций."""
    ops = {"присваивание": 0, "сложение": 0, "сравнение": 0}
    s = 0
    ops["присваивание"] += 1          # s = 0
    i = 0
    ops["присваивание"] += 1          # i = 0
    while True:
        ops["сравнение"] += 1         # проверка i < n
        if not i < len(arr):
            break
        s += arr[i]
        ops["сложение"] += 1          # s + arr[i]
        ops["присваивание"] += 1      # запись в s
        i += 1
        ops["сложение"] += 1          # i + 1
        ops["присваивание"] += 1      # запись в i
    return s, ops


def task2():
    print("=== Задача 2. Сумма 100 элементов массива ===")
    random.seed(2)
    arr = [random.randint(1, 100) for _ in range(100)]
    s, ops = sum_array(arr)
    print("первые 10 элементов:", arr[:10])
    print("сумма алгоритма:", s, "| контроль sum():", sum(arr))
    print("операции:", ops, "| всего:", sum(ops.values()))
    print("зависимость числа операций от n:")
    counts = []
    for n in (10, 100, 1000, 10000):
        _, o = sum_array([1] * n)
        counts.append((n, sum(o.values())))
        print(f"  n={n}: всего операций {sum(o.values())} (по формуле 5n+3 = {5 * n + 3})")
    return arr, s, ops, counts


# ---------- Задача 3. Перемножение квадратных матриц ----------

def matmul(a, b):
    """Классическое умножение матриц, три вложенных цикла."""
    n = len(a)
    c = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            for k in range(n):
                c[i][j] += a[i][k] * b[k][j]
    return c


def count_mul(n):
    """Считает число умножений для матриц порядка n."""
    cnt = 0
    for i in range(n):
        for j in range(n):
            for k in range(n):
                cnt += 1
    return cnt


def rand_matrix(n):
    return [[random.randint(0, 9) for _ in range(n)] for _ in range(n)]


def task3():
    print("=== Задача 3. Перемножение матриц n x n ===")
    # маленький пример для проверки правильности
    a = [[1, 2], [3, 4]]
    b = [[5, 6], [7, 8]]
    print("A*B для [[1,2],[3,4]] и [[5,6],[7,8]]:", matmul(a, b))

    print("число умножений:")
    for n in (2, 5, 10, 20, 50):
        print(f"  n={n}: {count_mul(n)} (n^3 = {n ** 3})")

    random.seed(7)
    print("замер времени (лучшее из 3 запусков):")
    times = {}
    for n in (50, 100, 200):
        a, b = rand_matrix(n), rand_matrix(n)
        best = None
        for _ in range(3):
            t0 = time.perf_counter()
            matmul(a, b)
            t = time.perf_counter() - t0
            best = t if best is None or t < best else best
        times[n] = best
        print(f"  n={n}: {best:.3f} с")
    print(f"t(100)/t(50)  = {times[100] / times[50]:.2f} (для n^3 ожидаем 8)")
    print(f"t(200)/t(100) = {times[200] / times[100]:.2f} (для n^3 ожидаем 8)")
    return times


def main():
    r1 = task1()
    print()
    r2 = task2()
    print()
    r3 = task3()
    return {"task1": r1, "task2": r2, "task3": r3}


if __name__ == "__main__":
    main()
