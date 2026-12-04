# Задача 3. Поиск в списке, упорядоченном по частоте обращений (закон Ципфа, n = 20)
import math
import random
from collections import Counter

N = 20              # число ключей
QUERIES = 1000      # число запросов в эксперименте
SEED = 42           # фиксированный seed, чтобы результаты повторялись
EULER_GAMMA = 0.5772156649015329


def harmonic(n):
    """H_n = 1 + 1/2 + ... + 1/n"""
    return sum(1 / k for k in range(1, n + 1))


def zipf_probs(n):
    """Вероятности p(l) = c / l, где c = 1 / H_n (чтобы сумма была равна 1)."""
    c = 1 / harmonic(n)
    return [c / l for l in range(1, n + 1)]


def linear_scan(lst, key):
    """Последовательный поиск. Возвращает число сравнений до нахождения ключа."""
    steps = 0
    for item in lst:
        steps += 1
        if item == key:
            return steps
    return steps            # ключа нет: просмотрели весь список


def run_queries(lst, queries):
    """Среднее число шагов для заданной последовательности запросов."""
    total = 0
    for q in queries:
        total += linear_scan(lst, q)
    return total / len(queries)


def mtf_search(lst, key):
    """Move-to-Front: ищем ключ и переносим найденный элемент в начало списка.
    Возвращает число сравнений (список меняется на месте)."""
    steps = 0
    for i in range(len(lst)):
        steps += 1
        if lst[i] == key:
            lst.insert(0, lst.pop(i))     # найденный - в начало
            return steps
    return steps


def run_mtf(lst, queries):
    """Прогон запросов через Move-to-Front. Возвращает список шагов по каждому запросу."""
    lst = list(lst)
    return [mtf_search(lst, q) for q in queries]


def mtf_theory(p):
    """Теоретическое среднее число шагов для Move-to-Front в установившемся режиме:
    1 + 2 * сумма по парам i<j от p_i * p_j / (p_i + p_j)."""
    s = 0.0
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            s += p[i] * p[j] / (p[i] + p[j])
    return 1 + 2 * s


def main():
    res = {}
    keys = [f"key{l:02d}" for l in range(1, N + 1)]     # key01 - самый частый
    p = zipf_probs(N)
    Hn = harmonic(N)

    # ---------- 1. Таблица ----------
    print(f"=== 1. Закон Ципфа для n = {N} ===")
    print(f"H_{N} = {Hn:.6f}, c = 1/H_{N} = {1 / Hn:.6f}")
    print()
    print(f"{'Позиция l':>9} {'Ключ':>7} {'1/l':>9} {'Вероятность p(l)':>18}")
    for l in range(1, N + 1):
        print(f"{l:>9} {keys[l - 1]:>7} {1 / l:>9.4f} {p[l - 1]:>18.6f}")
    print(f"{'Сумма':>17} {sum(1 / l for l in range(1, N + 1)):>9.4f} {sum(p):>18.6f}")
    res["Hn"], res["p"], res["sum_p"] = Hn, p, sum(p)

    # ---------- 2. Эксперимент: упорядоченный список ----------
    random.seed(SEED)
    queries = random.choices(keys, weights=p, k=QUERIES)      # один набор запросов для обоих списков
    ordered = list(keys)
    avg_ord = run_queries(ordered, queries)

    # ---------- 3. Случайно упорядоченный список ----------
    shuffled = list(keys)
    random.shuffle(shuffled)
    avg_shuf = run_queries(shuffled, queries)

    print()
    print(f"=== 2. Эксперимент: {QUERIES} запросов, seed = {SEED} ===")
    cnt = Counter(queries)
    print(f"{'l':>3} {'Ключ':>7} {'p(l)':>9} {'ожидаемо':>9} {'выпало':>7} {'позиция в перемешанном':>24}")
    for l in range(1, N + 1):
        k = keys[l - 1]
        print(f"{l:>3} {k:>7} {p[l - 1]:>9.4f} {p[l - 1] * QUERIES:>9.1f} {cnt[k]:>7} {shuffled.index(k) + 1:>24}")
    print()
    print(f"Среднее число шагов, список по частоте (по убыванию p): {avg_ord:.3f}")
    print(f"Среднее число шагов, случайно перемешанный список:     {avg_shuf:.3f}")
    print(f"Выигрыш от упорядочения: в {avg_shuf / avg_ord:.2f} раза "
          f"(на {100 * (1 - avg_ord / avg_shuf):.1f}% меньше шагов)")
    res.update(avg_ord=avg_ord, avg_shuf=avg_shuf, queries=queries, keys=keys, shuffled=shuffled)

    # ---------- 4. Теория ----------
    E = sum((l + 1) * p[l] for l in range(N))            # sum l * p(l)
    E_shuf_this = sum((shuffled.index(keys[l]) + 1) * p[l] for l in range(N))
    var = sum((l + 1) ** 2 * p[l] for l in range(N)) - E ** 2
    se = math.sqrt(var / QUERIES)                          # стандартная ошибка среднего по 1000 запросам
    print()
    print("=== 3. Сравнение с теорией ===")
    print(f"E = сумма l * p(l) = {E:.4f};  n / H_n = {N / Hn:.4f}")
    print(f"эксперимент (упорядоченный) = {avg_ord:.3f}, разница = {avg_ord - E:+.3f} "
          f"({abs(avg_ord - E) / E * 100:.1f}%); станд. ошибка среднего = {se:.3f}, отклонение = {(avg_ord - E) / se:+.2f} σ")
    print(f"перемешанный: теория для этой перестановки = {E_shuf_this:.3f}, "
          f"среднее по всем перестановкам = (n+1)/2 = {(N + 1) / 2:.3f}, эксперимент = {avg_shuf:.3f}")
    res.update(E=E, E_shuf_this=E_shuf_this, se=se, var=var)

    # повторы эксперимента с разными seed
    reps = 200
    ords, shufs = [], []
    for s in range(reps):
        random.seed(s)
        qs = random.choices(keys, weights=p, k=QUERIES)
        lst = list(keys)
        random.shuffle(lst)
        ords.append(run_queries(keys, qs))
        shufs.append(run_queries(lst, qs))
    print()
    print(f"{reps} повторов (seed = 0..{reps - 1}), по {QUERIES} запросов в каждом:")
    print(f"  упорядоченный: среднее {sum(ords) / reps:.3f}, min {min(ords):.3f}, max {max(ords):.3f}")
    print(f"  перемешанный:  среднее {sum(shufs) / reps:.3f}, min {min(shufs):.3f}, max {max(shufs):.3f}")
    res.update(reps=reps, ords=(sum(ords) / reps, min(ords), max(ords)), shufs=(sum(shufs) / reps, min(shufs), max(shufs)))

    # ---------- 5. Асимптотика ----------
    print()
    print("=== 4. Асимптотика ===")
    k_fit = E / math.log(N)
    a_fit = E / (N / math.log(N))
    print(f"t = E({N}) = {E:.4f}, ln {N} = {math.log(N):.4f}")
    print(f"подбор k для t = k * ln n:  k = t / ln n = {k_fit:.4f}")
    print(f"подбор константы для t = a * n / ln n:  a = {a_fit:.4f}")
    print(f"n / (ln n + gamma) при n = {N}: {N / (math.log(N) + EULER_GAMMA):.4f}")
    print()
    print(f"{'n':>9} {'E(n)=n/H_n':>12} {'k*ln n':>9} {'n/ln n':>11} {'a*n/ln n':>10} {'n/(ln n+γ)':>12} {'E/(n/ln n)':>11}")
    asym = []
    for n in (5, 10, 20, 50, 100, 1000, 10_000, 1_000_000):
        En = n / harmonic(n)
        row = (n, En, k_fit * math.log(n), n / math.log(n), a_fit * n / math.log(n),
               n / (math.log(n) + EULER_GAMMA), En / (n / math.log(n)))
        asym.append(row)
        print(f"{row[0]:>9} {row[1]:>12.3f} {row[2]:>9.3f} {row[3]:>11.3f} {row[4]:>10.3f} {row[5]:>12.3f} {row[6]:>11.3f}")
    res.update(k_fit=k_fit, a_fit=a_fit, asym=asym)

    # ---------- 6. Вопросы ----------
    print()
    print("=== 5. Что если не нормировать (брать 1/l как веса) ===")
    raw = [1 / l for l in range(1, N + 1)]
    print(f"сумма 1/l = H_{N} = {sum(raw):.4f} (а не 1), «среднее» сумма l * (1/l) = {sum((l + 1) * raw[l] for l in range(N)):.1f} "
          f"вместо {E:.3f}")
    random.seed(SEED)
    q_raw = random.choices(keys, weights=raw, k=QUERIES)
    print(f"random.choices сам делит веса на сумму, поэтому запросы получились те же: {q_raw == queries}")
    print(f"поиск ключа, которого нет в списке: {linear_scan(ordered, 'нет такого')} шагов (весь список)")
    res["raw_sum"] = sum(raw)

    # ---------- 7. Смена распределения и Move-to-Front ----------
    print()
    print("=== 6. Распределение изменилось: порядок списка устарел ===")
    reversed_list = ordered[::-1]
    avg_rev = run_queries(reversed_list, queries)
    E_rev = (N + 1) - E
    print(f"те же запросы по списку в обратном порядке: {avg_rev:.3f} шагов (теория (n+1) - E = {E_rev:.3f})")
    res.update(avg_rev=avg_rev, E_rev=E_rev)

    print()
    print("=== 7. Move-to-Front ===")
    steps_mtf = run_mtf(shuffled, queries)             # старт с перемешанного списка
    print(f"старт с перемешанного списка, {QUERIES} запросов: среднее {sum(steps_mtf) / QUERIES:.3f} "
          f"(первые 100: {sum(steps_mtf[:100]) / 100:.3f}, последние 500: {sum(steps_mtf[-500:]) / 500:.3f})")
    random.seed(SEED + 1)
    long_q = random.choices(keys, weights=p, k=21_000)
    st = run_mtf(shuffled, long_q)[1000:]                # отбрасываем разогрев
    steady = sum(st) / len(st)
    print(f"установившийся режим (20000 запросов после 1000 разогрева): {steady:.3f}; "
          f"теория 1 + 2*сумма p_i*p_j/(p_i+p_j) = {mtf_theory(p):.3f}")
    print(f"для сравнения: статический список по частоте {E:.3f}, перемешанный без MTF {(N + 1) / 2:.3f}")
    res.update(mtf_all=sum(steps_mtf) / QUERIES, mtf_first=sum(steps_mtf[:100]) / 100,
               mtf_last=sum(steps_mtf[-500:]) / 500, mtf_steady=steady, mtf_theory=mtf_theory(p))

    # смена распределения: сначала 1000 запросов по Ципфу, потом 1000 запросов с обратным рангом
    random.seed(SEED + 2)
    q_phase1 = random.choices(keys, weights=p, k=1000)
    q_phase2 = random.choices(keys, weights=p[::-1], k=1000)     # самым частым стал key20
    static1 = run_queries(ordered, q_phase1)
    static2 = run_queries(ordered, q_phase2)
    mtf_steps = run_mtf(ordered, q_phase1 + q_phase2)
    m1 = sum(mtf_steps[:1000]) / 1000
    m2 = sum(mtf_steps[1000:]) / 1000
    m2_tail = sum(mtf_steps[1500:]) / 500
    print()
    print("смена распределения (после 1000 запросов популярность ключей разворачивается):")
    print(f"{'':<22}{'фаза 1':>9}{'фаза 2':>9}")
    print(f"{'статический список':<22}{static1:>9.3f}{static2:>9.3f}")
    print(f"{'Move-to-Front':<22}{m1:>9.3f}{m2:>9.3f}")
    print(f"MTF в конце фазы 2 (последние 500 запросов): {m2_tail:.3f}")
    res.update(static1=static1, static2=static2, m1=m1, m2=m2, m2_tail=m2_tail)
    return res


if __name__ == "__main__":
    main()
