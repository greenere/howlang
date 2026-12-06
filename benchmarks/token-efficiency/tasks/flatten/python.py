def flatten(tree):
    out = []
    for x in tree:
        if isinstance(x, list):
            out.extend(flatten(x))
        else:
            out.append(x)
    return out
