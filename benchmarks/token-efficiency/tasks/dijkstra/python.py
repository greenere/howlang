import heapq


def dijkstra(graph, source):
    dist = {source: 0}
    heap = [(0, source)]
    while heap:
        d, node = heapq.heappop(heap)
        if d > dist[node]:
            continue
        for nb, w in graph[node]:
            if nb not in dist or d + w < dist[nb]:
                dist[nb] = d + w
                heapq.heappush(heap, (d + w, nb))
    return dist
