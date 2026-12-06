def type_name(v):
    if isinstance(v, bool):
        return "boolean"
    if isinstance(v, (int, float)):
        return "number"
    if isinstance(v, str):
        return "string"
    return "other"


def validate_config(config, schema):
    errors = []
    for field, rule in schema.items():
        if field not in config:
            if rule["required"]:
                errors.append(f"missing:{field}")
        elif type_name(config[field]) != rule["type"]:
            errors.append(f"type:{field}")
        elif "min" in rule and config[field] < rule["min"]:
            errors.append(f"min:{field}")
    errors += [f"unknown:{k}" for k in config if k not in schema]
    return errors
