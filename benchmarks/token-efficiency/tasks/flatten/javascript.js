function flatten(tree) {
  return tree.flatMap((x) => (Array.isArray(x) ? flatten(x) : [x]));
}
