def category_summary(rows):
    out = {}
    for r in rows:
        s = out.setdefault(r["category"], {"count": 0, "total": 0})
        s["count"] += 1
        s["total"] += r["amount"]
    return out
