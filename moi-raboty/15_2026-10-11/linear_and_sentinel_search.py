# Задачи 1 и 2. Линейный поиск и поиск с барьером (в неупорядоченном списке)
import random
import timeit


def linear_search(a, x):
    """Классический линейный поиск (позиция первого вхождения).
    Возвращает (индекс или -1, сравнений a[i] == x, проверок границы i < n)."""
    n = len(a)
    i = 0
    val_checks = 0   # сравнения элемента с x
    idx_checks = 0   # проверки выхода за границу
    while True:
        idx_checks += 1
        if i >= n:
            return -1, val_checks, idx_checks
        val_checks += 1
        if a[i] == x:
            return i, val_checks, idx_checks
        i += 1


def sentinel_search(a, x):
    """Поиск с барьером. Список после работы остаётся таким же, как был.
    Возвращает (индекс или -1, сравнений a[i] == x, проверок после цикла)."""
    n = len(a)
    if n == 0:
        return -1, 0, 0
    last = a[n - 1]          # до цикла: запоминаем последний элемент
    a[n - 1] = x             # и ставим на его место барьер
    i = 0
    val_checks = 0
    try:
        while True:          # внутри цикла: одно сравнение на шаг, границу не проверяем
            val_checks += 1
            if a[i] == x:
                break
            i += 1
    finally:
        a[n - 1] = last      # восстановление исходного состояния (даже при исключении)
    # после цикла: нашли настоящий элемент или это сработал барьер?
    if i < n - 1:
        return i, val_checks, 1
    if last == x:            # последний элемент и правда равен x
        return n - 1, val_checks, 2
    return -1, val_checks, 2


def sentinel_search_unsafe(a, x):
    """Для демонстрации: то же самое, но БЕЗ восстановления (так делать нельзя)."""
    n = len(a)
    a[n - 1] = x
    i = 0
    while a[i] != x:
        i += 1
    return i


def trace_sentinel(a, x):
    """Печатает ход поиска с барьером по итерациям."""
    n = len(a)
    print(f"Список до поиска: {a}, ищем x = {x}")
    last = a[n - 1]
    a[n - 1] = x
    print(f"Запомнили последний элемент {last}, поставили барьер: {a}")
    i = 0
    while True:
        eq = a[i] == x
        print(f"  итерация {i + 1}: i = {i}, a[{i}] = {a[i]}, {a[i]} == {x}? {'да' if eq else 'нет'}")
        if eq:
            break
        i += 1
    a[n - 1] = last
    print(f"Восстановили последний элемент: {a}")
    if i < n - 1 or last == x:
        print(f"Результат: элемент найден, индекс {i}")
    else:
        print("Результат: сработал барьер (i = n - 1), а настоящего x в списке нет -> -1")
    print()


# быстрые версии без счётчиков - только для замера времени
def linear_fast(a, x):
    n = len(a)
    i = 0
    while i < n and a[i] != x:
        i += 1
    return i if i < n else -1


def sentinel_fast(a, x):
    n = len(a)
    last = a[n - 1]
    a[n - 1] = x
    i = 0
    while a[i] != x:
        i += 1
    a[n - 1] = last
    return i if (i < n - 1 or last == x) else -1


class Bomb:
    """Элемент, при сравнении с которым возникает исключение (для демонстрации)."""
    def __eq__(self, other):
        raise RuntimeError("ошибка при сравнении")
    __hash__ = None


def main():
    res = {}
    a = [14, 8, 3, 21, 9, 15, 6]
    print("=== 1. Контрольные ситуации, список", a, "(n = 7) ===")
    cases = [("начало списка", a, 14), ("середина", a, 21), ("конец списка", a, 6),
             ("элемента нет", a, 100), ("пустой список", [], 5)]
    print(f"{'ситуация':<15}{'x':>4}{'индекс':>8} | {'классич.: ==':>13}{'i<n':>5}{'всего':>6} | {'барьер: ==':>11}{'после':>6}{'всего':>6}")
    rows = []
    for name, lst, x in cases:
        i1, v1, b1 = linear_search(lst, x)
        copy = list(lst)
        i2, v2, b2 = sentinel_search(copy, x)
        assert i1 == i2 and copy == lst        # результаты совпали, список не изменился
        print(f"{name:<15}{x:>4}{i1:>8} | {v1:>13}{b1:>5}{v1 + b1:>6} | {v2:>11}{b2:>6}{v2 + b2:>6}")
        rows.append((name, x, i1, v1, b1, v2, b2))
    res["cases"] = rows

    print()
    print("=== 2. Худший случай (элемента нет) для разных n ===")
    print(f"{'n':>8}{'классический':>14}{'с барьером':>12}{'отношение':>11}")
    worst = []
    for n in (10, 100, 1000, 10000):
        lst = list(range(n))
        _, v1, b1 = linear_search(lst, -1)
        _, v2, b2 = sentinel_search(lst, -1)
        print(f"{n:>8}{v1 + b1:>14}{v2 + b2:>12}{(v1 + b1) / (v2 + b2):>11.3f}")
        worst.append((n, v1 + b1, v2 + b2))
    res["worst"] = worst

    print()
    print("=== 3. Ручной пример: поиск с барьером по шагам ===")
    trace_sentinel([6, 2, 9, 4, 7], 4)
    trace_sentinel([6, 2, 9, 4, 7], 5)
    trace_sentinel([6, 2, 9, 4, 7], 7)

    print("=== 4. Проверка на случайных списках ===")
    random.seed(11)
    tests = 20000
    for _ in range(tests):
        n = random.randint(0, 12)
        lst = [random.randint(0, 6) for _ in range(n)]
        x = random.randint(0, 7)
        want = lst.index(x) if x in lst else -1
        before = list(lst)
        assert linear_search(lst, x)[0] == want
        assert sentinel_search(lst, x)[0] == want
        assert lst == before
    print(f"проверено {tests} случайных тестов (в т.ч. дубликаты и пустые списки): ошибок нет, список не меняется")
    res["tests"] = tests

    print()
    print("=== 5. Исключение во время поиска ===")
    data = [1, 2, Bomb(), 4]
    try:
        sentinel_search(data, 3)
    except RuntimeError as e:
        print("поймали исключение:", e)
    print("последний элемент после исключения:", data[-1], "(был 4, восстановлен через try/finally)")
    broken = [1, 2, 3, 4]
    sentinel_search_unsafe(broken, 3)
    print("без восстановления список испорчен:", broken, "(было [1, 2, 3, 4])")

    print()
    print("=== 6. Время (n = 100000, элемента нет, 20 повторов) ===")
    big = list(range(100000))
    t1 = timeit.timeit(lambda: linear_fast(big, -1), number=20)
    t2 = timeit.timeit(lambda: sentinel_fast(big, -1), number=20)
    print(f"классический: {t1:.3f} с, с барьером: {t2:.3f} с, выигрыш в {t1 / t2:.2f} раза")
    res["t1"], res["t2"] = t1, t2
    return res


if __name__ == "__main__":
    main()
