---
id: two-clocks
title: Testing a Clock at Midnight
date: 2018-05-10
summary: The last minute of the day made a useful test case.
tags:
  - engineering
---

Our diary called a note from 11:59 p.m. “today” even after the clock rolled over. My test always ran at lunch, so I had never seen it.

I gave the formatter a clock I could set by hand. The test now advances two minutes and checks the very same note twice.
