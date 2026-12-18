"""Fabrique de pages : un seul endroit connait (page Playwright, base_url, timeout)."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# TypeVar : type generique, pour que l'editeur sache quelle classe de page est renvoyee.
from typing import TypeVar

# Page : un onglet du navigateur Playwright.
from playwright.sync_api import Page

# Classe mere de toutes les pages.
from framework.pages.base_page import BasePage

# P represente "n'importe quelle sous-classe de BasePage".
P = TypeVar("P", bound=BasePage)


class PageFactory:
    def __init__(self, page: Page, base_url: str, timeout: int = 10) -> None:
        # On memorise une fois pour toutes ce dont chaque page a besoin.
        self.page = page
        self._base_url = base_url
        self._timeout = timeout

    # __call__ rend l'objet appelable comme une fonction :
    #   site = PageFactory(page, url, 10)
    #   home = site(HomePage)   # equivaut a HomePage(page, url, 10)
    # Grace a P, l'editeur sait que "home" est une HomePage.
    def __call__(self, page_cls: type[P]) -> P:
        return page_cls(self.page, self._base_url, self._timeout)
