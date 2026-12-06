def dfs(graph, start):
    order = []
    seen = set()

    def visit(node):
        seen.add(node)
        order.append(node)
        for nb in graph[node]:
            if nb not in seen:
                visit(nb)

    visit(start)
    return order
