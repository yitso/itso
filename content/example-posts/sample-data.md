---
id: sample-data
title: A Town with Three Libraries
date: 2021-03-09
summary: A tiny directory shows why an empty branch still belongs in a report.
tags:
  - database
---

North has two books, South has one, and East has just opened. I asked for a count of books at each branch. The first report contained only two rows.

Starting with the branch list and using a left join gave East a row of its own. Counting book IDs put a zero in it.
