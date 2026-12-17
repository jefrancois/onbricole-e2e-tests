"""Sections communes a toutes les pages : en-tete, pied de page."""
from __future__ import annotations

from framework.components.base_component import BaseComponent


class Header(BaseComponent):
    ROOT = "header"

    _LOGO = "a[href='/']"

    def go_to(self, href: str) -> None:
        self.click(f"a[href='{href}']")
        self.wait_for_path(href)

    def click_logo(self) -> None:
        self.click(self._LOGO)
        self.wait_for_path("/")

    def shows_login_links(self) -> bool:
        return self.is_present("a[href='/login']")


class LanguageSwitcher(BaseComponent):
    """Bascule FR / EN, situee dans la barre du haut (hors de <header>)."""

    ROOT = "body"

    _BUTTONS = {
        "fr": "button[title='Français']",
        "en": "button[title='English']",
    }

    def switch_to(self, lang: str) -> None:
        self.click(self._BUTTONS[lang])

    def is_active(self, lang: str) -> bool:
        return self.attribute_of(self._BUTTONS[lang], "aria-pressed") == "true"


class Footer(BaseComponent):
    ROOT = "footer"

    def go_to(self, href: str) -> None:
        link = f"a[href='{href}']"
        self.scroll_into_view(link)
        self.click(link)
        self.wait_for_path(href)
