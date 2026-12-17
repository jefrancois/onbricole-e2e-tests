"""Actions Playwright, decoupees en petites interfaces (ISP).

- ``Locating``    : trouver / lire des elements
- ``Interacting`` : agir sur des elements
- ``UrlAware``    : suivre l'URL courante
``ElementActions`` les assemble pour les pages et composants qui ont besoin des trois.

Memes methodes que la version Selenium. Un locator est une chaine : selecteur CSS, ou XPath
s'il commence par ``//``. Comme ``find_element`` de Selenium, on agit sur le premier element
trouve (``.first``). Playwright attend lui-meme qu'un element soit pret avant d'agir.
"""
from __future__ import annotations

import logging
import time
from collections.abc import Callable

from playwright.sync_api import Locator as PwLocator
from playwright.sync_api import Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

Locator = str
log = logging.getLogger(__name__)


class _Context:
    def __init__(self, page: Page, timeout: int = 10) -> None:
        self.page = page
        self._timeout_ms = timeout * 1000

    def _resolve(self, locator: Locator) -> Locator:
        """Point d'extension : les composants restreignent le locator a leur racine."""
        return locator

    def _locate(self, locator: Locator) -> PwLocator:
        return self.page.locator(self._resolve(locator)).first

    def wait_until(self, condition: Callable[[], bool], message: str = "") -> None:
        """Attend qu'une condition devienne vraie (equivalent de ``WebDriverWait.until``)."""
        deadline = time.monotonic() + self._timeout_ms / 1000
        while not condition():
            if time.monotonic() > deadline:
                raise PlaywrightTimeoutError(message or "Condition non remplie a temps")
            self.page.wait_for_timeout(100)


class Locating(_Context):
    def find(self, locator: Locator) -> PwLocator:
        element = self._locate(locator)
        element.wait_for(state="visible", timeout=self._timeout_ms)
        return element

    def find_all(self, locator: Locator) -> list[PwLocator]:
        return self.page.locator(self._resolve(locator)).all()

    def is_visible(self, locator: Locator) -> bool:
        try:
            self.find(locator)
        except PlaywrightTimeoutError:
            return False
        return True

    def is_present(self, locator: Locator) -> bool:
        return self.page.locator(self._resolve(locator)).count() > 0

    def text_of(self, locator: Locator) -> str:
        return self.find(locator).inner_text()

    def texts_of(self, locator: Locator) -> list[str]:
        return [t.strip() for t in self.page.locator(self._resolve(locator)).all_inner_texts()
                if t.strip()]

    def attribute_of(self, locator: Locator, name: str) -> str | None:
        return self.find(locator).get_attribute(name)

    def selected_text(self, locator: Locator) -> str:
        return self.find(locator).evaluate("s => s.options[s.selectedIndex]?.text ?? ''")

    def option_texts(self, locator: Locator) -> list[str]:
        return self.find(locator).evaluate("s => [...s.options].map(o => o.text)")


class Interacting(Locating):
    def click(self, locator: Locator) -> None:
        log.debug("Clic sur %s", locator)
        self._locate(locator).click(timeout=self._timeout_ms)

    def type_text(self, locator: Locator, text: str) -> None:
        self.find(locator).fill(text, timeout=self._timeout_ms)

    def scroll_into_view(self, locator: Locator) -> None:
        self.find(locator).evaluate(
            "e => e.scrollIntoView({block: 'center', behavior: 'instant'})"
        )

    def select_by_text(self, locator: Locator, text: str) -> None:
        self.find(locator).select_option(label=text, timeout=self._timeout_ms)


class UrlAware(_Context):
    @property
    def current_path(self) -> str:
        return self.page.evaluate("location.pathname")

    def wait_for_path(self, path: str) -> None:
        self.page.wait_for_function(
            "p => location.pathname === p", arg=path, timeout=self._timeout_ms
        )


class ElementActions(Interacting, UrlAware):
    """Socle complet pour pages et composants."""
