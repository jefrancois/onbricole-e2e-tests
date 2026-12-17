"""Composant : une section de l'interface, cherchee uniquement a l'interieur de sa racine."""
from __future__ import annotations

from framework.core.element_actions import ElementActions, Locator


class BaseComponent(ElementActions):
    ROOT: str = "body"

    def _resolve(self, locator: Locator) -> Locator:
        if locator.startswith(("//", "xpath=")):
            raise ValueError("Les composants n'utilisent que des locators CSS")
        return f"{self.ROOT} {locator}"
