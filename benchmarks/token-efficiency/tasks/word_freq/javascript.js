function word_freq(text) {
  const counts = {};
  for (const w of text.split(" ")) if (w) counts[w] = (counts[w] || 0) + 1;
  return counts;
}
