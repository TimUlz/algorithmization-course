from collections import deque


def max_flow(edges, source, sink):
    residual = {}
    for u, v, capacity in edges:
        residual.setdefault(u, {})
        residual.setdefault(v, {})
        residual[u][v] = capacity
        residual[v].setdefault(u, 0)
    total = 0
    steps = []
    while True:
        parent = {source: None}
        queue = deque([source])
        while queue and sink not in parent:
            u = queue.popleft()
            for v, capacity in residual[u].items():
                if capacity > 0 and v not in parent:
                    parent[v] = u
                    queue.append(v)
        if sink not in parent:
            return total, steps, set(parent)
        path = [sink]
        while path[-1] != source:
            path.append(parent[path[-1]])
        path.reverse()
        arcs = list(zip(path, path[1:]))
        delta = min(residual[u][v] for u, v in arcs)
        for u, v in arcs:
            residual[u][v] -= delta
            residual[v][u] += delta
        total += delta
        steps.append((path, delta, total))


if __name__ == "__main__":
    edges = [("S", "A", 4), ("S", "B", 3), ("A", "C", 2),
             ("A", "B", 3), ("B", "D", 4), ("C", "D", 3),
             ("C", "T", 2), ("D", "T", 5)]
    total, steps, source_side = max_flow(edges, "S", "T")
    for path, delta, subtotal in steps:
        print(" → ".join(path), "| узкое место:", delta, "| поток:", subtotal)
    cut = [(u, v, cap) for u, v, cap in edges
           if u in source_side and v not in source_side]
    print("Максимальный поток:", total)
    print("Разрез:", cut)
