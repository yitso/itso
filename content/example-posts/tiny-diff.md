---
id: tiny-diff
title: Reviewing One Paragraph at a Time
date: 2022-05-23
summary: A word-level diff made three small edits easy to spot.
tags:
  - git
---

I had revised three words in a paragraph that filled most of the screen. In the regular diff I kept losing the changes among all the unchanged sentences.

```bash
git diff --word-diff -- essay.md
```

The three edits fit comfortably into one glance. One of them was the accidental loss of “never.”
