"""Лабораторная работа по графам. Запуск: python3 lab_graphs.py."""

import argparse
import json
import math
import platform
import random
from collections import Counter, deque
from pathlib import Path
from statistics import median
from time import perf_counter


ALPHABET = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
RANK = {letter: i for i, letter in enumerate(ALPHABET, 1)}
SEED = 314159
PROVERB = "Без труда не вытащишь и рыбку из пруда"
PEERS = (
    ("Северинов", "Константин"),
    ("Белослудцева", "Валерия"),
    ("Макин", "Александр"),
)


# Оставляет только русские буквы и переводит их в верхний регистр.
def letters(text):
    return "".join(char for char in text.upper() if char in RANK)


# Строит списки и матрицу смежности по соседним буквам строки.
def build_graph(text):
    word = letters(text)
    vertices = sorted(set(word), key=RANK.get)
    neighbours = {v: set() for v in vertices}
    for u, v in zip(word, word[1:]):
        if u != v:  # Простой граф: совпадающие буквы не образуют петлю.
            neighbours[u].add(v)
            neighbours[v].add(u)
    adj = {v: sorted(neighbours[v], key=RANK.get) for v in vertices}
    matrix = [[int(v in neighbours[u]) for v in vertices] for u in vertices]
    return adj, matrix


# Возвращает каждое неориентированное ребро один раз.
def edges_of(adj):
    return [(u, v) for u, ns in adj.items() for v in ns if RANK[u] < RANK[v]]


# Отмечает концы каждого ребра в отдельном столбце матрицы.
def incidence_matrix(adj, edges):
    return [[int(v in edge) for edge in edges] for v in adj]


# Возвращает порядок DFS, предшественников и число просмотров соседей.
def dfs(adj, start=None):
    """Алгоритм 7.1. Считаем каждую прочитанную запись списка смежности."""
    roots = list(adj) if start is None else [start]
    marked = dict.fromkeys(adj, False)
    order, parent, steps = [], {}, 0

    # Помечает вершину и рекурсивно обходит её непосещённых соседей.
    def visit(u):
        nonlocal steps
        marked[u] = True
        order.append(u)
        for v in adj[u]:
            steps += 1
            if not marked[v]:
                parent[v] = u
                visit(v)

    for root in roots:
        if not marked[root]:
            parent[root] = None
            visit(root)
    return order, parent, steps


# Возвращает порядок BFS, предшественников и число просмотров соседей.
def bfs(adj, start=None):
    """Алгоритм 7.2. Пометка при постановке в очередь исключает повторы."""
    roots = list(adj) if start is None else [start]
    order, parent, steps = [], {}, 0
    for root in roots:
        if root in parent:
            continue
        parent[root] = None
        queue = deque([root])
        while queue:
            u = queue.popleft()
            order.append(u)
            for v in adj[u]:
                steps += 1
                if v not in parent:
                    parent[v] = u
                    queue.append(v)
    return order, parent, steps


# Идёт от цели к старту по предшественникам и разворачивает цепь.
def tree_path(parent, start, end):
    path = []
    while end is not None and end in parent:
        path.append(end)
        if end == start:
            return path[::-1]
        end = parent[end]
    return []


# Записывает веса рёбер, нули на диагонали и ∞ для несмежных пар.
def weight_matrix(adj):
    return [
        [0 if u == v else abs(RANK[u] - RANK[v]) if v in adj[u] else math.inf
         for v in adj]
        for u in adj
    ]


# Вычисляет кратчайшие расстояния между всеми парами вершин.
def floyd(weight):
    """Алгоритм 7.3. next_hop хранит первую вершину после начала пути."""
    n = len(weight)
    dist = [row.copy() for row in weight]
    next_hop = [
        [j if dist[i][j] < math.inf else None for j in range(n)]
        for i in range(n)
    ]
    for k in range(n):
        for i in range(n):
            via = dist[i][k]
            row = dist[i]
            for j in range(n):
                candidate = via + dist[k][j]
                if candidate < row[j]:
                    row[j] = candidate
                    next_hop[i][j] = next_hop[i][k]
    return dist, next_hop


# Возвращает вес и вершины кратчайшего пути между двумя буквами.
def weighted_path(vertices, dist, next_hop, start, end):
    i, j = vertices.index(start), vertices.index(end)
    length = dist[i][j]
    if next_hop[i][j] is None:
        return math.inf, []
    path = [vertices[i]]
    while i != j:
        i = next_hop[i][j]
        path.append(vertices[i])
    return length, path


# Находит наибольшее расстояние и все пары, где оно достигается.
def diameter(vertices, dist):
    if not vertices:
        return 0, []
    pairs = [(dist[i][j], u, vertices[j])
             for i, u in enumerate(vertices) for j in range(i + 1, len(vertices))]
    farthest = max((value for value, _, _ in pairs), default=0)
    return farthest, [(u, v) for value, u, v in pairs if value == farthest]


# Возвращает нечётные вершины и эйлерову цепь, если она существует.
def euler_trail(adj):
    """Проверяем степени и строим маршрут алгоритмом Хиерхольцера."""
    active = [v for v in adj if adj[v]]
    odd = [v for v in active if len(adj[v]) % 2]
    if not active:
        return odd, list(adj)[:1]
    if len(odd) not in (0, 2):
        return odd, []
    reached, _, _ = bfs(adj, active[0])
    if set(reached) != set(active):
        return odd, []
    unused = {u: set(ns) for u, ns in adj.items()}
    stack = [odd[0] if odd else active[0]]
    backward = []
    while stack:
        u = stack[-1]
        if unused[u]:
            v = min(unused[u], key=RANK.get)
            unused[u].remove(v)
            unused[v].remove(u)
            stack.append(v)
        else:
            backward.append(stack.pop())
    return odd, backward[::-1]


# Сравнивает обходы, число просмотров и длины цепей для всех пар.
def traversal_experiment(adj, start, end):
    comparison = []
    for name, run in (("DFS", dfs), ("BFS", bfs)):
        order, _, count = run(adj)
        from_start, parent, start_steps = run(adj, start)
        comparison.append({
            "algorithm": name, "order": order, "steps": count,
            "rooted": from_start,
            "rooted_steps": start_steps, "path": tree_path(parent, start, end),
        })
    maximum_gap, strict = 0, None
    tested = 0
    for i, u in enumerate(adj):
        _, d_parents, _ = dfs(adj, u)
        _, b_parents, _ = bfs(adj, u)
        for v in list(adj)[i + 1:]:
            d_path = tree_path(d_parents, u, v)
            b_path = tree_path(b_parents, u, v)
            gap = len(d_path) - len(b_path)
            assert gap >= 0
            tested += 1
            if gap > maximum_gap:
                maximum_gap, strict = gap, (u, v, d_path, b_path)
    return {"runs": comparison, "strict": strict, "pairs_tested": tested}


# Строит графы по фамилиям и первым буквам имён, сравнивает диаметры.
def diameter_experiment(examples):
    rows = []
    for surname, name in examples:
        surname = letters(surname)
        word = f"{surname} {letters(name)[:3]}"
        adj, _ = build_graph(word)
        dist, _ = floyd(weight_matrix(adj))
        value, pairs = diameter(list(adj), dist)
        rows.append({"word": word, "surname_length": len(surname), "n": len(adj),
                     "m": len(edges_of(adj)), "diameter": value, "pairs": pairs})
    return rows


# Берёт начало строки до появления заданного числа разных букв.
def prefix_with_vertices(text, size):
    found = set()
    word = letters(text)
    for i, ch in enumerate(word, 1):
        found.add(ch)
        if len(found) == size:
            return word[:i]
    raise ValueError(f"Недостаточно букв для графа из {size} вершин")


# Возвращает медиану времени одного вызова по нескольким сериям.
def elapsed(function, repeats=15, batch=1):
    function()  # Прогрев.
    times = []
    for _ in range(repeats):
        start = perf_counter()
        for _ in range(batch):
            function()
        times.append((perf_counter() - start) / batch)
    return median(times)


# Замеряет время Флойда на графах из 5, 10, 15 и 20 вершин.
def scaling_experiment(text):
    rows = []
    for n in (5, 10, 15, 20):
        prefix = prefix_with_vertices(text, n)
        adj, _ = build_graph(prefix)
        weight = weight_matrix(adj)
        # В замер входит Флойд, весовая матрица уже построена.
        time_us = elapsed(lambda: floyd(weight), batch=40) * 1e6
        rows.append({"n": n, "n3": n**3, "m": len(edges_of(adj)),
                     "prefix": prefix, "us": time_us})
    return rows


# Сравнивает проверку смежности для одной и той же тысячи запросов.
def adjacency_experiment(text):
    adj, matrix = build_graph(prefix_with_vertices(text, 20))
    vertices = list(adj)
    index = {v: i for i, v in enumerate(vertices)}
    neighbours = [[index[v] for v in adj[u]] for u in vertices]
    rng = random.Random(SEED)
    queries = [
        (rng.randrange(len(adj)), rng.randrange(len(adj))) for _ in range(1000)
    ]

    # Считает смежные пары по значениям ячеек матрицы.
    def by_matrix():
        return sum(matrix[i][j] for i, j in queries)

    # Считает смежные пары поиском вершины в списке соседей.
    def by_lists():
        return sum(j in neighbours[i] for i, j in queries)

    hits = by_matrix()
    assert hits == by_lists()
    matrix_us = elapsed(by_matrix, batch=40) * 1e6
    lists_us = elapsed(by_lists, batch=40) * 1e6
    m = len(edges_of(adj))
    return {"n": len(adj), "m": m, "queries": len(queries), "hits": hits,
            "matrix_us": matrix_us, "lists_us": lists_us}


# Собирает модель графа, результаты алгоритмов и четыре эксперимента.
def collect(surname, name, patronymic, peers, query):
    word = f"{letters(surname)} {letters(name)[:3]}"
    adj, matrix = build_graph(word)
    vertices = list(adj)
    edges = edges_of(adj)
    degrees = {v: len(adj[v]) for v in vertices}
    assert sum(degrees.values()) == 2 * len(edges)
    incidence = incidence_matrix(adj, edges)
    weight = weight_matrix(adj)
    dist, next_hop = floyd(weight)
    largest, farthest = diameter(vertices, dist)
    q_start, q_end = query or farthest[0]
    length, path = weighted_path(vertices, dist, next_hop, q_start, q_end)
    odd, trail = euler_trail(adj)
    assert Counter(frozenset(e) for e in zip(trail, trail[1:])) == Counter(
        frozenset(e) for e in edges
    ) or not trail
    first, last = letters(surname)[0], letters(surname)[-1]
    expanded = " ".join(x for x in (surname, name, patronymic) if x).upper()
    if len(set(letters(expanded))) < 20:
        expanded += " " + PROVERB.upper()
    return {
        "word": word, "surname": surname, "name": name, "patronymic": patronymic,
        "vertices": vertices, "adj": adj, "edges": edges, "matrix": matrix,
        "incidence": incidence, "degrees": degrees,
        "weight": [[None if v == math.inf else v for v in row] for row in weight],
        "dist": dist, "diameter": largest, "farthest": farthest,
        "query": [q_start, q_end], "length": length, "path": path,
        "odd": odd, "trail": trail, "traversal_pair": [first, last],
        "exp1": traversal_experiment(adj, first, last),
        "exp2": diameter_experiment(peers), "exp3": scaling_experiment(expanded),
        "exp4": adjacency_experiment(expanded), "expanded": expanded,
        "python": platform.python_version(), "system": f"{platform.system()} {platform.machine()}",
    }


# Печатает модель графа и результаты экспериментов в консоли.
def print_results(data, section="all"):
    # Соединяет вершины цепи тире.
    chain = lambda path: " – ".join(path)
    # Соединяет значения через пробел для компактного вывода.
    join = lambda values: " ".join(map(str, values))
    if section in ("all", "model"):
        print("Граф:", data["word"])
        print("Вершины:", join(data["vertices"]))
        print("Рёбра:", ", ".join(chain(e) for e in data["edges"]))
        print("Смежность и степени:")
        for v, ns in data["adj"].items():
            print(f"  {v} → {join(ns)}  |  степень {data['degrees'][v]}")
        print(f"Сумма степеней = {sum(data['degrees'].values())}; 2m = {2*len(data['edges'])}")
        for row in data["exp1"]["runs"]:
            print(f"{row['algorithm']}: {join(row['order'])} | шагов {row['steps']}")
            print(f"  цепь {chain(row['path'])} | рёбер {len(row['path'])-1}")
        print(f"Флойд: {chain(data['path'])}, вес {data['length']}")
        print("Диаметр:", data["diameter"], "|", ", ".join(chain(x) for x in data["farthest"]))
        print("Нечётные вершины:", join(data["odd"]))
        print("Эйлерова цепь:", chain(data["trail"]))
    if section in ("all", "experiments"):
        print("Диаметры графов однокурсников")
        for row in data["exp2"]:
            print(f"  {row['word']} | вершин {row['n']} | диаметр {row['diameter']}")
        print("Флойд, медиана времени одного запуска")
        for row in data["exp3"]:
            print(f"  n={row['n']:2}; n³={row['n3']:4}; {row['us']:8.2f} мкс")
        row = data["exp4"]
        print(f"Смежность: n={row['n']}, m={row['m']}, запросов {row['queries']}")
        print(f"  Матрица {row['matrix_us']:.2f} мкс | Списки {row['lists_us']:.2f} мкс")
        print(f"  Оба метода нашли {row['hits']} смежных пар")


# Сохраняет рисунок графа и график времени Флойда в PNG.
def save_figures(data, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle

    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 11, "text.color": "black",
        "axes.labelcolor": "black", "axes.titlecolor": "black", "axes.edgecolor": "black",
        "xtick.color": "black", "ytick.color": "black", "legend.labelcolor": "black",
    })
    output.mkdir(parents=True, exist_ok=True)
    vertices = data["vertices"]
    own = {"У": (0, 0), "Л": (-1.15, .95), "Ь": (-2.15, 0), "З": (-1.15, -.95),
           "Е": (.72, -1.02), "В": (1.94, -.88), "Т": (1.15, .77),
           "И": (2.43, 1.07), "М": (3.55, .91)}
    pos = own if set(vertices) == set(own) else {
        v: (math.cos(2 * math.pi * i / len(vertices)),
            math.sin(2 * math.pi * i / len(vertices))) for i, v in enumerate(vertices)
    }
    fig, ax = plt.subplots(figsize=(8, 3.4), layout="constrained")
    for u, v in data["edges"]:
        a, b = pos[u], pos[v]
        ax.plot((a[0], b[0]), (a[1], b[1]), color="#536275", linewidth=1.7, zorder=1)
        weight = abs(RANK[u]-RANK[v])
        ax.text((a[0]+b[0])/2, (a[1]+b[1])/2, str(weight), ha="center", va="center",
                color="#000000", bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.7}, zorder=2)
    for v in vertices:
        ax.add_patch(Circle(pos[v], .18, facecolor="#e8eef5", edgecolor="black", linewidth=1.2, zorder=3))
        ax.text(*pos[v], v, ha="center", va="center", fontweight="bold", color="#000000", zorder=4)
    ax.set_aspect("equal")
    ax.autoscale()
    ax.margins(.08)
    ax.axis("off")
    fig.savefig(output / "weighted_graph.png", dpi=210, bbox_inches="tight", pad_inches=.15)
    plt.close(fig)

    rows = data["exp3"]
    fig, ax = plt.subplots(figsize=(7.1, 3.15), layout="constrained")
    ax.plot([row["n3"] for row in rows], [row["us"] for row in rows],
            marker="o", markersize=5, linewidth=1.6, color="#345789")
    for row in rows:
        ax.annotate(f"n = {row['n']}", (row["n3"], row["us"]), xytext=(0, 11),
                    textcoords="offset points", ha="center", va="bottom",
                    fontsize=9, color="#000000")
    ax.set_xlabel("Число проверок n³")
    ax.set_ylabel("Время, мкс")
    ax.grid(color="#dddddd")
    ax.set_xlim(-250, 8950)
    ax.set_ylim(0, max(row["us"] for row in rows) * 1.16)
    fig.savefig(output / "floyd_scaling.png", dpi=210)
    plt.close(fig)


# Разбирает параметры запуска и выводит результаты в выбранном формате.
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--surname", default="Ульзутуев")
    parser.add_argument("--name", default="Тимофей")
    parser.add_argument("--patronymic", default="Витальевич")
    parser.add_argument("--peer", nargs=2, action="append", metavar=("ФАМИЛИЯ", "ИМЯ"))
    parser.add_argument("--path", nargs=2, metavar=("ОТ", "ДО"))
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--figures", type=Path)
    args = parser.parse_args()
    adj, _ = build_graph(f"{letters(args.surname)} {letters(args.name)[:3]}")
    if not letters(args.surname) or len(adj) < 2:
        parser.error("Нужны фамилия и граф хотя бы из двух разных русских букв")
    query = tuple(x.upper() for x in args.path) if args.path else None
    if query and any(x not in adj for x in query):
        parser.error("Укажи две буквы из графа: " + ", ".join(adj))
    data = collect(args.surname, args.name, args.patronymic, args.peer or PEERS, query)
    if args.figures:
        save_figures(data, args.figures)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False))
    else:
        print_results(data)


if __name__ == "__main__":
    main()
