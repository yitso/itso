---
id: unordered
title: A Surprising Order for Chapter Ten
date: 2021-07-19
summary: A missing zero sent the last chapter to the front.
tags:
  - python
---

The first three files in my printed collection were chapter 1, chapter 10 and chapter 2. I had sorted the filenames as text.

```python
chapters = [f"chapter-{n:02d}.md" for n in range(1, 11)]
assert sorted(chapters) == chapters
```

I left room for a second digit in every name. Ninety more chapters would require another look.
