function validate_config(config, schema) {
  const errors = [];
  for (const [field, rule] of Object.entries(schema)) {
    if (!(field in config)) {
      if (rule.required) errors.push(`missing:${field}`);
    } else if (typeof config[field] !== rule.type) {
      errors.push(`type:${field}`);
    } else if (rule.min !== undefined && config[field] < rule.min) {
      errors.push(`min:${field}`);
    }
  }
  for (const key of Object.keys(config))
    if (!(key in schema)) errors.push(`unknown:${key}`);
  return errors;
}
