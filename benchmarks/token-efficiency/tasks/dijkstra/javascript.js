function dijkstra(graph, source) {
  const dist = { [source]: 0 };
  const done = new Set();
  while (true) {
    let node = null;
    for (const n in dist)
      if (!done.has(n) && (node === null || dist[n] < dist[node])) node = n;
    if (node === null) return dist;
    done.add(node);
    for (const [nb, w] of graph[node]) {
      if (!(nb in dist) || dist[node] + w < dist[nb]) dist[nb] = dist[node] + w;
    }
  }
}
