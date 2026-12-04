from collections import deque
from math import inf


def pert(edges, source, sink):
    vertices = sorted({v for u, v, _ in edges} | {u for u, _, _ in edges})
    outgoing = {v: [] for v in vertices}
    indegree = dict.fromkeys(vertices, 0)
    for u, v, days in edges:
        outgoing[u].append((v, days))
        indegree[v] += 1
    queue = deque(v for v in vertices if indegree[v] == 0)
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)
        for v, _ in outgoing[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)
    if len(order) != len(vertices):
        raise ValueError("Для PERT требуется ациклическая сеть")
    early = dict.fromkeys(vertices, -inf)
    early[source] = 0
    for u in order:
        for v, days in outgoing[u]:
            early[v] = max(early[v], early[u] + days)
    late = dict.fromkeys(vertices, inf)
    late[sink] = early[sink]
    for u in reversed(order):
        for v, days in outgoing[u]:
            late[u] = min(late[u], late[v] - days)

    def critical(u, path):
        if u == sink:
            yield path
        else:
            for v, days in outgoing[u]:
                if late[v] - early[u] - days == 0:
                    yield from critical(v, path + [v])

    reserves = [(u, v, late[v] - early[u] - days) for u, v, days in edges]
    return early, late, list(critical(source, [source])), reserves


if __name__ == "__main__":
    edges = [(1, 2, 7), (1, 3, 6), (2, 4, 4), (3, 4, 5), (3, 5, 8), (4, 5, 4)]
    early, late, paths, reserves = pert(edges, 1, 5)
    print("Длительность:", early[5])
    print("Ранние сроки:", early)
    print("Поздние сроки:", late)
    for path in paths:
        print("Критический путь:", *path, sep=" ")
    for u, v, reserve in reserves:
        print(f"{u} → {v}: резерв {reserve}")
