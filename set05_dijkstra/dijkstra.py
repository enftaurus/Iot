# Set 5 (a) - Dijkstra's Shortest Path Algorithm
# Run:  python3 dijkstra.py
#
# Hardcoded graph (undirected, weighted). 0 = no direct link.
#
# Edges: A-B 7, A-C 9, A-F 14, B-C 10, B-D 15, C-D 11, C-F 2, D-E 6, E-F 9

INF = float("inf")
NODES = ["A", "B", "C", "D", "E", "F"]

GRAPH = [
    #  A   B   C   D   E   F
    [0,  7,  9,  0,  0, 14],   # A
    [7,  0, 10, 15,  0,  0],   # B
    [9, 10,  0, 11,  0,  2],   # C
    [0, 15, 11,  0,  6,  0],   # D
    [0,  0,  0,  6,  0,  9],   # E
    [14, 0,  2,  0,  9,  0],   # F
]
SOURCE = 0   # A


def dijkstra(graph, src):
    n = len(graph)
    dist = [INF] * n
    prev = [-1] * n
    visited = [False] * n
    dist[src] = 0

    for step in range(n):
        # pick the unvisited vertex with the smallest distance
        u = -1
        for v in range(n):
            if not visited[v] and (u == -1 or dist[v] < dist[u]):
                u = v
        visited[u] = True
        print("Step %d: pick %s (dist %s)" % (step + 1, NODES[u], dist[u]))

        # relax all neighbours of u
        for v in range(n):
            w = graph[u][v]
            if w > 0 and not visited[v] and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                prev[v] = u
                print("        update %s = %d via %s" % (NODES[v], dist[v], NODES[u]))
    return dist, prev


def path_to(prev, v):
    path = []
    while v != -1:
        path.append(NODES[v])
        v = prev[v]
    return " -> ".join(reversed(path))


print("Adjacency matrix:")
print("    " + "  ".join("%3s" % x for x in NODES))
for i, row in enumerate(GRAPH):
    print("%3s " % NODES[i] + "  ".join("%3d" % x for x in row))
print("\nSource vertex:", NODES[SOURCE], "\n")

dist, prev = dijkstra(GRAPH, SOURCE)

print("\nShortest paths from", NODES[SOURCE])
print("%-6s %-8s %s" % ("Node", "Cost", "Path"))
for v in range(len(NODES)):
    print("%-6s %-8s %s" % (NODES[v], dist[v], path_to(prev, v)))
