function group_by_initial(words) {
  const groups = {};
  for (const w of words) (groups[w[0]] ??= []).push(w);
  return groups;
}
