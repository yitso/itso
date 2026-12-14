# Thoughts and About

Set `"thoughts": "content/thoughts"` and `"about": "content/about.md"` in the site configuration. Paths are relative to CONTENT_ROOT. Omit either key to hide that section. Keep both paths outside the posts directory.

Write each thought in a Markdown file named `YYYY-MM-DD-HHMM.md` using local time, for example `2026-12-14-2040.md`. Use a different minute for each thought. No title or front matter is required. The filename sets the timestamp and link fragment, so keep it stable after sharing. Entries appear newest first on /thoughts/ and stay out of the article feed.

Write the About body in Markdown without front matter. The page uses the homepage profile when enabled. Rebuild after editing content for static deployments.

The homepage previews the two newest nonempty thoughts and links each preview to its entry on /thoughts/. An empty or disabled Thoughts section takes no space on the homepage.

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
