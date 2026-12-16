---
id: tag-counts
title: Counting Tags in a Notebook
date: 2018-10-11
summary: A quick tally revealed three spellings of the same tag.
tags:
  - python
---

I wanted a list of the subjects I returned to most often. My first attempt put “Maps,” “maps” and “maps ” on three different lines.

```python
from collections import Counter

tags = ["Maps", "walking", "maps ", "maps"]
counts = Counter(tag.strip().casefold() for tag in tags)
assert counts["maps"] == 3
```

I kept the original labels in the notebook and used the cleaned ones for counting.
