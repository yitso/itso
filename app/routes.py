# -*- coding: utf-8 -*-
import re
from datetime import datetime

from flask import Response, abort, redirect, render_template, url_for
from werkzeug.exceptions import NotFound

from app.pagination import post_page, post_page_count, post_path, thought_pages
from app.services.content import (
    article_neighbors,
    get_all_tags,
    get_articles_by_tag,
    get_site_config,
    load_about,
    load_article_content,
    load_article_content_by_slug,
    load_article_metadata,
    recent_thoughts,
    slugify_tag,
)


def register_routes(app):
    @app.route("/", strict_slashes=False)
    def index():
        articles = load_article_metadata()[:5]
        return render_template("index.html", articles=articles, thoughts=recent_thoughts())

    @app.route("/thoughts/", strict_slashes=False)
    @app.route("/thoughts/before-<before>.html")
    def thoughts(before=None):
        if before and not re.fullmatch(r"\d{4}-\d{2}-\d{2}-\d{4}", before):
            abort(404)
        return render_template("thoughts.html", **next(thought_pages(before)))

    @app.route("/about/", strict_slashes=False)
    def about():
        return render_template("about.html", bio=load_about())

    @app.route("/posts", strict_slashes=False)
    @app.route("/posts/", strict_slashes=False)
    @app.route("/posts/page/<int(min=2):page>/", strict_slashes=False)
    def article_list(page=1):
        return render_template("list.html", **post_page(load_article_metadata(), page))

    @app.route("/posts/<path:article_ref>/", strict_slashes=False)
    def article_detail(article_ref):
        try:
            article = load_article_content(article_ref)
            previous_article, next_article = article_neighbors(load_article_metadata())[article["id"]]
            return render_template(
                "detail.html",
                article=article,
                previous_article=previous_article,
                next_article=next_article,
            )
        except NotFound:
            article = load_article_content_by_slug(article_ref)
            if not article:
                abort(404)
            return redirect(url_for("article_detail", article_ref=article["id"]), code=301)

    @app.route("/tags/", strict_slashes=False)
    def tag_list():
        tags = get_all_tags()
        return render_template("tags.html", tags=tags)

    @app.route("/tags/<tag>", strict_slashes=False)
    @app.route("/tags/<tag>/", strict_slashes=False)
    def tag_detail(tag):
        articles = get_articles_by_tag(tag)
        if not articles:
            abort(404)
        display_tag = next(
            (t for a in articles for t in a.get("tags", []) if slugify_tag(t) == tag),
            tag,
        )
        return render_template("tag.html", tag=tag, display_tag=display_tag, articles=articles)

    @app.route("/feed.xml")
    def feed():
        site_cfg = get_site_config()
        if not (site_cfg.get("base_url") or "").strip():
            abort(404)
        feed_articles = sorted(
            load_article_metadata(),
            key=lambda article: article["date"],
            reverse=True,
        )[:20]
        feed_updated = max(
            (article["date"] for article in feed_articles),
            default=datetime.utcnow(),
        )
        xml = render_template(
            "feed.xml",
            feed_articles=feed_articles,
            feed_updated=feed_updated,
        )
        return Response(xml, mimetype="application/atom+xml")

    @app.route("/sitemap.xml")
    def sitemap():
        site_cfg = get_site_config()
        if not (site_cfg.get("base_url") or "").strip():
            abort(404)
        articles = load_article_metadata()
        tags = get_all_tags()
        xml = render_template("sitemap.xml", articles=articles, tags=tags,
                              post_paths=[post_path(i) for i in range(1, post_page_count(articles) + 1)])
        return Response(xml, mimetype="application/xml")

    @app.route("/robots.txt")
    def robots_txt():
        site_cfg = get_site_config()
        base_url = (site_cfg.get("base_url") or "").strip()
        if not base_url:
            abort(404)
        base_url = base_url.rstrip("/")
        content = "User-agent: *\nAllow: /\n"
        content += f"Sitemap: {base_url}/sitemap.xml\n"
        return Response(content, mimetype="text/plain")
