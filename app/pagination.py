from flask import abort

from app.services.content import iter_thoughts

POSTS_PER_PAGE = 10
THOUGHTS_PER_BATCH = 5


def post_page_count(articles):
    return max(1, (len(articles) + POSTS_PER_PAGE - 1) // POSTS_PER_PAGE)


def post_path(page):
    return "/posts/" if page == 1 else f"/posts/page/{page}/"


def post_page(articles, page):
    total = post_page_count(articles)
    if not 1 <= page <= total:
        abort(404)
    start = (page - 1) * POSTS_PER_PAGE
    return dict(articles=articles[start:start + POSTS_PER_PAGE], page=page, total=total,
                path=post_path(page),
                previous_path=post_path(page - 1) if page > 1 else None,
                next_path=post_path(page + 1) if page < total else None)


def thought_path(before):
    # Keep all batches in the same directory so relative Markdown links still work.
    return f"/thoughts/before-{before}.html" if before else "/thoughts/"


def thought_pages(before=None):
    # Look ahead one nonempty entry so an exact multiple has no trailing link.
    batch = []
    for thought in iter_thoughts(before):
        if len(batch) == THOUGHTS_PER_BATCH:
            cursor = batch[-1]["id"]
            yield dict(thoughts=batch, path=thought_path(before), next_path=thought_path(cursor))
            before = cursor
            batch = []
        batch.append(thought)
    if before and not batch:
        abort(404)
    yield dict(thoughts=batch, path=thought_path(before), next_path=None)
