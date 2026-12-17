"""Page de base : ajoute a ElementActions la notion d'URL (ouverture d'une page)."""
from __future__ import annotations

import logging

from playwright.sync_api import Page

from framework.core.element_actions import ElementActions, Locator

__all__ = ["BasePage", "Locator"]

log = logging.getLogger(__name__)


class BasePage(ElementActions):
    def __init__(self, page: Page, base_url: str, timeout: int = 10) -> None:
        super().__init__(page, timeout)
        self.base_url = base_url

    def open(self, path: str = "") -> None:
        url = f"{self.base_url}/{path.lstrip('/')}"
        log.info("Ouverture de %s", url)
        self.page.goto(url, timeout=self._timeout_ms * 3)

    @property
    def body_text(self) -> str:
        return self.page.inner_text("body")
