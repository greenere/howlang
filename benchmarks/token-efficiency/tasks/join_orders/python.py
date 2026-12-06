def join_orders(users, orders):
    names = {u["id"]: u["name"] for u in users}
    return [
        {"order": o["id"], "name": names[o["user_id"]], "total": o["total"]}
        for o in orders
        if o["user_id"] in names
    ]
