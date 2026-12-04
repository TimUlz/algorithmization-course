from collections import deque


def traverse(graph, starts, breadth=False):
    """Возвращает порядок обхода и номера предшественников."""
    parent = [-1] * len(graph)
    order = []

    def dfs(v):
        order.append(v)
        for u in graph[v]:
            if parent[u] == -1:
                parent[u] = v
                dfs(u)

    for start in starts:
        if parent[start] != -1:
            continue
        parent[start] = 0
        if not breadth:
            dfs(start)
            continue
        queue = deque([start])
        while queue:
            v = queue.popleft()
            order.append(v)
            for u in graph[v]:
                if parent[u] == -1:
                    parent[u] = v
                    queue.append(u)
    return order, parent


def path_to(parent, b):
    if parent[b] == -1:
        return []
    path = []
    while b:
        path.append(b)
        b = parent[b]
    return path[::-1]


def print_path(path):
    if not path:
        print("Цепи нет")
        return
    print("Цепь есть")
    print("Длина:", len(path) - 1)
    print("Путь:", *path)


if __name__ == "__main__":
    n = int(input())
    graph = [[]] + [sorted(set(map(int, input().split()))) for _ in range(n)]
    a, b = map(int, input().split())
    print("DFS:", *traverse(graph, range(1, n + 1))[0])
    print("BFS:", *traverse(graph, range(1, n + 1), breadth=True)[0])
    print("Кратчайшая цепь по BFS")
    print_path(path_to(traverse(graph, [a], breadth=True)[1], b))
    print("Цепь по DFS")
    print_path(path_to(traverse(graph, [a])[1], b))
