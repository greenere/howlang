function first_duplicate(xs) {
  const seen = new Set();
  for (const x of xs) {
    if (seen.has(x)) return x;
    seen.add(x);
  }
  return null;
}
