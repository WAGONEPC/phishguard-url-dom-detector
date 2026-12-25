"""Unit test untuk parser URL dan sanitizer/ekstraktor HTML."""

import unittest

from src.features.html_extractor import extract_html_features, sanitize_html
from src.features.url_extractor import extract_url_features, is_ip_address


class TestURLExtractor(unittest.TestCase):
    def test_is_ip_address(self):
        self.assertTrue(is_ip_address("192.168.1.1"))
        self.assertTrue(is_ip_address("::1"))
        self.assertFalse(is_ip_address("example.com"))

    def test_legitimate_https_url(self):
        feats = extract_url_features("https://example.com/login")
        self.assertEqual(feats["having_IP_Address"], 1)
        self.assertEqual(feats["SSLfinal_State"], 1)
        self.assertEqual(feats["Prefix_Suffix"], 1)
        self.assertEqual(feats["Shortining_Service"], 1)

    def test_suspicious_phishing_url(self):
        feats = extract_url_features(
            "http://192.168.0.10/login@bank//redirect?next=http://evil.xyz"
        )
        self.assertEqual(feats["having_IP_Address"], -1)
        self.assertEqual(feats["having_At_Symbol"], -1)
        self.assertEqual(feats["double_slash_redirecting"], -1)
        self.assertEqual(feats["SSLfinal_State"], -1)
        self.assertEqual(feats["Redirect"], 1)

    def test_shortener_and_hyphen_domain(self):
        feats_short = extract_url_features("https://bit.ly/3xyz")
        self.assertEqual(feats_short["Shortining_Service"], -1)

        feats_hyphen = extract_url_features("https://secure-bank-verify.xyz/home")
        self.assertEqual(feats_hyphen["Prefix_Suffix"], -1)


class TestHTMLExtractor(unittest.TestCase):
    def test_sanitize_html_removes_script_style_comments_and_events(self):
        dirty = """
        <!-- rahasia -->
        <style>body { color: red; }</style>
        <div onclick="alert(1)">Halo</div>
        <script>alert('xss')</script>
        """
        cleaned = sanitize_html(dirty)
        self.assertNotIn("script", cleaned.lower())
        self.assertNotIn("style", cleaned.lower())
        self.assertNotIn("onclick", cleaned.lower())
        self.assertNotIn("rahasia", cleaned.lower())
        self.assertIn("Halo", cleaned)

    def test_extract_html_features_detects_iframe_and_external_links(self):
        html = """
        <html>
          <body>
            <a href="http://evil.com/a">A</a>
            <a href="http://evil.com/b">B</a>
            <form action="mailto:attacker@evil.com"></form>
            <iframe src="http://evil.com/frame"></iframe>
            <img src="http://evil.com/logo.png">
          </body>
        </html>
        """
        feats = extract_html_features(html, "https://legit.example.com")
        self.assertEqual(feats["URL_of_Anchor"], -1)
        self.assertEqual(feats["Submitting_to_email"], -1)
        self.assertEqual(feats["Iframe"], -1)
        self.assertEqual(feats["Request_URL"], -1)


if __name__ == "__main__":
    unittest.main()
