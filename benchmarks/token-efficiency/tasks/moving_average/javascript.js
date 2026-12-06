function moving_average(xs, k) {
  const out = [];
  let total = 0;
  xs.forEach((x, i) => {
    total += x;
    if (i >= k) total -= xs[i - k];
    if (i >= k - 1) out.push(total / k);
  });
  return out;
}
