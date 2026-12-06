function project_fields(records, fields) {
  return records.map((r) =>
    Object.fromEntries(fields.filter((f) => f in r).map((f) => [f, r[f]])),
  );
}
