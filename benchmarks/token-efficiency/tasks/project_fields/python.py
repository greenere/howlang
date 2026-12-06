def project_fields(records, fields):
    return [{f: r[f] for f in fields if f in r} for r in records]
