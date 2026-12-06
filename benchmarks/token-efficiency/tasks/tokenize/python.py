def tokenize(s):
    tokens = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == " ":
            i += 1
            continue
        j = i + 1
        if c.isdigit():
            while j < len(s) and s[j].isdigit():
                j += 1
        elif c.isalpha() or c == "_":
            while j < len(s) and (s[j].isalnum() or s[j] == "_"):
                j += 1
        tokens.append(s[i:j])
        i = j
    return tokens
