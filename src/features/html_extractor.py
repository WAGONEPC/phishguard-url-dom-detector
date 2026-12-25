"""Sanitizer HTML dan ekstraktor fitur halaman web: forms, iframes, external_links."""

from __future__ import annotations

import re
from html.parser import HTMLParser
from urllib.parse import urlparse


def sanitize_html(html: str) -> str:
    """
    Membersihkan HTML dari elemen berbahaya/tidak relevan (<script>, <style>, komentar HTML)
    dan handler event inline (on*=) sebelum analisis statis.
    """
    if not html:
        return ""
    cleaned = re.sub(r"<!--.*?-->", " ", html, flags=re.S)
    cleaned = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", cleaned, flags=re.S | re.I)
    cleaned = re.sub(r"\s+on[a-zA-Z]+\s*=\s*(['\"]).*?\1", "", cleaned, flags=re.S | re.I)
    return cleaned.strip()


class _PageFeatureParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.anchors: list[str] = []
        self.forms: list[str] = []
        self.iframes: int = 0
        self.external_assets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()
        if t == "a" and "href" in attr_map:
            self.anchors.append(attr_map["href"])
        elif t == "form":
            self.forms.append(attr_map.get("action", ""))
        elif t == "iframe":
            self.iframes += 1
        elif t in ("img", "script", "link"):
            src = attr_map.get("src") or attr_map.get("href") or ""
            if src:
                self.external_assets.append(src)


def _is_external(ref: str, base_host: str) -> bool:
    if not ref or ref.startswith(("#", "javascript:", "mailto:", "data:")):
        return False
    parsed = urlparse(ref)
    if not parsed.netloc:
        return False
    return parsed.netloc.lower() != base_host.lower()


def extract_html_features(html: str, page_url: str) -> dict[str, int]:
    """
    Mengekstrak fitur halaman HTML (forms, iframes, external_links) ke skala UCI (-1, 0, 1).
    """
    base_host = (urlparse(page_url).hostname or "").lower()
    sanitized = sanitize_html(html)
    parser = _PageFeatureParser()
    parser.feed(sanitized)

    # 1. URL_of_Anchor (proporsi tautan <a> kosong atau eksternal)
    if not parser.anchors:
        url_of_anchor = 1
    else:
        suspicious = sum(
            1 for a in parser.anchors
            if not a or a in ("#", "#content", "#skip") or a.lower().startswith("javascript:")
            or _is_external(a, base_host)
        )
        ratio = suspicious / len(parser.anchors)
        if ratio < 0.31:
            url_of_anchor = 1
        elif ratio <= 0.67:
            url_of_anchor = 0
        else:
            url_of_anchor = -1

    # 2. SFH (Server Form Handler)
    if not parser.forms:
        sfh = 1
    else:
        sfh = 1
        for action in parser.forms:
            if not action or action.lower() == "about:blank":
                sfh = -1
                break
            if _is_external(action, base_host):
                sfh = 0

    # 3. Submitting_to_email
    submitting_to_email = -1 if any(a.lower().startswith("mailto:") for a in parser.forms) else 1

    # 4. Iframe
    iframe_flag = -1 if parser.iframes > 0 else 1

    # 5. Request_URL (aset eksternal)
    if not parser.external_assets:
        request_url = 1
    else:
        ext_count = sum(1 for src in parser.external_assets if _is_external(src, base_host))
        ext_ratio = ext_count / len(parser.external_assets)
        request_url = -1 if ext_ratio > 0.61 else 1

    return {
        "URL_of_Anchor": url_of_anchor,
        "SFH": sfh,
        "Submitting_to_email": submitting_to_email,
        "Iframe": iframe_flag,
        "Request_URL": request_url,
    }
