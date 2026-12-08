# CS1302A Final Exam 考前 2 天速记宝典

> 基于全部 7 套历年真题 Mock（20A–25B）+ 你自己的错题记录浓缩而成。**不用手敲，花 20 分钟用眼睛过完这 8 个必考题型 + 考场避坑清单，考前再翻一遍即可。**

---

## 1. Decorator + Recursion / State（7/7 套全勤，Q12 必考！）

### 4 种题型决策树（考场 5 秒定位）

| 题干特征 | 代表真题 | 状态变量放哪 | `wrapper` 里能写 `yield` 吗 | 清空状态吗 | `return` 怎么写 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **A. 无 recursion，普通 / generator 函数** | `unique_result`, `cumulate` | `wrapper` **里面** | 装饰 generator 时**可以** | 自动全新，不用清 | 直接 `return` 或 `yield` |
| **B. 带参数的 decorator** | `count_calls_with_args(...)`, `repeat(n)` | **3 层嵌套** `outer -> decorator -> wrapper` | 看内层 | 看题意 | 最外层 `return decorator`，中层 `return wrapper` |
| **C. 有 recursion + 跨外部调用累计** | `count_calls_with_args`, `list_outputs`, `has_recursive_call` | `wrapper` **外面**（`nonlocal depth, res`） | 不能 | **不清空** | `if depth == 0:` 做最终动作；内层 `return val` |
| **D. 有 recursion + 外层要返回 generator** | `to_generator` | `wrapper` **外面**（`nonlocal depth, res`） | **绝对不能！** | **`depth == 0` 时清空** | `depth == 0` 返回 `(x for x in out)`；内层 `return val` |

> **一句话区分 `depth`**：`depth` = call stack 当前活跃层数。**base case 时 `depth` 最大，不会是 `0`**；只有最外层 **non-recursive call** 彻底结束时，`depth` 才回到 `0`。
> - 收集 **all calls（含 recursive）** → `res.append(val)` 写在 `if depth == 0:` **外面**；
> - 只收集 **non-recursive calls** → `res = [val] + res` 写在 `if depth == 0:` **里面**。

### Sample Question (高频融合版)
Write a decorator `to_generator(f)` so that calling the decorated function returns a generator yielding return values of all calls (including recursive calls) in return order, without leaking state across separate external calls.

<details>
<summary>▸ 点击展开 Solution</summary>

```python
import functools

def to_generator(f):
    depth = 0
    res = []

    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        nonlocal depth, res
        depth += 1
        val = f(*args, **kwargs)
        res.append(val)
        depth -= 1
        if depth == 0:
            out = res
            res = []
            return (x for x in out)  # generator expression, NOT [...]
        return val                   # give int back to outer recursive call

    return wrapper                   # NEVER forget this line!
```

</details>

**你的专属避坑**：
- 绝不要漏写最后的 `return wrapper`；
- 绝不要漏写内层 `return val`（否则 `n * f(n-1)` 报 `TypeError: 'int' and 'NoneType'`）；
- 记得加 `@functools.wraps(f)`；
- `insert(0, x)` 插最开头，`insert(-1, x)` 是倒数第二个（错！），或者直接 `res = [x] + res` 同时防 mutable `list` aliasing。

---

## 2. Generator & Recurrence Sequence（6/7 套出现）

### 3 种固定模板
1. **Infinite recurrence**（`bbs` 从 $x_0$ 开始；`lcg` 从 $x_1$ 开始）：
   - 从 $x_0$ 开始 → `while True: yield x; x = next_x`（**先 `yield` 再更新**）
   - 从 $x_1$ 开始 → `while True: x = next_x; yield x`（**先更新再 `yield`**）
2. **Finite DP generator**（`mdb(m)`）：用 `S = []` 存历史项，每算出一项 `S.append(...)` 后立刻 **`yield S[-1]`**（千万别最后写 `return [i for i in S]` 变成 `list`！）。
3. **Interactive generator with `send()`**（`approx_pi`）：
   - 执行顺序：**先吐出 `total` 并暂停**，等下次 `next()`（传 `None`）或 `send(val)` 叫醒时，才赋给左边的 `new_tol`。

### Sample Question (`send()` 模板)
Complete `approx_pi(tolerance)` yielding Leibniz series partial sums once `abs(term) < tolerance`, and allowing a new tolerance via `.send(new_tol)`.

<details>
<summary>▸ 点击展开 Solution</summary>

```python
def approx_pi(tolerance):
    i = 0
    total = 0
    while True:
        term = (-1) ** i * 4 / (2 * i + 1)
        total += term
        if abs(term) < tolerance:
            new_tol = yield total
            if new_tol is not None:
                tolerance = new_tol
        i += 1
```

</details>

---

## 3. Set & Discrete Math Logic（5/7 套出现）

### 黄金法则：**Direct Definition Translation**
看到数学定义（$\forall a \in S$、$\forall (a, b), (c, d) \in R$、$\forall A, B \in F$），**直接翻译成 `for` loop**，绝不凭直觉脑补“等价条件”。

### `set` 英文 Method 速查（忘了考场直接 `dir(set)` / `help(set)`）
- **Return 新 `set`（not in-place）**：`union()`, `intersection()`, `difference()`, `symmetric_difference()`
- **Return `bool`**：`issubset()` (`<=`), `issuperset()` (`>=`), `isdisjoint()`
- **Strict subset / superset**：`b.issubset(a) and b != a`（或 `a > b`）
- **In-place（return `None`）**：`add()`, `discard()`（不存在不报错）, `remove()`（会 `KeyError`）, `update()`

### Sample Question
Write `is_equivalence_relation(S, R)` checking domain, reflexivity, symmetry, and transitivity.

<details>
<summary>▸ 点击展开 Solution</summary>

```python
def is_equivalence_relation(S, R):
    for a, b in R:
        if a not in S or b not in S:          # De Morgan: split with 'or'
            return False
    for a in S:                               # Reflexivity: loop over S, not R!
        if (a, a) not in R:
            return False
    for a, b in R:                            # Symmetry
        if (b, a) not in R:
            return False
    for a, b in R:                            # Transitivity: R x R covers both orders
        for c, d in R:
            if b == c and (a, d) not in R:
                return False
    return True
```

</details>

**你的专属避坑**：
- 空 `set` 必须写 `set()`，不是 `{}`；
- `set` 里面放 `set` 先转 `frozenset(s)`（hashable）；
- 比较内容用 `==`（equality check），绝不用 `is`（identity check）；
- 写 Boolean 条件别用外层 `not (... or ...)`，直接拆开写 `a not in S or b not in S`。

---

## 4. Dict Counting, Nested Dict & `flatten`（6/7 套出现）

### 3 个万能模板

1. **1-level counting**（`gini_impurity`, `mode`）：
   ```python
   counts = {}
   for x in seq:
       counts[x] = counts.get(x, 0) + 1
   ```
2. **2-level nested `dict` counting**（`count_2_grams`）：
   ```python
   for i in range(len(words) - 1):
       w1, w2 = words[i], words[i + 1]
       if w1 not in freq:
           freq[w1] = {}
       if w2 not in freq[w1]:
           freq[w1][w2] = 0
       freq[w1][w2] += 1
   ```
3. **任意深度 nested `dict`（`flatten`）—— “Populate 新的，不删旧的”**：

<details>
<summary>▸ 点击展开 Solution（0 recursion `while` loop 版）</summary>

```python
def flatten(d):
    d = d.copy()
    while any(isinstance(v, dict) for v in d.values()):
        new_d = {}
        for k, v in d.items():
            if isinstance(v, dict):
                for sub_k, sub_v in v.items():
                    new_d[f"{k}.{sub_k}"] = sub_v
            else:
                new_d[k] = v
        d = new_d
    return d
```

</details>

**你的专属避坑**：绝不在 `for k in d:` 中 `del d[k]`（会报 `RuntimeError: dictionary changed size during iteration` 且乱 key order），永远新建 `new_d = {}` populate 新的再 `d = new_d`。

---

## 5. Recursion + Loop & Memoization（4/7 套出现）

### 2 条核心直觉
1. **Recursion 和 `for` loop 可以放一起**：当分支数量不是固定 2 个而是取决于 `n` 时（如 `catalan(n)`），直接在 `for i in range(n):` 里累加 `catalan(i) * catalan(n - 1 - i)`。
2. **题目要求 `efficient implementation`（大 `n` 防超时，如 `binomial(100, 50)`）**：直接把 recurrence 照抄写完，头上贴一行 **`@functools.cache`**！

### Sample Question (`binomial` + `catalan`)
Compute `binomial(n, k)` efficiently for large `n, k`, and `catalan(n)` from $C_n = \sum_{i=0}^{n-1} C_i C_{n-1-i}$.

<details>
<summary>▸ 点击展开 Solution</summary>

```python
import functools

@functools.cache
def binomial(n, k):
    if k < 0 or k > n:
        return 0
    if k == 0 or k == n:
        return 1
    return binomial(n - 1, k) + binomial(n - 1, k - 1)

@functools.cache
def catalan(n):
    if n == 0:
        return 1
    total = 0
    for i in range(n):
        total += catalan(i) * catalan(n - 1 - i)
    return total
```

</details>

---

## 6. Closure / Higher-Order Function（Q3–Q7 常客）

- **Read-only closure**（`linear_classifier`, `spherical_classifier`, `projectile`, `ellipsoid`）：外层收配置参数，内层 `def func(x):` 直接读外层变量并用 `sum(... for a, b in zip(w, x))`。
- **Stateful closure**（`create_game`）：外层 `previous = None`，内层 `nonlocal previous`；检查有没有前值**必须写 `previous is not None`**（绝不写 `if previous:`，否则 `0` 会误判为 `False`！）。

<details>
<summary>▸ 点击展开 Sample Solution (`linear_classifier` & `create_game`)</summary>

```python
def linear_classifier(w, b):
    def func(x):
        z = sum(wi * xi for wi, xi in zip(w, x)) + b
        return 1 if z >= 0 else 0
    return func

def create_game(secret):
    previous = None
    def game(guess):
        nonlocal previous
        if guess == secret:
            print("correct")
        elif previous is not None and abs(guess - secret) < abs(previous - secret):
            print("hot")
        else:
            print("cold")
        previous = guess
    return game
```

</details>

---

## 7. String / List / Slicing & No-Mutation（6/7 套出现）

### 防 Off-by-One 3 条铁律
1. **Slicing 永远不报 `IndexError`**；把 `s[:n]` 读成 **“取前 `n` 个字符”**（不是“到 index `n` 不含 `n`”）；
2. `s[:k] + s[k:] == s`；反转直接 **`s[::-1]`**；
3. `range(n)` 遍历 index，`range(1, n + 1)` 包含终点 `n`；写完花 2 秒代 **`len = 1`** 验一下。

### 3 个高频技巧（各 5 行）
- **保序去重（hashable）**：`list(dict.fromkeys(seq))`（$O(n)$）
- **不假设 hashable / `<` 比两个 `list` 忽略顺序相等**（`equal_upto_reordering`）：`len(l1) == len(l2)` + `l1.count(x) == l2.count(x)`（不 mutate 原输入！）
- **最短循环节编码**（`encode(s)`）：`k` 确定 → `p = s[:k]` 和 `i, j = divmod(len(s), k)` 全唯一确定！

<details>
<summary>▸ 点击展开 Sample Solutions (`rotation`, `encode`, `equal_upto_reordering`)</summary>

```python
def rotation(s, k=None):
    if k is None:
        k = len(s) // 2
    return s[k:] + s[:k]

def encode(s):
    for k in range(1, len(s) + 1):
        p = s[:k]
        i, j = divmod(len(s), k)
        if s == p * i + p[:j]:
            return p, i, j

def equal_upto_reordering(l1, l2):
    if len(l1) != len(l2):
        return False
    for x in l1:
        if l1.count(x) != l2.count(x):
            return False
    return True
```

</details>

---

## 8. Precision, In-Place Mutation & Sieve（防阴沟翻船）

### 1. In-Place Mutation 铁律
- **return `None`**（绝对不要写 `x = x.method(...)`）：`list.append / extend / insert / remove / clear / sort / reverse`、`dict.update / clear`、`set.add / remove / discard / update / clear`。
- **Not in-place（return 新 object）**：`lst + [x]`、`lst[:]`、`lst[::-1]`、`lst.copy()`、`sorted(lst)`、`set.union / intersection / difference`。
- **`list` 特殊坑**：`a += [1]` 是 **in-place**，`a = a + [1]` 是 **new object**。

### 2. Integer > Float & `isclose`
- 整数除法向下取整用 `a // b`，向上取整用 `-(-a // b)`，不用 `math.floor(a / b)`；
- 等式优先整数乘法（`H == 2 * C + 2` 优于 `(H - 2) / 2`）；单位换算用 `while size >= 1024: size //= 1024`（优于 `log(0)` 会崩的 `log`）；
- `math.isclose(x, 0, abs_tol=1e-9)`：**和 `0` 比较必须显式写 `abs_tol=`**。

### 3. 5 行 Sieve of Eratosthenes（万一考场没装 `sympy`）
```python
def primes_below(n):
    is_prime = [True] * n
    for i in range(2, n):
        if is_prime[i]:
            for j in range(i * i, n, i):
                is_prime[j] = False
    return is_prime
```

---

## 考场 60 秒自检清单 & 节奏策略
- **时间分配**：Q1–Q6 用 15–20 分钟速通拿稳 50+ 保底分 → 喘口气 30 秒 → 主攻 Q7–Q12；任何一题卡壳超过 **8 分钟立刻跳过**，先把后面会写的题（尤其是你已经打通的 Q12 decorator！）稳稳拿下再回头。
- **考场工具**：忘了 method 名随时用 `dir(set)` / `help(str.split)`。
- **提交前 5 秒必扫**：
  1. Decorator 末尾写了 `return wrapper` 吗？
  2. 要求 generator 时写的是 `yield` / `(...)` 而不是 `[...]` 吗？
  3. 测了 `0` 和空输入（`""` / `[]` / `{}` / `set()`）吗？
  4. 有没有写 `x = x.append(...)` 或在遍历 `dict` 时 `del`？
  5. `*args` 是 `tuple`（空参为 `()` 不是 `None`），`previous is not None` 而不是 `if previous:`？
