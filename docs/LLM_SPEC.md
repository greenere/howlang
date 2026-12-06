# Howlang: compact spec for writing code

Howlang is dynamically typed. A program is a `.how` file run top to bottom with
`howlang file.how`. There are no `if`, `else`, `for`, `while`, `return`,
`function` or `class` keywords.

## Basics

- `#` starts a comment. A newline ends a statement; `,` separates statements on one line.
- Numbers are doubles: `42`, `3.5`. There are no `1e5` literals; use `pow(10, 5)`.
- `"..."` interpolates `{expr}`: `"n={n + 1}"`. `'...'` is raw, so write a literal brace as `'{'`.
- Other literals: `true`, `false`, `none`.
- `var x = e` declares a name in the current scope. `x = e` and `x += e` (also `-=`, `*=`, `/=`, `%=`) update the nearest existing `x`. Assigning a name that was never declared is an error. Functions can read and update outer variables.

## Functions are branch lists

`(a, b){ ... }` is a function value. Call it as `f(1, 2)` or `f(b=2, a=1)`.
Its body is a list of branches, run in order:

| Branch | Meaning |
|---|---|
| `:: e` | return `e` |
| `c :: e` | if `c`, return `e` |
| `c: s` | if `c`, run statement `s`; every matching `c:` fires |
| `c: { s1, s2 }` | if `c`, run several statements |
| `!! e`, `c !! e` | throw `e` (if `c`) |
| `var x = e`, any statement | always run |

Falling off the end returns `none`. `::` chains are if/else-if. For an
if/else expression, call a function in place:

```how
var sign = (n){
    n > 0 :: "pos"
    n < 0 :: "neg"
    :: "zero"
}
var x = 12
var size = (){ x > 10 :: "big", :: "small" }()
var fact = (n){ n <= 1 :: 1, :: n * fact(n - 1) }
print(sign(-3), size, fact(5))  # → neg big 120
```

## Loops

A loop is a function value; `()` at the end runs it.

- `(i = a:b){ ... }()`: `i` runs from `a` to `b - 1`.
- `(x in xs){ ... }()`: the items of a list, the characters of a string, or the keys of a map.
- `(i, x in xs){ ... }()`: index and item; on a map, key and value.
- `(:){ ... }()`: repeats until `::` or `break`.
- `break` and `continue` are statements, usually as `c: break`.
- `:: e` inside a loop ends **the loop**, and the loop's call returns `e`. It does not return from the enclosing function, so write `:: (x in xs){ ... }()` to return it. A loop that finishes returns `none`.
- `^` before `{` runs iterations in parallel and returns the list of their `::` values in order: `(x in xs)^{ :: f(x) }()`. A parallel body may not assign outer variables or `break`.

```how
var total = 0
(x in {1, 2, 3}){ total += x }()
var ages = {ann: 31, bob: 27}
(name, age in ages){ print("{name} {age}") }()  # → ann 31
                                                   # → bob 27
var first_even = (xs){
    :: (i, x in xs){ x % 2 == 0 :: i }()
}
print(total, first_even({3, 5, 6}), first_even({1}))  # → 6 2 none
```

## Collections

- List: `{1, 2, 3}`; one item: `{x}`; empty: `list()`.
- Map: `{name: "a", (k): v, 1: "one"}`. A bare key is a string, and `(expr)` computes a key. **`{}` is an empty map, never a list.**
- Read by calling: `xs(0)`, `xs(-1)`, `m("k")`, `m(k)`; use `m.k` for a fixed key. A missing key gives `none` through `m(k)` and an error through `m.k`. A list index out of range is an error.
- Write: `xs(i) = v`, `m(k) = v`, `m.k = v`, `m(k) += 1`.
- Slice: `xs(a:b)`, `xs(a:)`, `xs(:b)`. Negative indexes count from the end, and bounds are clamped. Strings slice and index the same way.
- `xs + ys` makes a new list. `push(xs, v)` appends in place.
- `==` compares lists and maps by contents. Maps keep insertion order.
- Strings are bytes: `s(i)` is a one-byte string, and `len` counts bytes. `+` converts a non-string operand to a string.

```how
var counts = {}
(w in split("a b a")){
    counts(w) == none: counts(w) = 0
    counts(w) += 1
}()
var s = "hello"
print(counts, counts.a, s(-1), s(1:3), {1, 2} + {3})  # → {a: 2, b: 1} 2 o el [1, 2, 3]
```

## Classes

`[params]{ field: e, method: (args){ ... } }` defines a class, and `C[args]`
makes an instance. Methods read and assign fields by their bare names. Field
values are evaluated separately for each instance.

```how
var Point = [x, y]{
    x: x,
    y: y,
    move: (dx){ x += dx },
    norm: (){ :: sqrt(x * x + y * y) }
}
var p = Point[0, 4]
p.move(3)
print(p.x, p.norm())  # → 3 5
```

## Errors

- `!! e` throws any value.
- `expr catch (e){ ... }` yields `expr`. If `expr` throws, it yields the handler's result instead. `catch` has the lowest precedence, so parenthesize it inside a larger expression.
- Runtime errors (division by zero, a bad index, wrong types, builtin misuse) are catchable, and `e` is the message string.
- An uncaught error prints a message and exits with status 1.

```how
var safe_div = (a, b){
    b == 0 !! "zero"
    :: a / b
}
var r = safe_div(1, 0) catch (e){ :: "caught " + e }
var q = {1, 2}(9) catch (e){ :: e }
print(r)  # → caught zero
print(q)  # → list index 9 out of range (length 2)
```

## Operators

- `+ - * / %`. `/` and `%` by 0 throw. `%` keeps the left operand's sign, so `-7 % 3` is `-1`.
- `== != < > <= >=` compare numbers or strings.
- `and`, `or` and `not` short-circuit and return an operand.
- Precedence is as in Python.
- Falsy values are `none`, `false`, `0` and `""`. Empty lists and maps are truthy.

## Builtins

| Builtins | Notes |
|---|---|
| `print(a, b, end="")` | Prints with a space between values |
| `str`, `num`, `bool`, `len` | Conversions and length |
| `type(v)` | One of `number`, `string`, `bool`, `none`, `list`, `map`, `function`, `class`, `instance` |
| `range(n)`, `range(a, b, step)` | Lists of numbers |
| `push(xs, v)`, `pop(xs)` | Change a list in place |
| `keys(m)`, `values(m)`, `has_key(m, k)`, `del_key(m, k)` | Map helpers |
| `map(xs, f)`, `filter(xs, f)` | New list; `filter` on a map tests values |
| `reduce(xs, init, f)` | Folds with `f(acc, x)` |
| `sort(xs, key, reverse=true)` | New stable ascending list. A key may return a list, giving multi-field order. Sorting a map sorts its keys |
| `split(s)`, `split(s, sep)`, `join(xs, sep)` | No `sep` splits on whitespace |
| `sum`, `max`, `min` | Take a list, or several arguments for `max` and `min` |
| `abs floor ceil sqrt pow exp log sin cos pi` | Math |
| `chr`, `ord` | Character codes |
| `read(path)`, `write(path, v)`, `ask(prompt)`, `args()`, `time()` | I/O |

`str` and `print` show whole numbers without `.0`, lists as `[1, a]`, and maps
as `{k: v}`. Strings inside collections are not quoted.

## Common mistakes

1. `{}` is a map. Start an empty list with `list()`.
2. A loop without the trailing `()` never runs.
3. `::` inside a loop leaves the loop, not the function.
4. `c: v` runs `v` and keeps going; `c :: v` returns `v`.
5. `"{"` starts interpolation; write `'{'`.
