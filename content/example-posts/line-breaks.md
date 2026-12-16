---
id: line-breaks
title: Where a Poem Breaks on a Phone
date: 2020-06-29
summary: An indented continuation keeps a long line recognizable.
tags:
  - css
---

One line of a poem wrapped on my phone and suddenly the stanza had five lines. I wanted readers to see where the poet had actually pressed Return.

```css
.verse-line {
  padding-inline-start: 1.5em;
  text-indent: -1.5em;
}
```

Each original line starts at the margin. The extra words sit a little farther in.
