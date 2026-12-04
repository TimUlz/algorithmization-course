# Задача 3. Big-O и выбор структуры данных
# Два подхода: линейный поиск для каждого запроса и словарь (хеш-таблица).
import random
import sys
import time
import tracemalloc


def linear_search(data, x):
    """Линейный поиск. Возвращает (индекс или -1, число сравнений)."""
    comparisons = 0
    for i in range(len(data)):
        comparisons += 1
        if data[i] == x:
            return i, comparisons
    return -1, comparisons


def solve_linear(data, queries):
    """Подход 1: на каждый запрос - отдельный проход по списку."""
    answers = []
    total = 0
    for q in queries:
        idx, c = linear_search(data, q)
        answers.append(idx)
        total += c
    return answers, total


def build_index(data):
    """Подготовка: значение -> индекс первого вхождения. O(n)."""
    index = {}
    for i, v in enumerate(data):
        if v not in index:          # дубликаты не перезаписываем
            index[v] = i
    return index


def solve_dict(data, queries):
    """Подход 2: один раз строим словарь, потом каждый запрос - O(1) в среднем."""
    index = build_index(data)
    return [index.get(q, -1) for q in queries]


def demo_small():
    data = [10, 3, 7, 3, 9]
    queries = [7, 3, 5]
    print("Пример: список", data, "запросы", queries)
    print()
    print("Подход 1 (линейный поиск):")
    for q in queries:
        idx, c = linear_search(data, q)
        print(f"  запрос {q}: индекс {idx}, сравнений {c}")
    ans1, total = solve_linear(data, queries)
    print("  ответы:", ans1, "всего сравнений:", total)
    print()
    print("Подход 2 (словарь):")
    index = build_index(data)
    print("  словарь:", index)
    ans2 = [index.get(q, -1) for q in queries]
    for q, a in zip(queries, ans2):
        print(f"  запрос {q}: индекс {a}")
    print("  ответы:", ans2)
    print("  ответы совпали:", ans1 == ans2)
    return {"lin_total": total, "index": index, "ans": ans2}


def demo_big():
    """Замеры времени на больших данных."""
    random.seed(2026)
    rows = []
    print(f"{'n':>9} {'m':>6} | {'линейный, с':>12} {'сравнений':>16} | "
          f"{'подготовка, с':>13} {'запросы, с':>10} {'всего, с':>9}")
    # для n = 10^6 линейный поиск на 10^4 запросов идёт больше минуты,
    # поэтому там берём m = 1000 (оценка для 10^4 запросов - в следующем блоке)
    for n, m in ((10_000, 10_000), (100_000, 10_000), (1_000_000, 1_000)):
        data = [random.randint(0, 2 * n - 1) for _ in range(n)]
        queries = [random.randint(0, 2 * n - 1) for _ in range(m)]

        # подход 1: встроенный list.index - тоже линейный проход, только на C
        t0 = time.perf_counter()
        ans1 = []
        for q in queries:
            try:
                ans1.append(data.index(q))
            except ValueError:
                ans1.append(-1)
        t_lin = time.perf_counter() - t0

        # подход 2: словарь
        t0 = time.perf_counter()
        index = build_index(data)
        t_build = time.perf_counter() - t0
        t0 = time.perf_counter()
        ans2 = [index.get(q, -1) for q in queries]
        t_query = time.perf_counter() - t0

        # число сравнений линейного поиска: позиция первого вхождения + 1, а если нет - n
        comps = sum((index[q] + 1) if q in index else n for q in queries)

        assert ans1 == ans2    # оба подхода дают одинаковые индексы (первое вхождение)
        print(f"{n:>9} {m:>6} | {t_lin:>12.3f} {comps:>16,} | "
              f"{t_build:>13.3f} {t_query:>10.4f} {t_build + t_query:>9.3f}".replace(",", " "))
        rows.append({"n": n, "m": m, "t_lin": t_lin, "comps": comps,
                     "t_build": t_build, "t_query": t_query})
    return rows


def max_case():
    """Максимальный размер из условия: n = 10^6, m = 10^4. Линейный поиск не запускаем."""
    random.seed(2026)
    n, m = 1_000_000, 10_000
    data = [random.randint(0, 2 * n - 1) for _ in range(n)]
    queries = [random.randint(0, 2 * n - 1) for _ in range(m)]
    t0 = time.perf_counter()
    index = build_index(data)
    ans = [index.get(q, -1) for q in queries]
    t = time.perf_counter() - t0
    comps = sum((index[q] + 1) if q in index else n for q in queries)
    found = sum(1 for a in ans if a != -1)
    print(f"n = {n}, m = {m}: словарь - {t:.3f} с (подготовка + все запросы), найдено {found} из {m}")
    print(f"линейному поиску понадобилось бы {comps:,} сравнений (худший случай m*n = {n * m:,})".replace(",", " "))
    return {"t": t, "comps": comps, "found": found, "worst": n * m}


def memory_test():
    """Сколько памяти занимает вспомогательная структура (n = 10^6)."""
    random.seed(2026)
    n = 1_000_000
    data = [random.randint(0, 2 * n - 1) for _ in range(n)]
    tracemalloc.start()
    index = build_index(data)
    cur, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"n = {n}: в словаре {len(index)} ключей, "
          f"доп. память около {cur / 1024 / 1024:.0f} МБ (сам список - {sys.getsizeof(data) / 1024 / 1024:.0f} МБ без объектов int)")
    return {"keys": len(index), "mb": cur / 1024 / 1024, "list_mb": sys.getsizeof(data) / 1024 / 1024}


def main():
    print("=== 1. Ручной пример ===")
    r1 = demo_small()
    print()
    print("=== 2. Большие данные ===")
    r2 = demo_big()
    print()
    print("=== 3. Максимальный случай из условия ===")
    rmax = max_case()
    print()
    print("=== 4. Память ===")
    r3 = memory_test()
    # сколько запросов нужно, чтобы подготовка словаря окупилась (по измеренным временам, n = 10^6)
    last = r2[-1]
    per_query = last["t_lin"] / last["m"]
    breakeven = last["t_build"] / per_query
    print()
    print("=== 5. Когда словарь начинает окупаться (n = 1 000 000) ===")
    print(f"один линейный запрос: {per_query * 1000:.2f} мс, построение словаря: {last['t_build'] * 1000:.0f} мс")
    print(f"подготовка окупается примерно после {breakeven:.0f} запросов")
    return {"small": r1, "big": r2, "max": rmax, "mem": r3, "per_query": per_query, "breakeven": breakeven}


if __name__ == "__main__":
    main()
