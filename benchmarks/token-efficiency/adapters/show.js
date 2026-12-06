// Canonical value printer for the JavaScript driver. Not measured.
// Must agree exactly with adapters/show.py.
function __showNum(x) {
  if (Number.isInteger(x)) return String(x === 0 ? 0 : x);
  const n = Math.floor(Math.abs(x) * 1000000 + 0.5);
  const ip = Math.floor(n / 1000000);
  const fp = n - ip * 1000000;
  const sign = x < 0 && n > 0 ? "-" : "";
  if (fp === 0) return sign + String(ip);
  return sign + String(ip) + "." + String(fp).padStart(6, "0").replace(/0+$/, "");
}

function __show(v) {
  if (v === null || v === undefined) return "null";
  if (typeof v === "boolean") return v ? "true" : "false";
  if (typeof v === "number") return __showNum(v);
  if (typeof v === "string") return '"' + v + '"';
  if (Array.isArray(v)) return "[" + v.map(__show).join(",") + "]";
  const entries = v instanceof Map ? Array.from(v.entries()) : Object.entries(v);
  const items = entries.map(([k, val]) => [typeof k === "number" ? __showNum(k) : String(k), val]);
  items.sort((a, b) => (a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0));
  return "{" + items.map(([k, val]) => '"' + k + '":' + __show(val)).join(",") + "}";
}
