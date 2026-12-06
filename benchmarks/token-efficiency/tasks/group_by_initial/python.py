def group_by_initial(words):
    groups = {}
    for w in words:
        groups.setdefault(w[0], []).append(w)
    return groups
