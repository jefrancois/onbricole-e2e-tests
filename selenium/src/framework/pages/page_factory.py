"""Fabrique de pages : un seul endroit connait (driver, base_url, timeout)."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# TypeVar : type generique, pour que l'editeur sache quelle classe de page est renvoyee.
from typing import TypeVar

# WebDriver : le navigateur pilote par Selenium.
from selenium.webdriver.remote.webdriver import WebDriver

# Classe mere de toutes les pages.
from framework.pages.base_page import BasePage

# P represente "n'importe quelle sous-classe de BasePage".
P = TypeVar("P", bound=BasePage)


class PageFactory:
    def __init__(self, driver: WebDriver, base_url: str, timeout: int = 10) -> None:
        # On memorise une fois pour toutes ce dont chaque page a besoin.
        self.driver = driver
        self._base_url = base_url
        self._timeout = timeout

    # __call__ rend l'objet appelable comme une fonction :
    #   site = PageFactory(driver, url, 10)
    #   home = site(HomePage)   # equivaut a HomePage(driver, url, 10)
    # Grace a P, l'editeur sait que "home" est une HomePage.
    def __call__(self, page_cls: type[P]) -> P:
        return page_cls(self.driver, self._base_url, self._timeout)
