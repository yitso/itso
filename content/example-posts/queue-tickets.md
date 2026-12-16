---
id: queue-tickets
title: A Queue of Paper Tickets
date: 2022-03-07
summary: Modeling the bakery counter with a handful of names.
tags:
  - programming
---

The bakery gives each customer a number. I copied the order of three arrivals into a short program to show how my pickup list works.

```python
from collections import deque

line = deque(["Sam", "Jo"])
line.append("Lee")
assert line.popleft() == "Sam"
assert list(line) == ["Jo", "Lee"]
```

There was a fourth customer in real life. He came back for the umbrella he had left behind.
