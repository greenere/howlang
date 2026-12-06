function ratio(a, b) {
  if (b === 0) throw new Error("division by zero");
  return a / b;
}

function safe_ratios(pairs) {
  return pairs.map(([a, b]) => {
    try {
      return ratio(a, b);
    } catch {
      return null;
    }
  });
}
