---
id: folder-history
title: Finding the Commit That Named the Boat
date: 2021-09-12
summary: A line from an old draft helped me reconstruct a change of title.
tags:
  - git
---

The published essay calls the ferry *June*. In my notebook she was still *Bluebird*. I wanted to see when I had changed my mind.

```bash
git log -p -S Bluebird -- essays/ferry.md
```

In the same edit I had added a footnote about the ferry owner’s daughter.
