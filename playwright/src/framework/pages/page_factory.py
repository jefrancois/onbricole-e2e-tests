"""Fabrique de pages : un seul endroit connait (page Playwright, base_url, timeout)."""
from __future__ import annotations

from typing import TypeVar

from playwright.sync_api import Page

from framework.pages.base_page import BasePage

P = TypeVar("P", bound=BasePage)


class PageFactory:
    def __init__(self, page: Page, base_url: str, timeout: int = 10) -> None:
        self.page = page
        self._base_url = base_url
        self._timeout = timeout

    def __call__(self, page_cls: type[P]) -> P:
        return page_cls(self.page, self._base_url, self._timeout)
