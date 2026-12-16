---
id: pairwise
title: Measuring the Gaps Between Stops
date: 2020-10-28
summary: A short walk through four stops and three distances.
tags:
  - python
---

My route notebook records the distance from home at each stop. To find the longest stretch between benches I only need neighboring readings.

```python
meters = [0, 340, 890, 1120]
gaps = [b - a for a, b in zip(meters, meters[1:])]
assert gaps == [340, 550, 230]
```

The middle stretch is where I would put another bench.
