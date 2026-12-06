function bfs(graph, start) {
  const order = [start];
  const seen = new Set(order);
  for (const node of order) {
    for (const nb of graph[node]) {
      if (!seen.has(nb)) {
        seen.add(nb);
        order.push(nb);
      }
    }
  }
  return order;
}
