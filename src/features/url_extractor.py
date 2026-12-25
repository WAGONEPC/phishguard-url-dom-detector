"""Ekstraktor fitur URL: lexical, TLD, dan pola redirect."""

from __future__ import annotations

import ipaddress
import re
from urllib.parse import urlparse

SHORTENER_DOMAINS = {
    "bit.ly", "tinyurl.com", "goo.gl", "ow.ly", "t.co",
    "is.gd", "buff.ly", "cutt.ly", "rb.gy", "shorturl.at",
}

SUSPICIOUS_TLDS = {
    "xyz", "top", "club", "info", "work", "click", "tk", "ml", "ga", "cf", "gq",
}


def is_ip_address(host: str) -> bool:
    """Mengembalikan True jika host berupa alamat IPv4/IPv6."""
    cleaned = host.strip("[]")
    try:
        ipaddress.ip_address(cleaned)
        return True
    except ValueError:
        return False


def _ensure_scheme(url: str) -> str:
    url = url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        return f"http://{url}"
    return url


def extract_url_features(url: str) -> dict[str, int]:
    """
    Mengekstrak karakteristik URL ke dalam skala UCI (-1: phishing, 0: mencurigakan, 1: sah).
    Mencakup fitur lexical, TLD, dan pola redirect.
    """
    raw_url = _ensure_scheme(url)
    parsed = urlparse(raw_url)
    host = (parsed.hostname or "").lower()
    path = parsed.path or ""

    # 1. Alamat IP di host
    having_ip = -1 if is_ip_address(host) else 1

    # 2. Panjang URL (lexical)
    length = len(raw_url)
    if length < 54:
        url_length = 1
    elif length <= 75:
        url_length = 0
    else:
        url_length = -1

    # 3. Layanan pemendek URL
    shortining = -1 if host in SHORTENER_DOMAINS else 1

    # 4. Simbol '@' di URL
    having_at = -1 if "@" in raw_url else 1

    # 5. Double slash redirect '//' setelah skema
    after_scheme = raw_url.find("://")
    double_slash_pos = raw_url.find("//", after_scheme + 3) if after_scheme != -1 else -1
    double_slash_redirect = -1 if double_slash_pos != -1 else 1

    # 6. Tanda hubung '-' pada domain (Prefix_Suffix)
    prefix_suffix = -1 if "-" in host else 1

    # 7. Jumlah subdomain & TLD mencurigakan
    parts = [p for p in host.split(".") if p]
    tld = parts[-1] if parts else ""
    if is_ip_address(host):
        having_subdomain = -1
    elif len(parts) <= 2:
        having_subdomain = 1
    elif len(parts) == 3:
        having_subdomain = 0
    else:
        having_subdomain = -1

    if tld in SUSPICIOUS_TLDS and having_subdomain != -1:
        having_subdomain = 0

    # 8. Token 'https' di bagian domain
    https_token = -1 if "https" in host else 1

    # 9. Port non-standar
    port = parsed.port
    non_standard_port = -1 if (port is not None and port not in (80, 443)) else 1

    # 10. Status HTTPS dasar (catatan: validasi sertifikat penuh membutuhkan koneksi TLS)
    ssl_final_state = 1 if parsed.scheme == "https" else -1

    # 11. Indikasi redirect dari parameter query atau path
    has_redirect_param = bool(re.search(r"(redirect|url|next|goto)=", parsed.query, re.I))
    redirect = 1 if has_redirect_param or path.count("//") > 0 else 0

    return {
        "having_IP_Address": having_ip,
        "URL_Length": url_length,
        "Shortining_Service": shortining,
        "having_At_Symbol": having_at,
        "double_slash_redirecting": double_slash_redirect,
        "Prefix_Suffix": prefix_suffix,
        "having_Sub_Domain": having_subdomain,
        "SSLfinal_State": ssl_final_state,
        "port": non_standard_port,
        "HTTPS_token": https_token,
        "Redirect": redirect,
    }
