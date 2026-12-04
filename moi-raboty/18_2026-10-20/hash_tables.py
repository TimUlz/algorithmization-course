# Хеширование: хеш-функции, хеш-таблица с цепочками и с открытой адресацией
import random
from enum import Enum, auto


# ---------- хеш-функции (из лекции) ----------
def hash_mod(key, n):
    """Метод деления: остаток от деления на размер таблицы."""
    return key % n


def hash_multiplicative(key, n, c1=7, c2=3):
    """Мультипликативная: (key * C1 + C2) mod n."""
    return (key * c1 + c2) % n


def hash_mid_square(key, n):
    """Квадрат середины: берём средние цифры квадрата ключа."""
    s = str(key * key)
    mid = len(s) // 2
    digits = min(len(str(n)), len(s))
    start = max(0, mid - digits // 2)
    kc = int(s[start:start + digits])
    return kc % n


# ---------- метод цепочек ----------
class ChainedHashTable:
    """В каждой ячейке лежит список пар (ключ, значение) - цепочка ключей-синонимов."""

    def __init__(self, capacity):
        self.n = capacity
        self.buckets = [[] for _ in range(capacity)]
        self.size = 0

    def _h(self, key):
        return key % self.n

    def insert(self, key, value):
        chain = self.buckets[self._h(key)]
        for pair in chain:
            if pair[0] == key:           # такой ключ уже есть - обновляем
                pair[1] = value
                return
        chain.append([key, value])
        self.size += 1

    def search(self, key):
        """Возвращает (значение или None, число сравнений ключей)."""
        comparisons = 0
        for k, v in self.buckets[self._h(key)]:
            comparisons += 1
            if k == key:
                return v, comparisons
        return None, comparisons

    def delete(self, key):
        chain = self.buckets[self._h(key)]
        for i, pair in enumerate(chain):
            if pair[0] == key:
                del chain[i]             # с цепочками удаление простое
                self.size -= 1
                return True
        return False

    @property
    def load_factor(self):
        return self.size / self.n

    def show(self):
        for i, chain in enumerate(self.buckets):
            if chain:
                print(f"  [{i:>2}] " + " -> ".join(str(k) for k, _ in chain))


# ---------- открытая адресация ----------
class State(Enum):
    EMPTY = auto()       # никогда не использовалась
    OCCUPIED = auto()    # лежит ключ
    DELETED = auto()     # ключ удалён (поиск идёт дальше, вставка может занять)


class OpenAddressingHashTable:
    """Открытая адресация. Метод рехеширования: linear, quadratic или double."""

    def __init__(self, capacity, method="linear"):
        self.n = capacity
        self.method = method
        self.keys = [None] * capacity
        self.values = [None] * capacity
        self.state = [State.EMPTY] * capacity
        self.size = 0

    def _addr(self, key, i):
        h = key % self.n
        if self.method == "linear":            # h + i
            return (h + i) % self.n
        if self.method == "quadratic":         # h + i + i^2
            return (h + i + i * i) % self.n
        h2 = 1 + key % (self.n - 1)            # двойное: h1 + i * h2
        return (h + i * h2) % self.n

    def insert(self, key, value):
        """Алгоритм вставки. Возвращает True, если удалось разместить."""
        first_free = None                      # первая свободная или удалённая ячейка на пути
        for i in range(self.n):
            a = self._addr(key, i)
            if self.state[a] == State.OCCUPIED and self.keys[a] == key:
                self.values[a] = value         # ключ уже есть
                return True
            if self.state[a] == State.EMPTY:
                if first_free is None:
                    first_free = a
                break                          # дальше искать нет смысла
            if self.state[a] == State.DELETED and first_free is None:
                first_free = a
        if first_free is None:
            return False                       # таблица переполнена
        self.keys[first_free] = key
        self.values[first_free] = value
        self.state[first_free] = State.OCCUPIED
        self.size += 1
        return True

    def search(self, key):
        """Возвращает (значение или None, число проб - просмотренных ячеек)."""
        probes = 0
        for i in range(self.n):
            a = self._addr(key, i)
            probes += 1
            if self.state[a] == State.EMPTY:   # дошли до свободной - ключа нет
                return None, probes
            if self.state[a] == State.OCCUPIED and self.keys[a] == key:
                return self.values[a], probes
        return None, probes

    def delete(self, key, naive=False):
        """Удаление. С naive=True ячейка просто освобождается (так делать нельзя)."""
        for i in range(self.n):
            a = self._addr(key, i)
            if self.state[a] == State.EMPTY:
                return False
            if self.state[a] == State.OCCUPIED and self.keys[a] == key:
                self.state[a] = State.EMPTY if naive else State.DELETED
                self.size -= 1
                return True
        return False

    @property
    def load_factor(self):
        return self.size / self.n

    def show(self):
        cells = []
        for i in range(self.n):
            if self.state[i] == State.OCCUPIED:
                cells.append(f"{self.keys[i]}")
            elif self.state[i] == State.DELETED:
                cells.append("del")
            else:
                cells.append(".")
        print("  индекс: " + " ".join(f"{i:>3}" for i in range(self.n)))
        print("  ячейка: " + " ".join(f"{c:>3}" for c in cells))


# ---------- демонстрации ----------
def demo_functions():
    print("=== 1. Хеш-функции (размер таблицы n = 13) ===")
    print(f"{'ключ':>6} {'mod':>5} {'мультипл.':>10} {'квадрат середины':>17}")
    for key in (5, 18, 31, 100, 1234):
        print(f"{key:>6} {hash_mod(key, 13):>5} {hash_multiplicative(key, 13):>10} {hash_mid_square(key, 13):>17}")

    print()
    print("Равномерность: 10000 случайных ключей, n = 97 (в среднем должно быть ~103 на ячейку)")
    random.seed(42)
    keys = [random.randint(0, 10_000_000) for _ in range(10_000)]
    stats = {}
    for name, f in (("mod", hash_mod), ("мультипликативная", hash_multiplicative)):
        hits = [0] * 97
        for k in keys:
            hits[f(k, 97)] += 1
        avg = sum(hits) / 97
        var = sum((x - avg) ** 2 for x in hits) / 97
        stats[name] = (avg, var, max(hits))
        print(f"  {name:<18} среднее {avg:.1f}, дисперсия {var:.1f}, максимум в ячейке {max(hits)}")

    print()
    print("Плохой выбор размера: ключи 0, 10, 20, ..., 9990 (1000 штук)")
    bad = {}
    for n in (100, 97):
        used = len({hash_mod(k, n) for k in range(0, 10_000, 10)})
        bad[n] = used
        print(f"  n = {n:>3}: занято ячеек {used} из {n}")
    return {"stats": stats, "bad": bad}


def demo_tables():
    print()
    print("=== 2. Коллизии: n = 13, ключи 5, 18, 31, 44, 7, 20 ===")
    print("(5, 18, 31, 44 дают один адрес 5; 7 и 20 - адрес 7)")
    data = [5, 18, 31, 44, 7, 20]
    ch = ChainedHashTable(13)
    for k in data:
        ch.insert(k, f"v{k}")
    print("Метод цепочек:")
    ch.show()
    oa = OpenAddressingHashTable(13, "linear")
    for k in data:
        oa.insert(k, f"v{k}")
    print("Открытая адресация, линейное рехеширование:")
    oa.show()
    print(f"коэффициент заполнения: цепочки {ch.load_factor:.3f}, открытая адресация {oa.load_factor:.3f}")
    print("Те же ключи при других методах рехеширования (адрес: ключ), среднее число проб при поиске этих ключей:")
    methods = {}
    for method in ("linear", "quadratic", "double"):
        t = OpenAddressingHashTable(13, method)
        for k in data:
            t.insert(k, 1)
        placed = ", ".join(f"{i}: {t.keys[i]}" for i in range(13) if t.state[i] == State.OCCUPIED)
        avg = sum(t.search(k)[1] for k in data) / len(data)
        methods[method] = avg
        print(f"  {method:<10} {placed}   (в среднем {avg:.2f} пробы)")
    print()
    print(f"{'ключ':>5} | {'цепочки: сравнений':>19} | {'открытая адресация: проб':>25}")
    rows = []
    for k in (5, 18, 31, 44, 7, 20, 99):
        v1, c1 = ch.search(k)
        v2, c2 = oa.search(k)
        assert v1 == v2
        print(f"{k:>5} | {c1:>19} | {c2:>25}   {'(нет в таблице)' if v1 is None else ''}")
        rows.append((k, c1, c2))

    print()
    print("=== 3. Удаление в открытой адресации ===")
    for naive in (False, True):
        t = OpenAddressingHashTable(13, "linear")
        for k in (5, 18, 31):
            t.insert(k, f"v{k}")
        t.delete(18, naive=naive)
        v, p = t.search(31)
        title = "освободить ячейку (EMPTY)" if naive else "пометить DELETED"
        note = "   <- ошибка, ключ 31 «потерялся»" if v is None else ""
        print(f"удалили 18, способ «{title}»: поиск 31 -> {v}, проб {p}{note}")
        if not naive:
            t.show()
    t = OpenAddressingHashTable(13, "linear")
    for k in (5, 18, 31):
        t.insert(k, "x")
    t.delete(18)
    t.insert(44, "new")            # вставка занимает DELETED-ячейку
    print("после вставки 44 на место удалённого:")
    t.show()
    return {"rows": rows, "methods": methods}


def avg_probes(alpha, size=1009, trials=20, seed=1):
    """Среднее число проб/сравнений при заполнении alpha (случайные ключи)."""
    random.seed(seed)
    n_keys = int(alpha * size)
    sum_ok_oa = sum_no_oa = sum_ok_ch = sum_no_ch = 0.0
    for _ in range(trials):
        pool = random.sample(range(10_000_000), n_keys + 2000)
        keys, absent = pool[:n_keys], pool[n_keys:]
        oa = OpenAddressingHashTable(size, "linear")
        ch = ChainedHashTable(size)
        for k in keys:
            oa.insert(k, 1)
            ch.insert(k, 1)
        sum_ok_oa += sum(oa.search(k)[1] for k in keys) / len(keys)
        sum_no_oa += sum(oa.search(k)[1] for k in absent) / len(absent)
        sum_ok_ch += sum(ch.search(k)[1] for k in keys) / len(keys)
        sum_no_ch += sum(ch.search(k)[1] for k in absent) / len(absent)
    return sum_ok_oa / trials, sum_no_oa / trials, sum_ok_ch / trials, sum_no_ch / trials


def demo_load():
    print()
    print("=== 4. Зависимость числа проб от коэффициента заполнения (n = 1009, 20 повторов) ===")
    print("открытая адресация (линейное рехеширование): проб на поиск; цепочки: сравнений ключей")
    print("          открытая адресация         |          цепочки")
    print(f"{'alpha':>6} | {'найден':>8}{'теория':>8} {'нет':>8}{'теория':>8} | {'найден':>8}{'теория':>8} {'нет':>6}{'теория':>8}")
    rows = []
    for alpha in (0.25, 0.5, 0.75, 0.9, 0.95):
        ok_oa, no_oa, ok_ch, no_ch = avg_probes(alpha)
        t_ok_oa = 0.5 * (1 + 1 / (1 - alpha))
        t_no_oa = 0.5 * (1 + 1 / (1 - alpha) ** 2)
        t_ok_ch = 1 + alpha / 2
        t_no_ch = alpha
        print(f"{alpha:>6.2f} | {ok_oa:>8.2f}{t_ok_oa:>8.2f} {no_oa:>8.2f}{t_no_oa:>8.2f} | "
              f"{ok_ch:>8.2f}{t_ok_ch:>8.2f} {no_ch:>6.2f}{t_no_ch:>8.2f}")
        rows.append((alpha, ok_oa, t_ok_oa, no_oa, t_no_oa, ok_ch, t_ok_ch, no_ch, t_no_ch))
    return rows


def demo_worst():
    print()
    print("=== 5. Худший случай: все ключи с одним хешем (n = 1009, ключи 0, 1009, 2018, ...) ===")
    keys = [i * 1009 for i in range(500)]
    ch = ChainedHashTable(1009)
    oa = OpenAddressingHashTable(1009, "linear")
    for k in keys:
        ch.insert(k, 1)
        oa.insert(k, 1)
    avg_ch = sum(ch.search(k)[1] for k in keys) / len(keys)
    avg_oa = sum(oa.search(k)[1] for k in keys) / len(keys)
    print(f"500 ключей, средняя стоимость успешного поиска: цепочки {avg_ch:.1f} сравнений, "
          f"открытая адресация {avg_oa:.1f} проб (это O(n), а не O(1))")
    return avg_ch, avg_oa


def main():
    res = {}
    res["func"] = demo_functions()
    res["tables"] = demo_tables()
    res["load"] = demo_load()
    res["worst"] = demo_worst()
    return res


if __name__ == "__main__":
    main()
