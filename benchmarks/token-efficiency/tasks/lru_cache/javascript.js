class LRUCache {
  constructor(capacity) {
    this.capacity = capacity;
    this.data = new Map();
  }

  get(key) {
    if (!this.data.has(key)) return null;
    const value = this.data.get(key);
    this.data.delete(key);
    this.data.set(key, value);
    return value;
  }

  put(key, value) {
    this.data.delete(key);
    this.data.set(key, value);
    if (this.data.size > this.capacity)
      this.data.delete(this.data.keys().next().value);
  }
}

function lru_run(capacity, ops) {
  const cache = new LRUCache(capacity);
  const out = [];
  for (const [op, key, value] of ops) {
    if (op === "put") cache.put(key, value);
    else out.push(cache.get(key));
  }
  return out;
}
