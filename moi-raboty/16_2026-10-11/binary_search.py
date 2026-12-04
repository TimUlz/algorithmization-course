# Самостоятельная работа. Поиск в упорядоченном массиве
# Бинарный поиск: итеративный, рекурсивный, первое/последнее вхождение,
# подсчёт сравнений и сравнение с линейным поиском.
import math
import random
import time
from bisect import bisect_left, bisect_right


def binary_search_iter(a, x):
    """Итеративный бинарный поиск. Возвращает (индекс или -1, число шагов).
    Один шаг = одно трёхстороннее сравнение a[mid] с x (равно / меньше / больше)."""
    lo, hi = 0, len(a) - 1
    steps = 0
    while lo <= hi:
        mid = (lo + hi) // 2
        steps += 1
        if a[mid] == x:
            return mid, steps
        elif a[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1, steps


def binary_search_rec(a, x, lo=0, hi=None):
    """Рекурсивный бинарный поиск. Возвращает (индекс или -1, число шагов)."""
    if hi is None:
        hi = len(a) - 1
    if lo > hi:                      # база рекурсии: отрезок пуст
        return -1, 0
    mid = (lo + hi) // 2
    if a[mid] == x:
        return mid, 1
    if a[mid] < x:
        idx, s = binary_search_rec(a, x, mid + 1, hi)
    else:
        idx, s = binary_search_rec(a, x, lo, mid - 1)
    return idx, s + 1


def first_occurrence(a, x):
    """Индекс ПЕРВОГО вхождения x (или -1) и число сравнений.
    Не останавливаемся на найденном, а сдвигаем правую границу влево."""
    lo, hi = 0, len(a)            # ищем первую позицию, где a[i] >= x
    steps = 0
    while lo < hi:
        mid = (lo + hi) // 2
        steps += 1
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid
    if lo < len(a) and a[lo] == x:
        return lo, steps
    return -1, steps


def last_occurrence(a, x):
    """Индекс ПОСЛЕДНЕГО вхождения x (или -1) и число сравнений."""
    lo, hi = 0, len(a)            # ищем первую позицию, где a[i] > x
    steps = 0
    while lo < hi:
        mid = (lo + hi) // 2
        steps += 1
        if a[mid] <= x:
            lo = mid + 1
        else:
            hi = mid
    if lo > 0 and a[lo - 1] == x:
        return lo - 1, steps
    return -1, steps


def linear_search(a, x):
    """Линейный поиск для сравнения. Возвращает (индекс или -1, число сравнений)."""
    steps = 0
    for i in range(len(a)):
        steps += 1
        if a[i] == x:
            return i, steps
    return -1, steps


def trace_iter(a, x):
    """Печатает ход итеративного бинарного поиска."""
    print(f"a = {a}, ищем x = {x}")
    lo, hi = 0, len(a) - 1
    step = 0
    while lo <= hi:
        mid = (lo + hi) // 2
        step += 1
        a_mid = a[mid]
        sign = "=" if a_mid == x else ("<" if a_mid < x else ">")
        print(f"  шаг {step}: lo = {lo}, hi = {hi}, mid = {mid}, a[mid] = {a_mid} {sign} {x}", end="")
        if a_mid == x:
            print(" -> найден")
            print(f"  результат: индекс {mid}, шагов {step}")
            return
        elif a_mid < x:
            print(f" -> идём вправо, lo = {mid + 1}")
            lo = mid + 1
        else:
            print(f" -> идём влево, hi = {mid - 1}")
            hi = mid - 1
    print(f"  отрезок пуст (lo = {lo} > hi = {hi}) -> результат: -1, шагов {step}")


def check_correctness():
    """Сверяем всё с bisect и простым перебором на случайных массивах."""
    random.seed(7)
    tests = 20000
    for _ in range(tests):
        n = random.randint(0, 15)
        a = sorted(random.randint(0, 10) for _ in range(n))
        x = random.randint(-1, 11)
        # обычный поиск: нашли индекс, где лежит x, либо -1
        i1, s1 = binary_search_iter(a, x)
        i2, s2 = binary_search_rec(a, x)
        assert s1 == s2 and i1 == i2
        assert (i1 == -1 and x not in a) or (i1 != -1 and a[i1] == x)
        # первое и последнее вхождение
        f, _ = first_occurrence(a, x)
        l, _ = last_occurrence(a, x)
        if x in a:
            assert f == bisect_left(a, x) == a.index(x)
            assert l == bisect_right(a, x) - 1
        else:
            assert f == -1 and l == -1
    print(f"сверка с bisect и перебором на {tests} случайных массивах (с дубликатами): ошибок нет")
    return tests


def compare_sizes():
    """Сравнение линейного и бинарного поиска на массивах 10, 1000 и 10^6."""
    random.seed(2026)
    rows = []
    for n in (10, 1000, 1_000_000):
        a = [2 * i for i in range(n)]            # чётные числа: нечётные заведомо отсутствуют
        # бинарный поиск: перебираем ВСЕ найденные ключи и ВСЕ "щели" между ними
        present = [binary_search_iter(a, v)[1] for v in a]
        absent = [binary_search_iter(a, v)[1] for v in range(-1, 2 * n, 2)]
        b_worst = max(present + absent)
        b_avg = sum(present) / n
        # линейный поиск: для n = 10 и 1000 - все ключи, для 10^6 - выборка (иначе слишком долго)
        if n <= 1000:
            keys = a
        else:
            keys = random.sample(a, 30)
        l_steps = [linear_search(a, v)[1] for v in keys]
        l_absent = linear_search(a, 1)[1]
        l_avg = sum(l_steps) / len(l_steps)
        l_worst = max(max(l_steps), l_absent)
        # время одного поиска (в среднем), чистый Python
        qs = random.choices(a, k=1000)
        t0 = time.perf_counter()
        for v in qs:
            binary_search_iter(a, v)
        t_bin = (time.perf_counter() - t0) / len(qs)
        qs2 = qs if n <= 1000 else qs[:30]
        t0 = time.perf_counter()
        for v in qs2:
            linear_search(a, v)
        t_lin = (time.perf_counter() - t0) / len(qs2)
        theory = int(math.log2(n)) + 1
        rows.append(dict(n=n, l_worst=l_worst, l_avg=l_avg, b_worst=b_worst, b_avg=b_avg,
                         theory=theory, t_lin=t_lin, t_bin=t_bin, sample=len(keys)))
    print(f"{'n':>9} | {'линейный: худш.':>15}{'средн.':>12} | {'бинарный: худш.':>15}{'средн.':>8}{'⌊log2 n⌋+1':>12}")
    for r in rows:
        print(f"{r['n']:>9} | {r['l_worst']:>15}{r['l_avg']:>12.1f} | {r['b_worst']:>15}{r['b_avg']:>8.2f}{r['theory']:>12}")
    print("(для n = 10^6 средний линейный - по выборке из 30 ключей, остальное по всем ключам)")
    print()
    print(f"{'n':>9} | {'время линейного, мкс':>21}{'время бинарного, мкс':>22}{'во сколько раз':>16}")
    for r in rows:
        print(f"{r['n']:>9} | {r['t_lin'] * 1e6:>21.2f}{r['t_bin'] * 1e6:>22.2f}{r['t_lin'] / r['t_bin']:>16.1f}")
    return rows


def main():
    res = {}
    a = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]
    print("=== 1. Ход бинарного поиска ===")
    trace_iter(a, 23)
    print()
    trace_iter(a, 40)
    print()
    i1, s1 = binary_search_iter(a, 23)
    i2, s2 = binary_search_rec(a, 23)
    print(f"итеративный: {i1}, шагов {s1}; рекурсивный: {i2}, шагов {s2}")
    res["trace_ok"] = (i1, s1, i2, s2)

    print()
    print("=== 2. Первое и последнее вхождение ===")
    b = [1, 2, 2, 2, 2, 3, 5, 5, 7, 9, 9]
    print("b =", b)
    print(f"{'x':>3}{'первое':>8}{'последнее':>11}{'сколько':>9}{'шагов (перв./посл.)':>22}{'обычный поиск':>15}")
    dup = []
    for x in (2, 5, 9, 1, 4):
        f, sf = first_occurrence(b, x)
        l, sl = last_occurrence(b, x)
        cnt = l - f + 1 if f != -1 else 0
        o, _ = binary_search_iter(b, x)
        print(f"{x:>3}{f:>8}{l:>11}{cnt:>9}{f'{sf} / {sl}':>22}{o:>15}")
        dup.append((x, f, l, cnt, sf, sl, o))
    res["dup"] = dup

    print()
    print("=== 3. Проверка правильности ===")
    res["tests"] = check_correctness()

    print()
    print("=== 4. Линейный и бинарный поиск: число сравнений и время ===")
    res["sizes"] = compare_sizes()

    print()
    print("=== 5. Худший случай и log2 n ===")
    print(f"{'n':>9}{'log2 n':>10}{'⌊log2 n⌋+1':>13}{'измерено':>10}")
    for r in res["sizes"]:
        print(f"{r['n']:>9}{math.log2(r['n']):>10.2f}{r['theory']:>13}{r['b_worst']:>10}")
    return res


if __name__ == "__main__":
    main()
