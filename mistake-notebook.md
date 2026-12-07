# CS1302A Mock Exam 错题本

> 共 7 套 Mock Exam，按套记录错题。每道题的错因分析与参考答案均默认折叠，复习时可先看题目独立手写，再点击展开核对。

## 进度总览

| 序号 | 试卷名称 | 完成日期 | 得分 | 用时 | 错题数 | 错题清单 |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | Mock Exam (25B) | 2026-11-27 | 95.20 / 100.00 | 1h 26m | 1 | Q9 `is_equivalence_relation` |
| 2 | Mock Exam (25A) | 2026-11-29 | 77.10 / 100.00 | 1h 15m | 3 | Q9 `minimal_subsets`, Q11 `flatten`, Q12 `cumulate` |
| 3 | Mock Exam (24A) | 2026-12-03 | 21.00 / 35.00 (Q8–Q12) | 46m | 2 | Q10 `encode`, Q12 `to_generator` *(skipped Q1–Q7)* |
| 4 | Mock Exam (23A) | 2026-12-04 | 33.00 / 49.00 (Q3, Q7, Q9–Q12) | 1h 1m | 2 | Q10 `count_2_grams`, Q11 `equal_upto_reordering` *(skipped Q1–Q2, Q4–Q6, Q8)* |
| 5 | Mock Exam (22A) | 2026-12-07 | Done (Q7, Q9–Q12) | — | 1 | Q12 `list_outputs` *(skipped Q1–Q6, Q8)* |
| 6 | Mock 6（待完成） | — | — | — | — | — |
| 7 | Mock Exam (20A) | 2026-12-07 | — | — | 1 | Q14 `catalan` |

---

## Mock 1：Mock Exam (25B)

- **得分**：95.20 / 100.00（用时 1 hour 26 mins）
- **原卷复盘页**：[Attempt review](https://dive.cs.cityu.edu.hk/cs1302a-eq/mod/quiz/review.php?attempt=20914&cmid=218)

### 错题 1：Q9 `is_equivalence_relation`（得分：4.80 / 8.00，Partially correct）

#### 题目描述
A relation $R$ on a base set $S$ is simply a collection of pairs $(a, b)$, where both $a$ and $b$ are elements of $S$. The relation $R$ is considered an **equivalence relation** if it satisfies the following rules:

- **Reflexivity**: For every element $a \in S$, the self-pair $(a, a)$ must exist in $R$.
- **Symmetry**: If $(a, b) \in R$, then $(b, a) \in R$.
- **Transitivity**: If $(a, b) \in R$ and $(b, c) \in R$, then $(a, c) \in R$.

Write a function `is_equivalence_relation(S, R)` that takes a base set `S` of integers and a relation `R` as a set of tuples representing the pairs in $R$. Return `True` if $R$ is a valid equivalence relation on $S$, and `False` otherwise.

> **Hint**: Check whether the elements inside the tuples of $R$ are in the base set $S$ first.

**Example tests**:
```python
print(is_equivalence_relation({1, 2}, {(1, 1), (2, 2), (1, 2), (2, 1)}))     # True
print(is_equivalence_relation({1, 2, 3}, {(1, 1), (2, 2), (1, 2), (2, 1)}))  # False
print(is_equivalence_relation(set(), set()))                                 # True
```

<details>
<summary>▸ 展开：我的原代码 & 错因分析</summary>

**原代码（failed hidden tests）**：
```python
def is_equivalence_relation(s, R):
    for tup in R:
        if tup[0] not in s or tup[1] not in s:
            return False
    for element in s:
        if (element,element) not in R: return False
    for tup in R:
        if (tup[1],tup[0]) not in R: return False

    transit_check = set()
    for element in s:
        for tup in R:
            if element in tup:
                if tup[0] == tup[1]: continue
                elif tup[0] == element: transit_check.add(tup[1])
                elif tup[1] == element: transit_check.add(tup[0])
    transit_check = list(transit_check)
    for i in range(len(transit_check)):
        j = 0
        while j < len(transit_check):
            if (transit_check[i], transit_check[j]) not in R: return False
            j += 1

    return True
```

**错因分析**：
- domain check、reflexivity、symmetry 都写对了；问题出在 **transitivity** 的判断。
- 原代码把所有出现在 non-reflexive pairs 里的 elements 都放进了同一个全局 `set`（`transit_check`），并要求里面任意两个 elements 之间都必须在 `R` 中——这相当于要求所有非孤立 elements 必须属于同一个 **equivalence class**。
- **Counterexample**：当存在两个独立的 equivalence classes $\{1, 2\}$ 和 $\{3, 4\}$ 时：
  ```python
  S = {1, 2, 3, 4}
  R = {(1, 1), (2, 2), (3, 3), (4, 4), (1, 2), (2, 1), (3, 4), (4, 3)}
  ```
  这是一个合法的 equivalence relation（应返回 `True`），但原代码会把 `1, 2, 3, 4` 全部加进 `transit_check`，检查 `(1, 3) in R` 失败而误判为 `False`。
- **Takeaway**：验证数学性质时直接按 definition 写，不要凭直觉改写成不等价的全局条件。

</details>

<details>
<summary>▸ 展开：答案（按原思路修改的清晰版）</summary>

```python
def is_equivalence_relation(s, R):
    # 1. Domain check: all elements in pairs of R must be in s
    for a, b in R:
        if a not in s or b not in s:
            return False

    # 2. Reflexivity: (a, a) in R for every a in s
    for a in s:
        if (a, a) not in R:
            return False

    # 3. Symmetry: if (a, b) in R, then (b, a) in R
    for a, b in R:
        if (b, a) not in R:
            return False

    # 4. Transitivity: if (a, b) in R and (c, d) in R with b == c, then (a, d) in R
    for a, b in R:
        for c, d in R:
            if b == c and (a, d) not in R:
                return False

    return True
```

**Test cases（含原代码失败的 counterexample）**：
```python
# Two separate equivalence classes {1, 2} and {3, 4} -> True
assert is_equivalence_relation(
    {1, 2, 3, 4},
    {(1, 1), (2, 2), (3, 3), (4, 4), (1, 2), (2, 1), (3, 4), (4, 3)}
) == True

# Missing transitive pairs (1, 3) and (3, 1) -> False
assert is_equivalence_relation(
    {1, 2, 3},
    {(1, 1), (2, 2), (3, 3), (1, 2), (2, 1), (2, 3), (3, 2)}
) == False
```

</details>

<details>
<summary>▸ 展开：答案（老师官方解答）</summary>

```python
def is_equivalence_relation(S, R):
    return (
        all(a in S and b in S for a, b in R)
        and all((a, a) in R for a in S)
        and all((b, a) in R for a, b in R)
        and all((a, d) in R for a, b in R for c, d in R if b == c)
    )
```

</details>

<details>
<summary>▸ 附注：本套做对但值得记住的 3 个点（Q4 / Q10 / Q12）</summary>

1. **Q4 `is_alkane`**：用 integer multiplication `C >= 1 and H == 2 * C + 2` 替代 float division `C == (H - 2) / 2`，避免 floating-point precision 问题。
2. **Q10 `bbs`**：在 `while True` 里先 `yield x` 再更新 `x = (x ** 2) % M`，省掉循环外多余的一次 `yield`，并清理未使用的 dead variable `pre = x0`。
3. **Q12 `unique_result`**：
   - 看到 `import functools` 提示时，给 wrapper 加上 `@functools.wraps(f)` 保留原函数的 metadata（如 `__name__`、`__doc__`）；
   - 当 elements 是 hashable 且需要保留 insertion order 去重时，用 `list(dict.fromkeys(result))`（$O(n)$）替代 list membership check `if x not in unique_res`（$O(n^2)$）。

</details>


---

## Mock 2：Mock Exam (25A)

- **得分**：77.10 / 100.00（用时 1 hour 15 mins）
- **原卷复盘页**：[Attempt review](https://dive.cs.cityu.edu.hk/cs1302a-eq/mod/quiz/review.php?attempt=20952&cmid=111)

### 错题 1：Q9 `minimal_subsets`（得分：0.00 / 8.00，Incorrect）

#### 题目描述
Define a function `minimal_subsets` that:
- takes as an input parameter an iterable called `sets` whose elements are sets of type `set` consisting of immutable items; and
- returns a `set` whose elements are the minimal sets in `sets` but converted to `frozenset` to make them hashable.

A set is minimal if no other set is strictly contained by it. E.g., `minimal_subsets([{1, 2}, {2, 3}, {1, 2, 3}])` should return `{frozenset({2, 3}), frozenset({1, 2})}`. In particular, `{1, 2}` is minimal because:
```python
(not {1, 2} > {2, 3}) and (not {1, 2} > {1, 2, 3})
```

> **Hint**: `(not {1, 2} > {2, 3})` is not the same as `{1, 2} <= {2, 3}`.

**Example tests**:
```python
print(minimal_subsets([{1, 2}, {2, 3}, {1, 2, 3}]))  # {frozenset({2, 3}), frozenset({1, 2})}
print(minimal_subsets([{1}, {1, 2}, {1, 2, 3}]))     # {frozenset({1})}
print(minimal_subsets([{1, 2}, {3}, {1, 2, 3}]))     # {frozenset({3}), frozenset({1, 2})}
```

<details>
<summary>▸ 展开：我的原代码 & 错因分析</summary>

**原代码（unfinished / logic error）**：
```python
def minimal_subsets(sets):
    res = set()
    for ziji in sets:
        check = True
        for a in sets:
            state = True
            for b in sets:
                if sub(a,b):###
                    pass
            if state == True:
                res.add(frozenset(a))
    return res

# check if a is fully contained in b
def sub(a, b):
    if a is b: return False
    state = True
    for i in a:
        if i not in b:
            state = False
    return state
```

**错因分析**：
1. **多余外层 loop**：最外层 `for ziji in sets:` 和 `check = True` 完全无用，白白套成了 3-level nested loop。
2. **包含方向搞反 + 未写完**：`if sub(a, b): pass` 没有把 `state` 改成 `False`，导致所有元素全被加进了 `res`。而且 minimal 的定义是“没有别的 `b` 被 `a` strictly contained（即 `a > b`）”，不是判断 `a` 被 `b` 包含。
3. **手写 `sub(a, b)` 踩坑**：
   - 用了 `a is b`（identity check）而不是 `a == b`，遇到内容相同但不同 object 的重复 `set`（如 `[{1, 2}, {1, 2}]`）会误判；
   - `sub(a, b)` 检查的是 subset（`<=`），不是 strict subset（`<`）。实际上 Python `set` 原生支持 `>`（strict superset）和 `<`（strict subset），不需要手写 helper。

</details>

<details>
<summary>▸ 展开：答案（按原思路修改的清晰版）</summary>

```python
def minimal_subsets(sets):
    res = set()
    for a in sets:
        is_minimal = True
        for b in sets:
            if a > b:  # b is strictly contained in a -> a is not minimal
                is_minimal = False
                break
        if is_minimal:
            res.add(frozenset(a))
    return res
```

**Test cases**:
```python
assert minimal_subsets([{1, 2}, {2, 3}, {1, 2, 3}]) == {frozenset({1, 2}), frozenset({2, 3})}
assert minimal_subsets([{1}, {1, 2}, {1, 2, 3}]) == {frozenset({1})}
assert minimal_subsets([{1, 2}, {1, 2}, {1, 2, 3}]) == {frozenset({1, 2})}  # duplicate sets
```

</details>

---

### 错题 2：Q11 `flatten`（得分：0.00 / 7.00，Incorrect）

#### 题目描述
Write a function `flatten` that:
- takes a possibly nested `dict`, and
- returns a flattened `dict` by concatenating the keys at different levels into a string separated by `"."`.

**Example tests**:
```python
nested_dict = {
    'a': 1,
    'b': {
        'x': 2,
        'y': {'p': 3, 'q': 4}
    },
    'c': {
        'd': 5,
        'e': {'f': 6}
    }
}

print(flatten(nested_dict))
# {'a': 1, 'b.x': 2, 'b.y.p': 3, 'b.y.q': 4, 'c.d': 5, 'c.e.f': 6}
```

<details>
<summary>▸ 展开：卡壳原因 & 解题思路</summary>

- **原提交**：`#i dont know how to do it`（未作答）。
- **思路 1（`while` loop，0 recursion，最直觉）**：
  - 只要 `output` 里还有 value 是 `dict`，就遍历一次把所有 `dict` 拆开一层（把 key 拼成 `f"{k}.{sub_k}"`），重复直到里面不再有 `dict`。
- **思路 2（recursion on nested `dict`）**：
  - 遍历当前 `dict` 的每个 `(k, v)`：
    - 如果 `isinstance(v, dict)` 为 `True`（recursive case）：先调用 `flatten(v)` 得到已经打平的子 `dict`，再把里面每个 `sub_k` 前面拼上 `f"{k}.{sub_k}"` 放进 `output`；
    - 否则（base case / leaf value）：直接 `output[k] = v`。

</details>

<details>
<summary>▸ 展开：答案 1（while loop 版，0 recursion）</summary>

```python
def flatten(d):
    output = d.copy()
    while any(isinstance(v, dict) for v in output.values()):
        new_output = {}
        for k, v in output.items():
            if isinstance(v, dict):
                for sub_k, sub_v in v.items():
                    new_output[f"{k}.{sub_k}"] = sub_v
            else:
                new_output[k] = v
        output = new_output
    return output
```

</details>

<details>
<summary>▸ 展开：答案 2（recursion 清晰版）</summary>

```python
def flatten(d):
    output = {}
    for k, v in d.items():
        if isinstance(v, dict):
            for sub_k, sub_v in flatten(v).items():
                output[f"{k}.{sub_k}"] = sub_v
        else:
            output[k] = v
    return output
```

**Test cases**:
```python
nested_dict = {
    'a': 1,
    'b': {'x': 2, 'y': {'p': 3, 'q': 4}},
    'c': {'d': 5, 'e': {'f': 6}}
}
assert flatten(nested_dict) == {
    'a': 1, 'b.x': 2, 'b.y.p': 3, 'b.y.q': 4, 'c.d': 5, 'c.e.f': 6
}
assert flatten({}) == {}
```

</details>

---

### 错题 3：Q12 `cumulate`（得分：0.00 / 7.00，Incorrect）

#### 题目描述
Define a decorator `cumulate` that:
- takes a function that returns a generator object, and
- returns a decorated function that returns a decorated generator object that generates the following one-by-one:
  `[g0], [g1, g0], [g2, g1, g0], ...`
  if the call to the original function with the same arguments returns a generator object that generates `g0, g1, g2, ...`.

In other words, the decorated version of the generator cumulates the elements generated by the original version in reverse order of generation.

**Example tests**:
```python
@cumulate
def f(n):
    for i in range(n):
        yield i

g = f(3)
print(next(g))  # [0]
print(next(g))  # [1, 0]
print(next(g))  # [2, 1, 0]
```

<details>
<summary>▸ 展开：卡壳原因 & 关键注意点</summary>

- **原提交**：`#i am too tired for it`（体能/时间分配原因跳过）。
- **核心思路**：把已经掌握的 `decorator` + `generator` 拼在一起即可：
  - 外层是标准 decorator：`def cumulate(f): def wrapper(*args, **kwargs): ... return wrapper`；
  - 内层 `wrapper` 里 iterate `f(*args, **kwargs)` 并 `yield` 累积结果，这样 `wrapper` 本身就是一个 generator function。
- **关键 pitfall（mutable `list` aliasing）**：
  - 如果写 `output.insert(0, item); yield output`（没有 copy），调用 `list(f(3))` 时所有已 yield 的 list 都指向同一个 mutable `list` object，最终会全变成 `[[2, 1, 0], [2, 1, 0], [2, 1, 0]]`。
  - 解决办法：每次创建新 `list`（`output = [item] + output; yield output`），或者 `output.insert(0, item); yield output.copy()`。

</details>

<details>
<summary>▸ 展开：答案（清晰版）</summary>

```python
import functools

def cumulate(f):
    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        output = []
        for item in f(*args, **kwargs):
            output = [item] + output
            yield output
    return wrapper
```

**Test cases**:
```python
@cumulate
def f(n):
    for i in range(n):
        yield i

assert list(f(3)) == [[0], [1, 0], [2, 1, 0]]
```

</details>

<details>
<summary>▸ 附注：本套做对但值得记住的 3 个点（Q4 / Q7 / Q10）</summary>

1. **Q4 `linear_classifier`**：和 Mock 1 Q5 同题型，用 `sum(wi * xi for wi, xi in zip(w, x))` + `int(... >= 0)` 可替代手写 index loop。
2. **Q7 `rotation`**：
   - 用 string slicing `s[k:] + s[:k]` 一行替代两段 `for` loop + `state` flag；
   - optional parameter 默认值用 `k=None` + `len(s) // 2`（不要用 `k=-1` 和 float division `len(s) / 2`）；
   - 原代码在 `s == ""` 时 `s[0]` 会报 `IndexError`，slicing 则天然安全。
3. **Q10 `pprint_file_size`**：
   - 原代码 `log(bytes, 2)` 在 `bytes == 0` 时会报 `ValueError: math domain error`，且极大整数有 floating-point precision 隐患，参数名 `bytes` 也 shadow 了 built-in type；
   - 用 `while size >= 1024 and idx < len(units) - 1: size //= 1024; idx += 1` 既精简又完全精确。

</details>


---

## Mock 3：Mock Exam (24A)

- **得分**：21.00 / 35.00（仅做 Q8–Q12，主动 skip Q1–Q7；用时 45 mins 55 secs）
- **原卷复盘页**：[Attempt review](https://dive.cs.cityu.edu.hk/cs1302a-eq/mod/quiz/review.php?attempt=21121&cmid=112)

### 错题 1：Q10 `encode`（得分：0.00 / 7.00，未作答）

#### 题目描述
For any non-empty string `s`, we always have:
```python
s == p * i + p[:j]
```
for some string `p`, positive integer `i`, and a valid index `j`. Your task is to write a function `encode(s)` that returns `p, i, j` for the shortest possible `p`.

> **Help**: Consider using `divmod`.

**Example tests**:
```python
print(encode('aaaa'))    # ('a', 4, 0)
print(encode('01010'))   # ('01', 2, 1)
print(encode('abcdef'))  # ('abcdef', 1, 0)
```

<details>
<summary>▸ 展开：卡壳原因 & 解题思路</summary>

- **原提交**：未作答。
- **核心思路（enumerate prefix length `k`）**：
  - `p` 既然能重复拼出 `s`，那么 `p` 必然是 `s` 的一个 **prefix**：`p = s[:k]`（`k` 从 `1` 到 `len(s)`）。
  - 一旦 `k = len(p)` 固定，`i` 和 `j` 就唯一确定：`i = len(s) // k`，`j = len(s) % k`，合在一起就是 `i, j = divmod(len(s), k)`。
  - 因为题目要求 **shortest possible `p`**，只需按 `k = 1, 2, ..., len(s)` 从小到大试，第一个满足 `s == p * i + p[:j]` 的直接 `return p, i, j`。

</details>

<details>
<summary>▸ 展开：答案（清晰版）</summary>

```python
def encode(s):
    for k in range(1, len(s) + 1):
        p = s[:k]
        i, j = divmod(len(s), k)
        if s == p * i + p[:j]:
            return p, i, j
```

**Test cases**:
```python
assert encode('aaaa') == ('a', 4, 0)
assert encode('01010') == ('01', 2, 1)
assert encode('abcdef') == ('abcdef', 1, 0)
assert encode('ababab') == ('ab', 3, 0)
```

</details>

---

### 错题 2：Q12 `to_generator`（得分：0.00 / 7.00，Incorrect）

#### 题目描述
Implement a decorator `to_generator(f)` that converts a function `f` into a generator by returning a function `wrapper` that behaves as follows: When `wrapper(*args, **kwargs)` is called, it should return a generator object that yields the return values of all possibly recursive calls to `f`, one by one, in the order they are returned during the execution of `f(*args, **kwargs)`.

**Example tests**:
```python
@to_generator
def factorial(n):
    return n * factorial(n - 1) if n > 1 else 1

print([i for i in factorial(1)])  # [1]
print([i for i in factorial(3)])  # [1, 2, 6]  (注：原题官方答案未清空 output 导致示例印成了 [1, 1, 2, 6])
```

<details>
<summary>▸ 展开：我的原代码 & 错因分析</summary>

**原代码（TypeError）**：
```python
import functools

def to_generator(f):
    depth = 0
    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        nonlocal depth
        depth += 1
        val = f(*args, **kwargs)
        depth -= 1
        if depth == 0:
            yield val
    return wrapper
```

**错因分析**：
1. **核心机制坑（`yield` 使整个 `wrapper` 变成 generator function）**：
   - 在 Python 里，**只要函数体里出现 `yield`（哪怕在 `if depth == 0:` 里没执行到），整个函数就会被编译成 generator function**。
   - 因此内层 recursive call `factorial(n - 1)` 也会返回 `generator` object，而不是 `int`，导致 `n * factorial(n - 1)` 直接报 `TypeError: unsupported operand type(s) for *: 'int' and 'generator'`！
2. **正确解法**：
   - **不要在 `wrapper` 里直接写 `yield`**；
   - 用一个外层 `output = []` 收集每次 `f(*args, **kwargs)` 返回的 `val`；
   - 内层 call（`depth > 0`）直接 `return val`（保证 recursion 正常计算）；
   - 最外层 call（`depth == 0`）把收集好的结果做成 **generator expression** 返回：`res = output.copy(); output.clear(); return (x for x in res)`。
3. **关于原卷示例 `[1, 1, 2, 6]` 的特别说明**：
   - `factorial(3)` 实际上只发生 3 次 call（`n=1 -> 1`, `n=2 -> 2`, `n=3 -> 6`），正确结果应为 `[1, 2, 6]`；
   - 24A 老师官方解答把 `output = []` 放在外层 closure 却忘了在顶层 call 结束时清空，导致前面 `factorial(1)` 残留的 `[1]` 混进了后一次 `factorial(3)` 才印出 `[1, 1, 2, 6]`。正式写代码时一定要清空 `output`，避免 state leak。

</details>

<details>
<summary>▸ 展开：答案（按原思路修改的清晰版）</summary>

```python
import functools


def to_generator(f):
    depth = 0
    output = []

    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        nonlocal depth
        depth += 1
        val = f(*args, **kwargs)
        output.append(val)
        depth -= 1
        if depth > 0:
            return val
        res = output.copy()
        output.clear()
        return (x for x in res)

    return wrapper
```

**Test cases**:
```python
@to_generator
def factorial(n):
    return n * factorial(n - 1) if n > 1 else 1

assert list(factorial(1)) == [1]
assert list(factorial(3)) == [1, 2, 6]
g = factorial(3)
assert [next(g), next(g), next(g)] == [1, 2, 6]
```

</details>

<details>
<summary>▸ 附注：本套做对 / 跳过题里值得记住的 4 个点（Q4 / Q7 / Q9 / Q11）</summary>

1. **Q9 `product`**：`*args` 永远是 `tuple`（空参为 `()`，不会是 `None`），`elif arg is None:` 是 dead branch；且判断单个参数是不是 `iterable` 要写 `isinstance(args[0], Iterable)`，避免传入单个 `int` 如 `product(5)` 时报错。
2. **Q11 `goldbach_pairs`**：虽然 `from sympy import isprime` 侥幸过了，但考场未必有第三方库 `sympy`，务必记住纯 Python 的 **Sieve of Eratosthenes** 5 行模板（`is_prime = [True] * n` + 从 `i * i` 开始按步长 `i` 标 `False`）。
3. **Q4 `quadrant`（跳过题提醒）**：`math.isclose(x, 0, abs_tol=1e-9)` 与 `0` 比较时必须显式传 `abs_tol=`。
4. **Q7 `create_game`（跳过题提醒）**：判断有没有上一次猜测要写 `previous is not None`，不要写 `if previous:`（否则猜 `0` 会被误判为 `False`）。

</details>


---

## Mock 4：Mock Exam (23A)

- **得分**：33.00 / 49.00（做 Q3, Q7, Q9, Q10, Q11, Q12；主动 skip Q1–Q2, Q4–Q6, Q8；用时 1 hour 1 min）
- **原卷复盘页**：[Attempt review](https://dive.cs.cityu.edu.hk/cs1302a-eq/mod/quiz/review.php?attempt=21236&cmid=113)

### 错题 1：Q10 `count_2_grams`（得分：0.00 / 8.00，未写完）

#### 题目描述
Write a function `count_2_grams(text)` to count the occurrences of 2-grams (two consecutive words) in a string `text`, returning a **nested `dict`**:
- each outer key $k_1$ is a word from `text` except for the last word,
- the value $v_1$ is another `dict` mapping each following word $k_2$ to the number of occurrences of $k_2$ following $k_1$.

Words are separated by any whitespace character (`\n`, `\r`, `\t`, `\f`, spaces). No need to treat punctuation differently.

**Example tests**:
```python
assert count_2_grams("I do what I do best.") == {
    "I": {"do": 2},
    "do": {"what": 1, "best.": 1},
    "what": {"I": 1},
}
```

<details>
<summary>▸ 展开：卡壳原因 & 解题思路</summary>

- **原提交进度**：已经写对了 `lst = text.split()` 和 `for i in range(len(lst) - 1):`，把相邻两个词拿出来了，但误把它们打包成了 tuple `key1 = (lst[i], lst[i+1])`。
- **核心思路（2-level nested `dict` counting）**：
  - 题目要的是两层 nested `dict`：`freq[w1][w2]`，而不是 `freq[(w1, w2)]`。
  - 每次拿到相邻词 `w1, w2 = words[i], words[i + 1]`，按固定 3 步更新即可：
    1. 若 `w1 not in freq` → 先初始化外层 `freq[w1] = {}`
    2. 若 `w2 not in freq[w1]` → 先初始化内层 `freq[w1][w2] = 0`
    3. `freq[w1][w2] += 1`

</details>

<details>
<summary>▸ 展开：答案（按原思路修改的清晰版）</summary>

```python
def count_2_grams(text):
    words = text.split()
    freq = {}
    for i in range(len(words) - 1):
        w1, w2 = words[i], words[i + 1]
        if w1 not in freq:
            freq[w1] = {}
        if w2 not in freq[w1]:
            freq[w1][w2] = 0
        freq[w1][w2] += 1
    return freq
```

**Test cases**:
```python
assert count_2_grams("I do what I do best.") == {
    "I": {"do": 2},
    "do": {"what": 1, "best.": 1},
    "what": {"I": 1},
}
assert count_2_grams("single") == {}
assert count_2_grams("a\tb\na\nb") == {"a": {"b": 2}, "b": {"a": 1}}
```

</details>

---

### 错题 2：Q11 `equal_upto_reordering`（得分：0.00 / 8.00，未作答）

#### 题目描述
Write a function `equal_upto_reordering(l1, l2)` that takes two lists `l1` and `l2`, and returns a boolean indicating whether the two lists are equal up to reordering of items.

**Note**:
- Use `==` to check equality of items;
- Do NOT assume items are hashable (cannot put into `set`/`dict`) or comparable by `<` (cannot `sort`);
- Do NOT mutate the input lists.

**Example tests**:
```python
print(equal_upto_reordering([{}, [], set(), 0], [0, [], set(), {}]))  # True
print(equal_upto_reordering([1, 1], [1]))                             # False
print(equal_upto_reordering([range(0)], [range(0, 0, 1)]))            # True
```

<details>
<summary>▸ 展开：题意拆解 & 解题思路</summary>

- **题意翻译**：不考虑顺序时，两个 `list` 里的元素和出现次数是否完全一致（multiset equality），但元素可能是 `dict` / `list` / `set`（unhashable、无法用 `<` 排序），且不能修改原输入 `l1`、`l2`。
- **核心思路（copy + 逐个配对消掉）**：
  1. 先比长度：`if len(l1) != len(l2): return False`；
  2. 复制一份 `l2_copy = l2.copy()`（保护原 `l2` 不被 mutate）；
  3. 遍历 `l1` 的每个 `x`：Python `list` 的 `x in l2_copy` 和 `l2_copy.remove(x)` 底层都只依赖 `==`（不需要 hashable 或 `<`），找到就消掉一个，找不到就 `return False`；
  4. 全部配对成功 → `return True`。

</details>

<details>
<summary>▸ 展开：答案（清晰版）</summary>

```python
def equal_upto_reordering(l1, l2):
    if len(l1) != len(l2):
        return False
    l2_copy = l2.copy()
    for x in l1:
        if x in l2_copy:
            l2_copy.remove(x)
        else:
            return False
    return True
```

**Test cases**:
```python
a, b = [{}, [], set(), 0], [0, [], set(), {}]
assert equal_upto_reordering(a, b) == True
assert a == [{}, [], set(), 0] and b == [0, [], set(), {}]  # inputs not mutated
assert equal_upto_reordering([1, 1], [1]) == False
assert equal_upto_reordering([1, 1, 2], [1, 2, 2]) == False
assert equal_upto_reordering([range(0)], [range(0, 0, 1)]) == True
```

</details>

<details>
<summary>▸ 附注：本套做对题里值得记住的 2 个点（Q3 / Q9）</summary>

1. **Q9 `mdb`（重要隐藏坑！）**：题目要求 return a **generator**，你写了 `return [i for i in S]`（方括号是 `list`，只是恰好测试集用了 `print(*mdb(10))` 才侥幸通过）。务必写成 `yield S[-1]` 或圆括号 generator expression `(i for i in S)`！
2. **Q3 `count_ones`**：Python 内置 `bin(n)` 直接转二进制字符串，一行 `return bin(n).count("1")` 就能搞定，不用手写 `while` 取余。

</details>


---

## Mock 5：Mock Exam (22A)

### 错题 1：Q12 `list_outputs`

#### 题目描述
Write a decorator `list_outputs(f)` that decorates the function `f` to a function that:
- calls `f` with its argument, but
- returns a `list` of the values of all its *non-recursive* calls to `f` in reverse chronological order.

**Example tests**:
```python
@list_outputs
def factorial(n): return n * factorial(n - 1) if n > 0 else 1
for i in range(3): print(factorial(i))
# [1]
# [1, 1]
# [2, 1, 1]
```

<details>
<summary>▸ 展开：我的原代码 & 错因分析</summary>

**原代码**：
```python
def list_outputs(f):
    res = []
    depth = 0
    def wrapper(*args, **kwargs):
        nonlocal res, depth
        depth += 1
        value = f(*args, **kwargs)
        depth -= 1
        res.append(value)
        if depth == 0:
            out = [i for i in reversed(res)]
            res = []
            return out
        return value
    return wrapper
```

**错因分析**：
1. **只记录 non-recursive calls（`depth == 0`）**：原代码把 `res.append(value)` 写在 `if depth == 0:` 外面，把内层 recursive calls 的中间值也记进去了。
2. **不能清空 `res`**：题目要累计**所有**历史 non-recursive calls 的输出（如 `factorial(0) -> [1]`、`factorial(1) -> [1, 1]`、`factorial(2) -> [2, 1, 1]`），不能在 `depth == 0` 时写 `res = []`。
3. **`insert(-1, value)` 坑**：`insert(index, x)` 是插在 `index` 元素前面，`-1` 是倒数第二个位置；插最开头必须用 `insert(0, value)`（或 `res = [value] + res`，同时避免 mutable `list` aliasing）。

</details>

<details>
<summary>▸ 展开：答案（按原思路修改的清晰版）</summary>

```python
import functools


def list_outputs(f):
    res = []
    depth = 0

    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        nonlocal res, depth
        depth += 1
        value = f(*args, **kwargs)
        depth -= 1
        if depth == 0:
            res = [value] + res
            return res
        return value

    return wrapper
```

**Test cases**:
```python
@list_outputs
def factorial(n): return n * factorial(n - 1) if n > 0 else 1
assert [factorial(i) for i in range(3)] == [[1], [1, 1], [2, 1, 1]]
```

</details>


---

## Mock 7：Mock Exam (20A)

### 错题 1：Q14 `catalan`

#### 题目描述
Catalan number $C_n$ of order `n` is an integer defined by the following recurrence equation:
$$
C_0 = 1, \qquad C_n = \sum_{i=0}^{n-1} C_i C_{(n-1)-i} \quad \text{for } n > 0
$$
Define a recursion `catalan(n)` that takes a non-negative integer order `n` and returns the Catalan number of order `n`. For this question, you may implement the recurrence equation directly without worrying about redundant computations.

**Example tests**:
```python
print([catalan(n) for n in range(5)])
# [1, 1, 2, 5, 14]
```

<details>
<summary>▸ 展开：卡壳原因 & 解题思路</summary>

- **卡壳点**：没想到 `for` loop 和 recursion 可以合在一起写。
- **核心思路**：
  - 当子问题数量不固定（取决于 `n`）时，在 `for` loop 里直接调用自己 `catalan(i)` 即可；
  - Base case：`if n == 0: return 1`；
  - Recursive case：把 $\sum_{i=0}^{n-1} C_i C_{(n-1)-i}$ 直译成 `for i in range(n): total += catalan(i) * catalan(n - 1 - i)`。
- **进阶大招**：如果考试要求 efficient implementation（不能有 redundant computations），在函数头上加一行 `@functools.cache`（memoization）即可瞬间提速。

</details>

<details>
<summary>▸ 展开：答案（清晰版）</summary>

```python
def catalan(n):
    if n == 0:
        return 1
    total = 0
    for i in range(n):
        total += catalan(i) * catalan(n - 1 - i)
    return total
```

**Test cases**:
```python
assert [catalan(n) for n in range(5)] == [1, 1, 2, 5, 14]
assert catalan(5) == 42
assert catalan(6) == 132
```

</details>
