"""Записи, множества и строки. Запуск: python3 lab_records_sets_strings.py."""

import json
import platform
import random
import sys
from dataclasses import dataclass
from operator import attrgetter
from statistics import median
from time import perf_counter_ns


SEED = 314159
REPEATS = 7
BOOK_ORDERS = ("random", "sorted", "reverse", "almost")
QUERY_COUNT = 100_000


def measure(prepare, run, check, repeats=REPEATS):
    """Медиана в наносекундах. Подготовка и проверка идут вне замера."""
    samples = []
    for _ in range(repeats):
        data = prepare()
        start = perf_counter_ns()
        result = run(data)
        samples.append(perf_counter_ns() - start)
        check(data, result)
    return median(samples)


@dataclass(frozen=True)
class Book:
    inv: int
    author: str
    year: int
    price: int | float


def insertion_sort_by_key(books, attr):
    key = attrgetter(attr)
    comparisons = 0
    for i in range(1, len(books)):
        current = books[i]
        current_key = key(current)
        j = i - 1
        while j >= 0:
            comparisons += 1
            if key(books[j]) <= current_key:
                break
            books[j + 1] = books[j]
            j -= 1
        books[j + 1] = current
    return comparisons


def book_experiment():
    rng = random.Random(SEED)
    names = ("Белов", "Волков", "Громов", "Егоров", "Жуков", "Крылов")
    results = []
    for n in (600, 1200, 2400):
        authors = sorted(f"{names[i % len(names)]} А. {i:04d}" for i in range(n))
        books = [
            Book(10001 + i, author, rng.randint(1980, 2026),
                 round(rng.uniform(260, 4800), 2))
            for i, author in enumerate(authors)
        ]
        random_books = rng.sample(books, n)
        almost = books.copy()
        for j in rng.sample(range(0, n - 1, 2), 5):
            almost[j], almost[j + 1] = almost[j + 1], almost[j]
        row = {"n": n}
        for attr in ("inv", "author"):
            times = {}
            counts = {}
            for order, source in zip(
                BOOK_ORDERS, (random_books, books, books[::-1], almost)
            ):
                test = source.copy()
                expected_count = insertion_sort_by_key(test, attr)

                def check(data, comparisons):
                    assert data == books and comparisons == expected_count

                times[order] = measure(
                    source.copy, lambda data: insertion_sort_by_key(data, attr), check
                ) / 1e6
                counts[order] = expected_count
            row[attr] = times
            assert row.get("comparisons", counts) == counts
            row["comparisons"] = counts
        results.append(row)
    return results


def characteristic(days, m):
    return bytes(day in days for day in range(1, m + 1))


def set_operations(a, b):
    if len(a) != len(b):
        raise ValueError("Базовые типы различаются")
    return {
        "A | B": bytes(x | y for x, y in zip(a, b)),
        "A & B": bytes(x & y for x, y in zip(a, b)),
        "A - B": bytes(x & (1 - y) for x, y in zip(a, b)),
        "B - A": bytes(y & (1 - x) for x, y in zip(a, b)),
    }


def bitmask(indices):
    mask = 0
    for index in indices:
        mask |= 1 << index
    return mask


def set_experiment():
    rng = random.Random(SEED + 1)
    days_a = {1, 4, 6, 11, 16, 20, 24, 31}
    days_b = {2, 6, 8, 11, 14, 19, 24, 28, 30}
    a = characteristic(days_a, 31)
    b = characteristic(days_b, 31)
    flags = {"A": a, "B": b, **set_operations(a, b)}
    days = {
        name: [day for day, present in enumerate(values, 1) if present]
        for name, values in flags.items()
    }
    assert days["A | B"] == sorted(days_a | days_b)
    assert days["A & B"] == sorted(days_a & days_b)
    assert days["A - B"] == sorted(days_a - days_b)
    assert days["B - A"] == sorted(days_b - days_a)
    results = []
    memory = {}
    for m in (31, 100, 1000):
        indices = [day - 1 for day in sorted(days_a)] if m == 31 else (
            rng.sample(range(m), m // 2)
        )
        lookup = set(indices)
        flags_by_index = bytes(i in lookup for i in range(m))
        mask = bitmask(indices)
        queries = [rng.randrange(m) for _ in range(QUERY_COUNT)]
        expected = sum(x in lookup for x in queries)
        methods = {
            "list": lambda: sum(x in indices for x in queries),
            "flags": lambda: sum(flags_by_index[x] for x in queries),
            "mask": lambda: sum((mask >> x) & 1 for x in queries),
            "set": lambda: sum(x in lookup for x in queries),
        }

        def check(_, matches):
            assert matches == expected

        row = {"m": m, "k": len(indices), "hits": expected}
        for name, run in methods.items():
            row[name] = measure(lambda: None, lambda _: run(), check) / 1e6
        results.append(row)
        if m == 31:
            memory = {name: sys.getsizeof(value) for name, value in (
                ("list", indices), ("flags", flags_by_index),
                ("mask", mask), ("set", lookup),
            )}
    return {
        "times": results,
        "days": days,
        "flags": {
            name: "".join("T" if value else "F" for value in values)
            for name, values in flags.items()
        },
        "memory": memory,
        "single_query": {name: bool(values[5]) for name, values in flags.items()},
    }


class ArrayString:
    def __init__(self, codes):
        self.X = [len(codes), *codes]

    def codes(self):
        return bytes(self.X[1:])

    def checksum(self):
        cells = self.X
        total = 0
        for i in range(1, cells[0] + 1):
            total += cells[i]
        return total

    def insert_substring(self, k, codes):
        self.X[k + 1:k + 1] = codes
        self.X[0] += len(codes)

    def delete_all(self, code):
        cells = self.X
        write = 1
        for read in range(1, cells[0] + 1):
            if cells[read] != code:
                cells[write] = cells[read]
                write += 1
        del cells[write:]
        removed = cells[0] - write + 1
        cells[0] = write - 1
        return removed

    def delete_first(self, code):
        cells = self.X
        for i in range(1, cells[0] + 1):
            if cells[i] == code:
                del cells[i]
                cells[0] -= 1
                return True
        return False


class LinkedString:
    def __init__(self, codes, capacity):
        self.capacity = capacity
        self.length = 0
        self.X = [0] * (2 * capacity + 3)
        self.X[2] = 3 if capacity else 0
        for k in range(3, len(self.X) - 2, 2):
            self.X[k] = k + 2
        self.insert_substring(0, codes)

    def codes(self):
        result = bytearray()
        k = self.X[1]
        while k:
            result.append(self.X[k + 1])
            k = self.X[k]
        return bytes(result)

    def checksum(self):
        cells = self.X
        k = cells[1]
        total = 0
        while k:
            total += cells[k + 1]
            k = cells[k]
        return total

    def insert_substring(self, k, codes):
        """k — адрес живого звена, 0 — вставка в начало."""
        if len(codes) > self.capacity - self.length:
            raise ValueError("В массиве недостаточно свободных звеньев")
        anchor = k or 1
        cells = self.X
        for code in codes:
            free = cells[2]
            cells[2] = cells[free]
            cells[free], cells[free + 1] = cells[anchor], code
            cells[anchor] = free
            anchor = free
        self.length += len(codes)

    def unlink(self, previous, k):
        cells = self.X
        cells[previous] = cells[k]
        cells[k], cells[k + 1] = cells[2], 0
        cells[2] = k
        self.length -= 1

    def delete_all(self, code):
        previous = 1
        k = self.X[1]
        removed = 0
        while k:
            following = self.X[k]
            if self.X[k + 1] == code:
                self.unlink(previous, k)
                removed += 1
            else:
                previous = k
            k = following
        return removed

    def delete_first(self, code):
        previous = 1
        cells = self.X
        k = cells[1]
        while k:
            if cells[k + 1] == code:
                self.unlink(previous, k)
                return True
            previous, k = k, cells[k]
        return False


def encode(text):
    return text.encode("cp1251")


def string_experiment():
    examples = {}
    for word in ("АТОМ", "АЛГОРИТМ"):
        codes = encode(word)
        examples[word] = [
            ArrayString(codes).X, LinkedString(codes, len(codes) + 1).X
        ]

    rng = random.Random(SEED + 2)
    alphabet = encode("АБВГДЕЖЗИКЛМНОПРСТ")
    passes = []
    for n in (1600, 6400, 25600):
        codes = bytes(rng.choices(alphabet, k=n))
        expected = sum(codes)

        def check(_, total):
            assert total == expected

        array = ArrayString(codes)
        linked = LinkedString(codes, n)
        row = {"n": n}
        for name, representation in (("array", array), ("linked", linked)):
            row[name] = measure(
                lambda: representation, lambda obj: obj.checksum(), check
            ) / 1e3
        passes.append(row)

    n = 24_000
    cycles = 18
    source = bytes(rng.choices(alphabet, k=n))
    code = encode("Я")
    middle = n // 2
    original_sum = sum(source)
    mixed = []
    for insertions in (0, 1, 5, 10, 25, 50, 100, 200, 400, 800, 1600):
        inserted = cycles * insertions
        expected = source[:middle] + code * inserted + source[middle:]
        expected_total = (
            cycles * original_sum + code[0] * insertions * cycles * (cycles + 1) // 2
        )

        def check(obj, total):
            assert total == expected_total and obj.codes() == expected

        def workload(obj, anchor):
            total = 0
            for _ in range(cycles):
                for _ in range(insertions):
                    obj.insert_substring(anchor, code)
                total += obj.checksum()
            return total

        mixed.append({
            "insertions": insertions,
            "share": 100 * insertions / (insertions + 1),
            "array": measure(
                lambda: ArrayString(source), lambda obj: workload(obj, middle), check
            ) / 1e6,
            "linked": measure(
                lambda: LinkedString(source, n + inserted),
                lambda obj: workload(obj, 2 * middle + 1), check
            ) / 1e6,
        })
    return {"examples": examples, "passes": passes, "mixed": mixed,
            "mixed_n": n, "mixed_cycles": cycles}


def check_string_edges():
    target = encode("А")[0]
    checks = []
    for text, inserted, expected in (
        ("АААА", "", ""), ("АРБУЗ", "", "РБУЗ"), ("", "ЛАБ", "ЛАБ"),
        ("БААВАД", "", "БВД"), ("БВГ", "", "БВГ"),
    ):
        source = encode(text)
        for obj in (ArrayString(source), LinkedString(source, 10)):
            if inserted:
                obj.insert_substring(0, encode(inserted))
            else:
                assert obj.delete_all(target) == text.count("А")
            assert obj.codes() == encode(expected)
        checks.append([text, inserted, expected])
    array = ArrayString(encode("ТОЧКА"))
    linked = LinkedString(encode("ТОЧКА"), 8)
    array.insert_substring(1, encode("ЖБЕ"))
    linked.insert_substring(linked.X[1], encode("ЖБЕ"))
    assert array.codes() == linked.codes() == encode("ТЖБЕОЧКА")
    linked.delete_all(encode("О")[0])
    linked.insert_substring(0, encode("Я"))
    assert linked.codes() == encode("ЯТЖБЕЧКА")
    return checks


def deletion_experiment():
    edges = check_string_edges()
    rng = random.Random(SEED + 3)
    target = encode("А")[0]
    needle = bytes([target])
    filler = encode("БВГД")
    results = []
    for n in (1000, 5000, 20000):
        for location in ("spread", "prefix"):
            source = bytearray(filler[i % len(filler)] for i in range(n))
            positions = (rng.sample(range(n), n // 5) if location == "spread"
                         else range(n // 5))
            for i in positions:
                source[i] = target
            source = bytes(source)
            expected_one = source.replace(needle, b"", 100)
            expected_all = source.replace(needle, b"")

            def check_one(obj, removed):
                assert removed == 100 and obj.codes() == expected_one

            def check_all(obj, removed):
                assert removed == n // 5 and obj.codes() == expected_all

            runs = {
                "array": lambda: ArrayString(source),
                "linked": lambda: LinkedString(source, n),
            }
            row = {"n": n, "location": location}
            for name, prepare in runs.items():
                row[name] = measure(
                    prepare, lambda obj: sum(obj.delete_first(target) for _ in range(100)),
                    check_one,
                ) / 1e6
                if location == "spread":
                    row[name + "_all"] = measure(
                        prepare, lambda obj: obj.delete_all(target), check_all
                    ) / 1e6
            results.append(row)
    return {"edge_checks": edges, "times": results}


def main():
    results = {
        "python": platform.python_version(),
        "platform": f"{platform.system()} {platform.machine()}",
        "seed": SEED,
        "repeats": REPEATS,
        "books": book_experiment(),
        "sets": set_experiment(),
        "strings": string_experiment(),
        "deletion": deletion_experiment(),
    }
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
