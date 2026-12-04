# Лабораторная работа 3. Экспериментальное исследование хеш-таблицы
# с линейным рехешированием.
# Ульзутуев Тимофей, гр. 9/3-РПО-24/1
#
# Запуск: python lab3_hash.py            - только таблицы в консоль
#         python lab3_hash.py <папка>    - ещё и сохранить графики в папку
import random
import sys
from enum import Enum, auto
from typing import Any

SEED = 42          # фиксируем seed, чтобы результаты повторялись
CAPACITY = 97      # простой размер таблицы
KEY_MAX = 10_000   # ключи выбираем из диапазона 0..10000
FINAL = 0.9        # до какого заполнения доводим таблицы в эксперименте 3


# ---------- Базовая реализация хеш-таблицы ----------

class CellState(Enum):
    EMPTY = auto()
    OCCUPIED = auto()
    DELETED = auto()


class HashEntry:
    __slots__ = ("key", "value", "state")

    def __init__(self):
        self.key = None
        self.value = None
        self.state = CellState.EMPTY


class LinearProbingHashTable:
    def __init__(self, capacity: int, step: int = 1):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.step = step
        self.table = [HashEntry() for _ in range(capacity)]
        self.size = 0

    @property
    def load_factor(self) -> float:
        return self.size / self.capacity if self.capacity > 0 else 0.0

    def _addr(self, key: int, attempt: int) -> int:
        # хеш-функция - остаток от деления, дальше сдвиг на step * номер попытки
        h = key % self.capacity
        return (h + self.step * attempt) % self.capacity

    def insert(self, key: int, value: Any) -> bool:
        if self.size >= self.capacity:
            return False
        i = 0
        while i < self.capacity:
            addr = self._addr(key, i)
            cell = self.table[addr]
            if cell.state == CellState.EMPTY or cell.state == CellState.DELETED:
                cell.key = key
                cell.value = value
                cell.state = CellState.OCCUPIED
                self.size += 1
                return True
            if cell.state == CellState.OCCUPIED and cell.key == key:
                cell.value = value
                return True
            i += 1
        return False

    def search(self, key: int) -> Any:
        i = 0
        probes = 0
        while i < self.capacity:
            probes += 1
            addr = self._addr(key, i)
            cell = self.table[addr]
            if cell.state == CellState.EMPTY:
                return None
            if cell.state == CellState.OCCUPIED and cell.key == key:
                return cell.value
            i += 1
        return None

    def delete(self, key: int) -> bool:
        i = 0
        while i < self.capacity:
            addr = self._addr(key, i)
            cell = self.table[addr]
            if cell.state == CellState.EMPTY:
                return False
            if cell.state == CellState.OCCUPIED and cell.key == key:
                cell.state = CellState.DELETED
                self.size -= 1
                return True
            i += 1
        return False

    def stats_probes(self, keys: list[int]) -> float:
        # среднее число проб при поиске каждого ключа из списка
        total_probes = 0
        for k in keys:
            i = 0
            probes = 0
            while i < self.capacity:
                probes += 1
                addr = self._addr(k, i)
                cell = self.table[addr]
                if cell.state == CellState.EMPTY:
                    break
                if cell.state == CellState.OCCUPIED and cell.key == k:
                    break
                i += 1
            total_probes += probes
        return total_probes / len(keys) if keys else 0.0

    def distribution(self) -> list[int]:
        # сколько раз при поиске всех ключей "заглядывали" в каждую ячейку
        hits = [0] * self.capacity
        keys = [cell.key for cell in self.table if cell.state == CellState.OCCUPIED]
        for k in keys:
            i = 0
            while i < self.capacity:
                addr = self._addr(k, i)
                hits[addr] += 1
                cell = self.table[addr]
                if cell.state == CellState.EMPTY:
                    break
                if cell.state == CellState.OCCUPIED and cell.key == k:
                    break
                i += 1
        return hits


# ---------- Вспомогательные функции ----------

def hit_stats(hits: list[int]) -> dict:
    """min, max, avg и дисперсия (делим на число ячеек, как в формуле)."""
    n = len(hits)
    avg = sum(hits) / n
    var = sum((h - avg) ** 2 for h in hits) / n
    return {"min": min(hits), "max": max(hits), "avg": avg, "var": var}


def theory_probes(alpha: float) -> float:
    """Формула для успешного поиска при линейном рехешировании (1 + 1/(1-a)) / 2."""
    return 0.5 * (1 + 1 / (1 - alpha))


def fill_table(capacity: int, keys: list[int]) -> LinearProbingHashTable:
    ht = LinearProbingHashTable(capacity, step=1)
    for k in keys:
        ht.insert(k, f"val_{k}")
    return ht


# ---------- Эксперимент 1: среднее число проб от load_factor ----------

def experiment1(capacity=CAPACITY, seed=SEED, max_keys=85):
    ht = LinearProbingHashTable(capacity, step=1)
    keys_inserted = []
    results = []          # (число ключей, load_factor, среднее число проб)
    duplicates = 0
    random.seed(seed)
    for n_keys in range(5, max_keys + 1, 5):
        for _ in range(5):
            k = random.randint(0, KEY_MAX)
            while k in keys_inserted:      # повтор ключа не увеличил бы размер таблицы
                duplicates += 1
                k = random.randint(0, KEY_MAX)
            ht.insert(k, f"val_{k}")
            keys_inserted.append(k)
        lf = ht.load_factor
        avg_p = ht.stats_probes(keys_inserted)
        results.append((len(keys_inserted), lf, avg_p))
    return ht, keys_inserted, results, duplicates


def experiment1_average(seeds=range(100), capacity=CAPACITY, max_keys=95):
    """То же самое, но усреднённое по 100 разным seed - для сглаживания.
    Дополнительно доходим до 95 ключей, чтобы увидеть область резкого роста."""
    sums = {}
    for sd in seeds:
        random.seed(sd)
        keys = random.sample(range(KEY_MAX + 1), max_keys)
        ht = LinearProbingHashTable(capacity, step=1)
        for i, k in enumerate(keys, 1):
            ht.insert(k, k)
            if i % 5 == 0:
                sums.setdefault(i, []).append(ht.stats_probes(keys[:i]))
    return {n: sum(v) / len(v) for n, v in sums.items()}


def check_large_table(seeds=range(3), capacity=10007, alpha=0.876):
    """Проверка теории на большой таблице: среднее число проб и значение формулы."""
    n = int(capacity * alpha)
    vals = []
    for sd in seeds:
        random.seed(sd)
        keys = random.sample(range(10 ** 6), n)
        vals.append(fill_table(capacity, keys).stats_probes(keys))
    return n / capacity, sum(vals) / len(vals)


# ---------- Эксперимент 2: равномерность распределения ----------

def experiment2(ht):
    hits = ht.distribution()
    st = hit_stats(hits)
    # для сравнения: как разложены "домашние" адреса ключей (key % capacity)
    home = [0] * ht.capacity
    for cell in ht.table:
        if cell.state == CellState.OCCUPIED:
            home[cell.key % ht.capacity] += 1
    return hits, st, home


# ---------- Эксперимент 3: простое число и степень двойки ----------

def make_keys(kind, n, seed=SEED):
    """kind='random' - случайные ключи, 'x8' - случайные ключи, кратные 8."""
    random.seed(seed)
    if kind == "random":
        return random.sample(range(KEY_MAX + 1), n)
    return random.sample(range(0, KEY_MAX + 1, 8), n)


def experiment3(sizes=(97, 128), kinds=("random", "x8")):
    grid = [round(a / 10, 1) for a in range(1, 10)]
    curves, stats = {}, {}
    for cap in sizes:
        n_max = round(FINAL * cap)          # 87 ключей для 97, 115 для 128
        for kind in kinds:
            keys = make_keys(kind, n_max)
            ht = LinearProbingHashTable(cap, step=1)
            points = {}
            targets = {round(a * cap): a for a in grid}
            for i, k in enumerate(keys, 1):
                ht.insert(k, k)
                if i in targets:
                    points[targets[i]] = (ht.load_factor, ht.stats_probes(keys[:i]))
            curves[(cap, kind)] = points
            stats[(cap, kind)] = (n_max, ht.load_factor, ht.stats_probes(keys),
                                  hit_stats(ht.distribution()))
    return grid, curves, stats


def experiment3_average(sizes=(97, 128), seeds=range(100)):
    """Случайные ключи, усреднение по 100 seed: среднее число проб и дисперсия."""
    res = {}
    for cap in sizes:
        n = round(FINAL * cap)
        probes, variances = [], []
        for sd in seeds:
            keys = make_keys("random", n, seed=sd)
            ht = fill_table(cap, keys)
            probes.append(ht.stats_probes(keys))
            variances.append(hit_stats(ht.distribution())["var"])
        res[cap] = (sum(probes) / len(probes), sum(variances) / len(variances))
    return res


# ---------- Контрольный вопрос 3: почему нельзя ставить EMPTY при удалении ----------

def delete_demo():
    ht = LinearProbingHashTable(7)
    for k in (1, 8, 15):          # все три дают адрес 1, лягут в ячейки 1, 2, 3
        ht.insert(k, f"val_{k}")
    out = {"до удаления": ht.search(15)}
    # неправильное удаление ключа 8: просто делаем ячейку пустой
    cell = ht.table[2]
    cell.key, cell.value, cell.state = None, None, CellState.EMPTY
    out["EMPTY вместо DELETED"] = ht.search(15)
    # правильное удаление на новой таблице
    ht2 = LinearProbingHashTable(7)
    for k in (1, 8, 15):
        ht2.insert(k, f"val_{k}")
    ht2.delete(8)
    out["с состоянием DELETED"] = ht2.search(15)
    return out


# ---------- Графики ----------

def save_plots(folder, res1, avg1, hits, grid, curves):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # график 1: среднее число проб от load_factor
    fig, ax = plt.subplots(figsize=(8, 4.8))
    xs = [r[1] for r in res1]
    ax.plot(xs, [r[2] for r in res1], "o-", color="tab:blue", label="опыт (seed = 42)")
    ax.plot([n / CAPACITY for n in avg1], list(avg1.values()), "s--", color="tab:green",
            ms=4, label="среднее по 100 seed (до 95 ключей)")
    ax.plot(xs, [theory_probes(x) for x in xs], ":", color="gray",
            label="формула для большой таблицы")
    ax.axvline(0.7, color="orange", ls="--", lw=1)
    ax.axvline(0.8, color="red", ls="--", lw=1)
    ax.set_xlabel("load_factor")
    ax.set_ylabel("Среднее число проб")
    ax.set_title(f"Хеш-таблица, capacity = {CAPACITY}, линейное рехеширование")
    ax.grid(alpha=0.4)
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{folder}/graph1_probes.png", dpi=150)
    plt.close(fig)

    # график 2: нагрузка по ячейкам
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(range(len(hits)), hits, color="tab:blue")
    ax.axhline(sum(hits) / len(hits), color="red", ls="--", label="среднее")
    ax.set_xlabel("номер ячейки")
    ax.set_ylabel("число попаданий")
    ax.set_title("Нагрузка по ячейкам при 85 ключах")
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{folder}/graph2_hits.png", dpi=150)
    plt.close(fig)

    # график 3: размеры 97 и 128
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), sharey=True)
    for ax, kind, name in zip(axes, ("random", "x8"), ("случайные ключи", "ключи, кратные 8")):
        for cap, col in ((97, "tab:blue"), (128, "tab:red")):
            pts = curves[(cap, kind)]
            ax.plot([pts[a][0] for a in grid], [pts[a][1] for a in grid], "o-",
                    color=col, label=f"capacity = {cap}")
        ax.set_title(name)
        ax.set_xlabel("load_factor")
        ax.grid(alpha=0.4)
        ax.legend()
    axes[0].set_ylabel("Среднее число проб")
    fig.tight_layout()
    fig.savefig(f"{folder}/graph3_sizes.png", dpi=150)
    plt.close(fig)


# ---------- Основная часть ----------

def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else None

    print("Проверка формулы дисперсии на примерах из задания:")
    for demo in ([3, 3, 4, 3, 2, 3, 4, 3, 3, 4], [1] * 9 + [22]):
        s = hit_stats(demo)
        print(f"  {demo}: avg = {s['avg']:.2f}, variance = {s['var']:.2f}")

    print("\n=== Эксперимент 1: capacity = 97, step = 1, seed = 42 ===")
    ht, keys, res1, dup = experiment1()
    print("пропущено повторов ключей при генерации:", dup)
    print("Число ключей | load_factor | Среднее число проб | Теория")
    for n, lf, ap in res1:
        print(f"{n:12d} | {lf:11.3f} | {ap:18.3f} | {theory_probes(lf):6.3f}")
    avg1 = experiment1_average()
    print("Среднее по 100 seed (число ключей: среднее число проб), до 95 ключей:")
    print("  " + ", ".join(f"{n}: {v:.3f}" for n, v in avg1.items()))
    lf_big, ap_big = check_large_table()
    print(f"проверка на большой таблице (capacity = 10007): load_factor = {lf_big:.3f}, "
          f"среднее число проб = {ap_big:.3f}, теория = {theory_probes(lf_big):.3f}")
    print(f"для 97 ячеек при том же заполнении (85 ключей, среднее по 100 seed): {avg1[85]:.3f}")
    # сравнение зон
    low = [ap for n, lf, ap in res1 if lf <= 0.7]
    print(f"при load_factor <= 0.7: от {low[0]:.3f} до {low[-1]:.3f}")
    print("при load_factor > 0.8:", ", ".join(f"{lf:.3f} -> {ap:.3f}" for n, lf, ap in res1 if lf > 0.8))

    print("\n=== Эксперимент 2: распределение нагрузки (85 ключей) ===")
    hits, st, home = experiment2(ht)
    print(f"сумма попаданий = {sum(hits)} (среднее число проб {sum(hits) / len(keys):.3f})")
    print(f"min_hits = {st['min']}, max_hits = {st['max']}, "
          f"avg_hits = {st['avg']:.3f}, variance = {st['var']:.3f}")
    print(f"max_hits / avg_hits = {st['max'] / st['avg']:.2f}")
    print(f"ячеек с нулевой нагрузкой: {hits.count(0)}")
    hs = hit_stats(home)
    print(f"домашние адреса key % 97: min = {hs['min']}, max = {hs['max']}, "
          f"avg = {hs['avg']:.3f}, variance = {hs['var']:.3f}")
    print("hits по ячейкам:", hits)

    print("\n=== Эксперимент 3: 97 (простое) и 128 (степень двойки) ===")
    grid, curves, stats = experiment3()
    names = {"random": "случайные", "x8": "кратные 8"}
    print("Среднее число проб (load_factor в скобках), seed = 42:")
    print("load_factor | 97 случайные | 128 случайные | 97 кратные 8 | 128 кратные 8")
    for a in grid:
        cells = []
        for kind in ("random", "x8"):
            for cap in (97, 128):
                lf, ap = curves[(cap, kind)][a]
                cells.append(f"{ap:6.3f} ({lf:.3f})")
        # порядок колонок: 97 random, 128 random, 97 x8, 128 x8
        print(f"{a:11.1f} | " + " | ".join(cells))
    print("Статистика распределения при финальном заполнении (load_factor = 0.9):")
    print("размер | ключи   | ключей | load_factor | ср. проб | min | max | avg_hits | variance")
    for kind in ("random", "x8"):
        for cap in (97, 128):
            n, lf, ap, s = stats[(cap, kind)]
            print(f"{cap:6d} | {names[kind]:9s} | {n:6d} | {lf:11.3f} | {ap:8.3f} | "
                  f"{s['min']:3d} | {s['max']:3d} | {s['avg']:8.3f} | {s['var']:8.3f}")
    avg3 = experiment3_average()
    print("Случайные ключи, среднее по 100 seed (ср. проб, variance):")
    for cap, (ap, var) in avg3.items():
        print(f"  capacity = {cap}: {ap:.3f}, {var:.3f}")

    print("\n=== Контрольный вопрос 3: удаление через EMPTY ===")
    for name, val in delete_demo().items():
        print(f"  search(15), {name}: {val}")

    if folder:
        save_plots(folder, res1, avg1, hits, grid, curves)
    return {"ht": ht, "keys": keys, "res1": res1, "avg1": avg1, "hits": hits, "st": st,
            "home": home, "grid": grid, "curves": curves, "stats": stats, "avg3": avg3,
            "demo": delete_demo(), "dup": dup}


if __name__ == "__main__":
    main()
