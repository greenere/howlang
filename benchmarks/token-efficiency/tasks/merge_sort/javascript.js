function merge_sort(xs) {
  if (xs.length <= 1) return xs.slice();
  const mid = xs.length >> 1;
  const left = merge_sort(xs.slice(0, mid));
  const right = merge_sort(xs.slice(mid));
  const out = [];
  let i = 0;
  let j = 0;
  while (i < left.length && j < right.length)
    out.push(left[i] <= right[j] ? left[i++] : right[j++]);
  return out.concat(left.slice(i), right.slice(j));
}
