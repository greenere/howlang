def bfs(graph, start):
    order = [start]
    seen = {start}
    for node in order:
        for nb in graph[node]:
            if nb not in seen:
                seen.add(nb)
                order.append(nb)
    return order
