# Set 6 (a) - Distance Vector Routing (Bellman-Ford)
# Run:  python3 distance_vector.py
#
# Each router starts knowing only its direct neighbours. Every round it
# receives its neighbours' distance vectors and applies
#      D(x, y) = min over neighbours v { c(x, v) + D(v, y) }
# until no table changes (convergence).

INF = 999
NODES = ["A", "B", "C", "D", "E"]

# Hardcoded link-cost matrix (INF = no direct link)
COST = [
    #  A    B    C    D    E
    [0,   2, INF,   1, INF],   # A
    [2,   0,   3,   2, INF],   # B
    [INF, 3,   0,   3,   1],   # C
    [1,   2,   3,   0,   1],   # D
    [INF, INF, 1,   1,   0],   # E
]

n = len(NODES)

# dist[i][j] = cost from router i to j ; hop[i][j] = next hop
dist = [row[:] for row in COST]
hop = [[j if COST[i][j] != INF else -1 for j in range(n)] for i in range(n)]


def show_tables(title):
    print("=" * 40)
    print(title)
    print("=" * 40)
    for i in range(n):
        print("Routing table of router", NODES[i])
        print("  %-6s %-6s %s" % ("Dest", "Cost", "Next hop"))
        for j in range(n):
            c = "INF" if dist[i][j] >= INF else dist[i][j]
            h = "-" if hop[i][j] == -1 else NODES[hop[i][j]]
            print("  %-6s %-6s %s" % (NODES[j], c, h))
        print()


show_tables("INITIAL TABLES (only direct links known)")

iteration = 0
changed = True
while changed:
    changed = False
    iteration += 1
    old = [row[:] for row in dist]           # vectors exchanged this round
    for i in range(n):
        for v in range(n):                   # each neighbour v of i
            if v == i or COST[i][v] == INF:
                continue
            for j in range(n):
                new_cost = COST[i][v] + old[v][j]
                if new_cost < dist[i][j]:
                    print("Iter %d: %s->%s improved %s -> %d via %s"
                          % (iteration, NODES[i], NODES[j],
                             "INF" if dist[i][j] >= INF else dist[i][j],
                             new_cost, NODES[v]))
                    dist[i][j] = new_cost
                    hop[i][j] = v
                    changed = True
    if not changed:
        print("Iter %d: no changes" % iteration)

print("\nConverged after", iteration, "iterations\n")
show_tables("FINAL ROUTING TABLES (after convergence)")
