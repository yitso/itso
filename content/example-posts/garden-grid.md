---
id: garden-grid
title: Letting Plant Labels Wrap
date: 2019-01-18
summary: A long basil variety forced a change to my seedling grid.
tags:
  - css
---

Three neat columns worked until I added “Italian Large Leaf Basil.” On a phone each word seemed to occupy its own row.

```css
.seedlings {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(12rem, 100%), 1fr));
  gap: 1rem;
}
```

I tried the longest name again with the browser zoomed in. The cards settled into a single column.
