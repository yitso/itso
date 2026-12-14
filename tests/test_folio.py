import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

from app import create_app
from app.services.content import article_neighbors, get_site_config, process_markdown


class PagesDemoTest(unittest.TestCase):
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
