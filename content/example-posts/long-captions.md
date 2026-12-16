---
id: long-captions
title: When a Caption Outgrows Its Picture
date: 2018-07-26
summary: A narrow photo and a long place name put my layout to the test.
tags:
  - css
---

The portrait looked fine on its own. Add a two-line caption and the words stretched all the way to the opposite margin.

```css
figure { max-width: 24rem; margin-inline: auto; }
figure img { display: block; width: 100%; }
```

I gave the picture and its caption the same parent and let that parent set the width.
