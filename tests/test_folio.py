import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

from app import create_app
from app.build import build_static_site
from app.config import get_config
from app.pagination import page_numbers
from app.services.content import article_neighbors, get_site_config, load_article_metadata, process_markdown


class PagesDemoTest(unittest.TestCase):
    def test_static_lists_match_flask_under_subpath(self):
        with tempfile.TemporaryDirectory() as directory, patch("sys.argv", [
            "test", "--site-config", "configs/example.json", "--site-base", "/itso/",
            "--static-site-dir", str(Path(directory) / "dist"),
        ]):
            cfg = get_config()
            with patch("app.build.shutil.copytree"):
                build_static_site(cfg, skip_assets=True)
            client = create_app().test_client()
            for section, selector, size in [
                ("posts", 'class="post-item"', 10),
                ("thoughts", '<article id="thought-', 5),
            ]:
                path = f"/{section}/"
                seen = set()
                while path:
                    self.assertNotIn(path, seen)
                    seen.add(path)
                    target = Path(cfg.STATIC_SITE_DIR) / path.lstrip("/")
                    if target.is_dir():
                        target /= "index.html"
                    html = target.read_text(encoding="utf-8")
                    self.assertEqual(html, client.get(path).get_data(as_text=True))
                    link = re.search(r'rel="next" href="/itso(/[^"]+)"', html)
                    if link:
                        self.assertEqual(html.count(selector), size)
                    else:
                        self.assertLessEqual(html.count(selector), size)
                    path = link[1] if link else None
                self.assertGreater(len(seen), 1)

    def test_example_navigation_and_latest_thought(self):
        with patch("sys.argv", ["test", "--site-config", "configs/example.json", "--site-base", "/itso/"]):
            client = create_app().test_client()
        home = client.get("/").get_data(as_text=True)
        for section in ("thoughts", "about"):
            self.assertIn(f'href="/itso/{section}/"', home)
            self.assertEqual(client.get(f"/{section}/").status_code, 200)
        self.assertIn('href="/itso/thoughts/#thought-', home)
        for page in (home, client.get("/thoughts/").get_data(as_text=True)):
            self.assertIn('href="https://x.com/', page)
            self.assertIn('href="https://www.linkedin.com/', page)


class FolioTest(unittest.TestCase):
    def setUp(self):
        with patch("sys.argv", ["test", "--site-config", "configs/folio.json", "--site-base", "/itso/"]):
            self.app = create_app()
        self.app.testing = True
        self.client = self.app.test_client()
        context = self.app.app_context()
        context.push()
        self.addCleanup(context.pop)
        self.config = get_site_config()
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.thoughts = Path(directory.name)
        self.config["thoughts"] = str(self.thoughts)

    def page(self, url):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        return response.get_data(as_text=True)

    def test_default_and_legacy_theme_selection(self):
        for theme_id, expected in ((None, "folio"), ("missing", "folio"),
                                   ("../invalid", "folio"), ("default", "default")):
            with self.subTest(theme_id=theme_id):
                self.app.config.pop("SITE_THEME", None)
                if theme_id is None:
                    self.config.pop("theme", None)
                else:
                    self.config["theme"] = {"id": theme_id}
                html = self.page("/")
                self.assertIn(f'data-theme="{expected}"', html)
                self.assertIn(f"/itso/static/itso/themes/{expected}.css", html)
                self.assertEqual("fonts.googleapis.com" in html, expected == "default")

    def test_empty_and_disabled_sections(self):
        self.assertNotIn("latest-thought-text", self.page("/"))
        self.assertIn("No thoughts yet", self.page("/thoughts/"))
        for key in ("thoughts", "about"):
            del self.config[key]
            self.assertEqual(self.client.get(f"/{key}/").status_code, 404)
            self.assertNotIn(f'href="/itso/{key}/"', self.page("/"))

    def test_thought_order_and_discussions(self):
        (self.thoughts / "2026-01-02-0900.md").write_text("Earlier thought")
        (self.thoughts / "2026-01-02-1900.md").write_text(" ")
        thought = self.thoughts / "2026-01-02-1700.md"
        urls = ["https://x.com/example/status/123", "https://www.linkedin.com/feed/update/urn:li:activity:123/"]
        thought.write_text(f"---\nx: {urls[0]}\nlinkedin: {urls[1]}\n---\nLatest **thought**")
        (self.thoughts / "2026-01-01-0800.md").write_text("Oldest thought")
        home = self.page("/")
        thoughts = self.page("/thoughts/")
        self.assertIn(">Thoughts</h2>", home)
        self.assertIn("All thoughts", home)
        self.assertIn(">Thoughts</h1>", thoughts)
        self.assertLess(home.index("17:00"), home.index("09:00"))
        self.assertIn("Earlier thought", home)
        self.assertNotIn("Oldest thought", home)
        self.assertIn("Oldest thought", thoughts)
        self.assertIn("/itso/thoughts/#thought-2026-01-02-1700", home)
        self.assertLess(thoughts.index("Latest"), thoughts.index("Earlier thought"))
        for page in (home, thoughts):
            for url in urls:
                self.assertEqual(page.count(f'href="{url}"'), 1)
        thought.write_text("---\nx: https://x.com.invalid/demo/status/123\n---\nTest")
        with self.assertRaises(ValueError):
            self.page("/thoughts/")

    def test_post_pagination(self):
        self.config["base_url"] = "https://example.org/itso"
        articles = load_article_metadata()
        first = self.page("/posts/")
        second = self.page("/posts/page/2/")
        self.assertEqual(first.count('class="post-item"'), 10)
        self.assertIn('rel="next" href="/itso/posts/page/2/"', first)
        self.assertIn('rel="prev" href="/itso/posts/"', second)
        self.assertNotIn('rel="next"', second)
        self.assertIn('rel="canonical" href="https://example.org/itso/posts/page/2/"', second)
        self.assertIn('https://example.org/itso/posts/page/2/', self.page("/sitemap.xml"))
        ids = re.findall(r'<h2 class="post-title">\s*<a href="/itso/posts/([^/]+)/"', first + second)
        self.assertEqual(ids, [article["id"] for article in articles])
        self.assertEqual(ids[0], "welcome-itso")
        self.assertEqual(self.client.get("/posts/page/3/").status_code, 404)
        for count in (0, 10):
            with patch("app.routes.load_article_metadata", return_value=articles[:count]):
                self.assertNotIn('class="posts-pagination"', self.page("/posts/"))
                self.assertEqual(self.client.get("/posts/page/2/").status_code, 404)

    def test_numbered_post_pagination(self):
        self.assertEqual(page_numbers(1, 10), [1, 2, None, 9, 10])
        self.assertEqual(page_numbers(5, 10), [1, 2, 3, 4, 5, 6, None, 9, 10])
        self.assertEqual(page_numbers(6, 12), [1, 2, None, 5, 6, 7, None, 11, 12])
        self.assertEqual(page_numbers(10, 10), [1, 2, None, 9, 10])
        self.assertEqual(page_numbers(2, 3), [1, 2, 3])

        articles = load_article_metadata()[:10] * 10
        with patch("app.routes.load_article_metadata", return_value=articles):
            first = self.page("/posts/")
            self.assertIn('<span aria-current="page">1</span>', first)
            self.assertIn('<span aria-hidden="true">…</span>', first)
            self.assertIn('<a href="/itso/posts/page/10/">10</a>', first)
            self.assertNotIn('/itso/posts/page/3/', first)
            last = self.page("/posts/page/10/")
            self.assertIn('<a href="/itso/posts/">1</a>', last)
            self.assertIn('<span aria-current="page">10</span>', last)
            self.assertNotIn('href="/itso/posts/page/1/"', last)

    def test_simple_post_pagination(self):
        for mode in ("simple", None):
            if mode:
                self.config["post_pagination"] = mode
            else:
                self.config.pop("post_pagination")
            first = self.page("/posts/")
            self.assertIn('<span aria-current="page">1 / 2</span>', first)
            self.assertNotIn('class="page-numbers"', first)
            self.assertIn('rel="next" href="/itso/posts/page/2/"', first)

    def test_thought_batches_skip_empty_files_and_keep_stable_cursor(self):
        for day in range(1, 11):
            (self.thoughts / f"2026-01-{day:02}-0900.md").write_text(f"Entry {day}")
        (self.thoughts / "2026-01-07-1200.md").write_text(" ")
        first = self.page("/thoughts/")
        path = "/thoughts/before-2026-01-06-0900.html"
        self.assertIn(f'rel="next" href="/itso{path}"', first)
        self.assertNotIn("Entry 5", first)
        (self.thoughts / "2026-01-11-0900.md").write_text("Newer entry")
        second = self.page(path)
        self.assertNotIn("thoughts-more", second)
        self.assertNotIn("Newer entry", second)
        self.assertEqual(re.findall(r"Entry (\d+)", first + second),
                         [str(day) for day in range(10, 0, -1)])
        for cursor in ("invalid", "2026-01-01-0900"):
            self.assertEqual(self.client.get(f"/thoughts/before-{cursor}.html").status_code, 404)

    def test_photo_and_prefix(self):
        (self.thoughts / "2026-01-01-1200.md").write_text("![Photo](/static/photo.jpg)")
        self.assertIn("View photo", self.page("/"))
        self.assertIn('src="/itso/static/photo.jpg"', self.page("/thoughts/"))
        self.assertIn('src="/itso/static/itso/img/', self.page("/posts/welcome-itso/"))
        for url in ("/itso/static/a.jpg", "https://example.org/static/a.jpg"):
            self.assertIn(f'src="{url}"', process_markdown(f"![a]({url})"))

    def test_sitemap_and_feed(self):
        self.config["base_url"] = "https://example.org/itso"
        urls = ElementTree.fromstring(self.page("/sitemap.xml")).findall(".//{*}loc")
        for name in ("thoughts", "about"):
            self.assertIn(f"https://example.org/itso/{name}/", [loc.text for loc in urls])
        ElementTree.fromstring(self.page("/feed.xml"))
        self.assertIn('data-theme="folio"', self.page("/about/"))

    def test_neighbors_ignore_pin_order(self):
        posts = [{"id": key, "date": day} for key, day in [("b", 2), ("c", 2), ("a", 1)]]
        neighbors = article_neighbors(posts)
        self.assertEqual(neighbors["b"], (posts[2], posts[1]))
        self.assertIsNone(neighbors["a"][0])
        self.assertIsNone(neighbors["c"][1])
