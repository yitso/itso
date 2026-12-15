---
id: print-styles
title: A Print Stylesheet for Long Walks
date: 2023-09-12
summary: A few lines of CSS for printing a route and its landmarks.
tags:
  - css
---

On a long walk I like to fold the directions into a pocket. My first printout spent half a page on navigation and left a turn instruction on the back.

```css
@media print {
  nav, footer { display: none; }
  h2 { break-after: avoid; }
  .landmark { break-inside: avoid; }
}
```

I keep the street name and the photo of each turning in the same landmark block. The easiest test is to switch the preview between A4 and Letter and watch the page breaks move.
