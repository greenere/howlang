function join_orders(users, orders) {
  const names = new Map(users.map((u) => [u.id, u.name]));
  return orders
    .filter((o) => names.has(o.user_id))
    .map((o) => ({ order: o.id, name: names.get(o.user_id), total: o.total }));
}
