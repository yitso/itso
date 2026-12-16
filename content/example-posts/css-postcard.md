---
id: css-postcard
title: A Postcard with Room for the Stamp
date: 2019-06-21
summary: Testing a corner decoration against a long address.
tags:
  - css
---

I placed the stamp over the upper right corner of a postcard preview. Then a long apartment name disappeared underneath it.

```css
.address {
  display: grid;
  grid-template-columns: 1fr 5rem;
  gap: 1rem;
  overflow-wrap: anywhere;
}
```

Giving the stamp a column of its own let the address grow down the card.
