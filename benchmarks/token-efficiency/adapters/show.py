"""Canonical value printer shared by the Python driver and the verifier.

Not part of any measured solution. Every language adapter must render the
same value to the same string:
  null | true | false | integers without a decimal point |
  non-integers rounded half-up to 6 decimals, trailing zeros stripped |
  "strings" (unescaped; fixtures never contain quotes) | [a,b] | {"k":v}
  with map keys sorted by their string form.
"""
import json
import math


def __show_num(x):
    if x == math.floor(x):
        return str(int(x))
    n = math.floor(abs(x) * 1000000 + 0.5)
    ip = n // 1000000
    fp = n - ip * 1000000
    sign = "-" if x < 0 and n > 0 else ""
    if fp == 0:
        return sign + str(ip)
    return sign + str(ip) + "." + str(fp).zfill(6).rstrip("0")


def __show(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return __show_num(v)
    if isinstance(v, str):
        return '"' + v + '"'
    if isinstance(v, (list, tuple)):
        return "[" + ",".join(__show(x) for x in v) + "]"
    if isinstance(v, dict):
        items = sorted((__key(k), val) for k, val in v.items())
        return "{" + ",".join('"' + k + '":' + __show(val) for k, val in items) + "}"
    return "<" + type(v).__name__ + ">"


def __key(k):
    return k if isinstance(k, str) else __show_num(k)


show = __show
