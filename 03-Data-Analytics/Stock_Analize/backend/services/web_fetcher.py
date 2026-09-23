"""Small, bounded HTML fetcher for public stock research pages."""

from __future__ import annotations

import ipaddress
import socket
from dataclasses import dataclass
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


@dataclass
class WebPageContent:
    url: str
    title: str
    text: str


class PublicWebFetcher:
    def __init__(self, timeout: int = 15, max_bytes: int = 2_000_000):
        self.timeout = timeout
        self.max_bytes = max_bytes

    def fetch(self, url: str) -> WebPageContent:
        self._validate_url(url)
        response = requests.get(
            url,
            headers={"User-Agent": "StockAnalizeResearchBot/1.0"},
            timeout=self.timeout,
            allow_redirects=False,
        )
        response.raise_for_status()
        if len(response.content) > self.max_bytes:
            raise ValueError("網頁內容超過大小限制")
        content_type = response.headers.get("Content-Type", "").lower()
        if "text/html" not in content_type and "application/xhtml+xml" not in content_type:
            raise ValueError("網址不是 HTML 網頁")

        soup = BeautifulSoup(response.content, "html.parser")
        for element in soup(["script", "style", "noscript", "svg"]):
            element.decompose()
        title = soup.title.get_text(" ", strip=True) if soup.title else ""
        text = soup.get_text(" ", strip=True)
        return WebPageContent(url=url, title=title[:300], text=" ".join(text.split())[:12000])

    @staticmethod
    def _validate_url(url: str) -> None:
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("只支援 http 或 https 網址")
        hostname = parsed.hostname.lower().rstrip(".")
        if hostname in {"localhost", "localhost.localdomain"}:
            raise ValueError("不允許存取本機網址")
        try:
            addresses = {
                result[4][0]
                for result in socket.getaddrinfo(hostname, None, type=socket.SOCK_STREAM)
            }
        except socket.gaierror as exc:
            raise ValueError("無法解析網域") from exc
        for address in addresses:
            ip = ipaddress.ip_address(address)
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
                raise ValueError("不允許存取內部網路網址")
