# Thoughts and About

Set `"thoughts": "content/thoughts"` and `"about": "content/about.md"` in the site configuration. Paths are relative to CONTENT_ROOT. Omit either key to hide that section. Keep both paths outside the posts directory.

Write each thought in a Markdown file named `YYYY-MM-DD-HHMM.md` using local time, for example `2026-12-14-2040.md`. Use a different minute for each thought. No title or front matter is required. The filename sets the timestamp and link fragment, so keep it stable after sharing. Entries appear newest first on /thoughts/ and stay out of the article feed.

Write the About body in Markdown without front matter. The page uses the homepage profile when enabled. Rebuild after editing content for static deployments.

The homepage previews the two newest nonempty thoughts and links each preview to its entry on /thoughts/. An empty or disabled Thoughts section takes no space on the homepage.

## View statistics

Enable [GA4 or Baidu Tongji](../README.md#visitor-analytics) and rebuild
the site to track individual entries on `/thoughts/`. Homepage previews
are excluded. These events leave the pageview count unchanged and do
not display a public counter.

A view requires more than half of the entry to stay visible for one
continuous second. The timer resets if visibility drops to 50% or less,
or if the reader switches tabs. Scrolling back to an entry already counted in the same document
does not count it again. Reloading allows a new view.
An entry at least twice as tall as the available viewport cannot meet
the threshold on that screen.

The event uses the filename without `.md` (for example, `2026-12-14-2040`).
Itso sends no thought text in the event.

- **GA4** records `thought_view`. Register `thought_id` as an
  [event-scoped custom dimension](https://support.google.com/analytics/answer/14239696).
  In Explorations, filter by event name `thought_view` and break down
  Event count by that dimension.
- **Baidu Tongji** records a [custom event](https://tongji.baidu.com/web/help/article?id=236&type=0).
  In the event report, select category `thought` and action `view`, then
  group by label to see each entry's count.
- **Cloudflare Web Analytics** [does not support custom events](https://developers.cloudflare.com/web-analytics/faq/).
  It still records the Thoughts page visit.

The list starts with five entries. It loads older entries in batches of five while the end of the list is visible. Opening a `/thoughts/#thought-YYYY-MM-DD-HHMM` link loads through the requested entry. Without JavaScript, follow “Older thoughts” to read the next batch.

## Discussion links

Add one or both original post URLs above the thought. Replace the example addresses with real permalinks.

```markdown
---
x: https://x.com/example/status/123456789
linkedin: https://www.linkedin.com/feed/update/urn:li:activity:123456789/
---

A short thought.
```

The homepage and /thoughts/ link directly to each discussion. No login, publishing, or comment sync is performed by Itso. Omit the block for a standalone thought.
