import unittest
from unittest.mock import patch

from app import create_app
from app.services.content import get_site_config


GA4 = "G-AB12CD34EF"
CLOUDFLARE = "0123456789abcdef" * 2
BAIDU = "fedcba9876543210" * 2


class AnalyticsTest(unittest.TestCase):
    def setUp(self):
        with patch("sys.argv", ["test", "--site-config", "configs/example.json"]):
            app = create_app()
        app.testing = True
        self.client = app.test_client()
        with app.app_context():
            self.config = get_site_config()

    def page(self, path="/"):
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        return response.get_data(as_text=True)

    def assert_no_analytics(self, html):
        for marker in ("googletagmanager.com", "dataLayer", "cloudflareinsights.com",
                       "data-cf-beacon", "hm.baidu.com", "_hmt"):
            self.assertNotIn(marker, html)

    def test_default_and_missing_config(self):
        self.assert_no_analytics(self.page())
        self.config.pop("analytics")
        self.assert_no_analytics(self.page())

    def test_invalid_config_is_ignored(self):
        for value in (None, [], "true", {
            "ga4": {"enabled": "true", "measurement_id": GA4},
            "cloudflare": {"enabled": 1, "token": CLOUDFLARE},
            "baidu": {"enabled": False, "site_id": BAIDU},
        }, {
            "ga4": {"enabled": True, "measurement_id": GA4 + "</script>"},
            "cloudflare": {"enabled": True, "token": "z" * 32},
            "baidu": {"enabled": True, "site_id": BAIDU[:-1]},
        }, {
            "ga4": {"enabled": True, "measurement_id": "  "},
            "cloudflare": {"enabled": True, "token": []},
            "baidu": {"enabled": True},
        }):
            with self.subTest(value=value):
                self.config["analytics"] = value
                self.assert_no_analytics(self.page())

    def test_providers_are_independent(self):
        self.config["analytics"] = {
            "ga4": False,
            "cloudflare": {"enabled": True, "token": f" {CLOUDFLARE} "},
            "baidu": {"enabled": True, "site_id": "invalid"},
        }
        html = self.page()
        self.assertIn(f'"token": "{CLOUDFLARE}"', html)
        self.assertNotIn("googletagmanager.com", html)
        self.assertNotIn("hm.baidu.com", html)

    def test_all_providers_load_once_per_page(self):
        self.config["analytics"] = {
            "ga4": {"enabled": True, "measurement_id": GA4},
            "cloudflare": {"enabled": True, "token": CLOUDFLARE},
            "baidu": {"enabled": True, "site_id": BAIDU},
        }
        for path in ("/", "/posts/welcome-itso/", "/tags/", "/thoughts/", "/about/"):
            with self.subTest(path=path):
                html = self.page(path)
                for marker in (
                    f'async src="https://www.googletagmanager.com/gtag/js?id={GA4}"',
                    f"""gtag('config', "{GA4}")""",
                    'async type="module" src="https://static.cloudflareinsights.com/beacon.min.js"',
                    f"""data-cf-beacon='{{"token": "{CLOUDFLARE}"}}'""",
                    "hm.async = true",
                    f"https://hm.baidu.com/hm.js?{BAIDU}",
                ):
                    self.assertEqual(html.count(marker), 1, marker)
                self.assertNotIn("page_view", html)
                self.assertNotIn("_trackPageview", html)
