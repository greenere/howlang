function dfs(graph, start) {
  const order = [];
  const seen = new Set();
  const visit = (node) => {
    seen.add(node);
    order.push(node);
    for (const nb of graph[node]) if (!seen.has(nb)) visit(nb);
  };
  visit(start);
  return order;
}
