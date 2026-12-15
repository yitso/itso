---
id: small-fixtures
title: Small Test Fixtures with Memorable Names
date: 2022-11-09
summary: A tiny library catalogue makes sorting bugs easy to spot.
tags:
  - engineering
---

For a catalogue sorted by year and then by title, I keep three imaginary books on hand.

```python
books = [(2001, "Rain"), (1998, "Tide"), (2001, "Ash")]
assert sorted(books) == [(1998, "Tide"), (2001, "Ash"), (2001, "Rain")]
```

The two books from 2001 arrive in reverse alphabetical order. Leaving out the secondary sort now gives a visible failure. When the test fails, I can read the entire catalogue in the error message.
