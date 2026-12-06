function set_path(obj, path, value) {
  let node = obj;
  for (const key of path.slice(0, -1)) node = node[key] ??= {};
  node[path[path.length - 1]] = value;
  return obj;
}
