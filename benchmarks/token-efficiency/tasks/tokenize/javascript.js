function tokenize(s) {
  const tokens = [];
  let i = 0;
  while (i < s.length) {
    const c = s[i];
    if (c === " ") {
      i++;
      continue;
    }
    let j = i + 1;
    if (/\d/.test(c)) {
      while (j < s.length && /\d/.test(s[j])) j++;
    } else if (/\w/.test(c)) {
      while (j < s.length && /\w/.test(s[j])) j++;
    }
    tokens.push(s.slice(i, j));
    i = j;
  }
  return tokens;
}
