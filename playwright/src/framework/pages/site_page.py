"""Page du site : compose les sections communes (en-tete, menus, pied de page).

Les composants sont injectables (parametres nommes) et construits par defaut sinon.
"""
from __future__ import annotations

from playwright.sync_api import Page

from framework.components.layout import Footer, Header, LanguageSwitcher
from framework.components.menus import NotificationsMenu, UserMenu
from framework.pages.base_page import BasePage


class SitePage(BasePage):
    path = "/"
    _HEADING = "h1"

    def __init__(
        self,
        page: Page,
        base_url: str,
        timeout: int = 10,
        *,
        header: Header | None = None,
        footer: Footer | None = None,
        user_menu: UserMenu | None = None,
        notifications: NotificationsMenu | None = None,
        language: LanguageSwitcher | None = None,
    ) -> None:
        super().__init__(page, base_url, timeout)
        self.header = header or Header(page, timeout)
        self.footer = footer or Footer(page, timeout)
        self.user_menu = user_menu or UserMenu(page, timeout)
        self.notifications = notifications or NotificationsMenu(page, timeout)
        self.language = language or LanguageSwitcher(page, timeout)

    def load(self):
        self.open(self.path)
        self.find(self._HEADING)
        return self

    @property
    def title(self) -> str:
        return self.page.title()

    @property
    def heading(self) -> str:
        return self.text_of(self._HEADING)
