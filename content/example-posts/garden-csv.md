---
id: garden-csv
title: Commas in the Seed Catalogue
date: 2017-11-26
summary: A flower name broke my first attempt at reading a CSV file.
tags:
  - python
---

A seed packet labeled “Aster, blue” turned one column into two when I split each line at every comma. I kept that packet beside the keyboard while I tried again.

```python
import csv

row = next(csv.reader(['"Aster, blue",12']))
assert row == ["Aster, blue", "12"]
```

That row is now the first example in my import test.
