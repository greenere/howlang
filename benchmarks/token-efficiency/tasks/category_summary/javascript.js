function category_summary(rows) {
  const out = {};
  for (const r of rows) {
    const s = (out[r.category] ??= { count: 0, total: 0 });
    s.count++;
    s.total += r.amount;
  }
  return out;
}
