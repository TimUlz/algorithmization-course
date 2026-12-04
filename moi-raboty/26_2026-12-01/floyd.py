INF = 999


def floyd(matrix):
    n = len(matrix)
    dist = [
        [0 if i == j else (matrix[i][j] or INF) for j in range(n)]
        for i in range(n)
    ]
    next_vertex = [
        [j if dist[i][j] < INF else None for j in range(n)]
        for i in range(n)
    ]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                candidate = dist[i][k] + dist[k][j]
                if candidate < dist[i][j]:
                    dist[i][j] = candidate
                    next_vertex[i][j] = next_vertex[i][k]
    return dist, next_vertex


if __name__ == "__main__":
    n = int(input())
    if not 1 <= n < INF:
        raise ValueError("Требуется 1 ≤ n < 999")
    matrix = [list(map(int, input().split())) for _ in range(n)]
    a, b = (int(value) - 1 for value in input().split())
    dist, next_vertex = floyd(matrix)
    for row in dist:
        print(*row)
    if next_vertex[a][b] is None:
        print("Цепи нет")
    else:
        print("Длина:", dist[a][b])
        path = [a + 1]
        while a != b:
            a = next_vertex[a][b]
            path.append(a + 1)
        print("Путь:", *path)
