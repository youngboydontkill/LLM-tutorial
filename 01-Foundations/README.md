# Python 热身 · 自己统计“图书馆”后面是什么

[回课程](../README.md) · [入学自测](../Exercises/diagnostic.md) · [第 1 讲](../00-Overview/01-first-token.md)

**用时 20 分钟。** 已会切片和字典计数，可以只做末尾挑战。按 [环境说明](../SETUP.md) 在根目录运行 `.\.venv\Scripts\python.exe`，逐块粘贴代码。遇到缩进代码块，结尾再敲一次回车。

## 从字符串到窗口

```python
s = "周日 图书馆 闭馆"
xs = s.split()
print(xs, xs[0], xs[-1], xs[-2:])
```

列表里的位置从 0 开始。`-1` 从尾部数第一个。切片 `xs[a:b]` 取 a 到 b 前一位，长度在通常的有效下标内为 b−a。现在把手指放在词“闭馆”上，它的下标 i=2。预测这个词时，`xs[i-1:i]` 给出前一个词，`xs[i-2:i]` 给出前两个词。

## 数一数后继

```python
rows = ["周二 图书馆 开门", "周六 图书馆 开门", "周日 图书馆 闭馆"]
counts = {}
for line in rows:
    words = line.split()
    if words[-2] == "图书馆":
        word = words[-1]
        counts[word] = counts.get(word, 0) + 1

print(counts)
print({w: n / sum(counts.values()) for w, n in counts.items()})
```

第一次见“开门”，用 0 加 1，第二次查到 1，再加 1。打印结果分别是两个计数 2、1 和约 0.667、0.333。把最后一行写成普通循环，逐步打印 w 和 n。多运行一次循环前，要先清空字典，否则计数翻倍。

**挑战**　在第二句后面加“到 八点”。原程序会漏掉这条，因为它只看倒数第二个词。请遍历所有相邻词对。

```python
pairs = {}
for row in rows:
    words = row.split()
    for prev, nxt in zip(words, words[1:]):
        if prev == "图书馆":
            pairs[nxt] = pairs.get(nxt, 0) + 1

assert pairs == {"开门": 2, "闭馆": 1}
```

试着把判断条件换成 `prev == "周日"`，先改断言再运行。能解释为什么要错开一个位置，就可以去[第 1 讲](../00-Overview/01-first-token.md)。`exit()` 退出解释器。需要更多语法例子可看 [Python 官方中文教程](https://docs.python.org/zh-cn/3/tutorial/datastructures.html)。
