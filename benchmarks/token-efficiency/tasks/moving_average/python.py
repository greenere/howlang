def moving_average(xs, k):
    out = []
    total = 0
    for i, x in enumerate(xs):
        total += x
        if i >= k:
            total -= xs[i - k]
        if i >= k - 1:
            out.append(total / k)
    return out
