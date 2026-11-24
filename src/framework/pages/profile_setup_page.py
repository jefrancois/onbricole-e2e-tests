"""Base des tableaux de bord qui affichent l'assistant « Configuration du profil »
a la premiere connexion (client et travailleur)."""
from __future__ import annotations

from selenium.webdriver.common.by import By

from framework.core.element_actions import Locator
from framework.pages.site_page import SitePage


class ProfileSetupPage(SitePage):
    # Chaque sous-classe definit le marqueur qui n'existe que pendant l'assistant.
    _SETUP_MARKER: Locator
    _NEXT = (By.XPATH, "//main//button[normalize-space()='Suivant']")

    @staticmethod
    def _button(text: str) -> Locator:
        return (By.XPATH, f"//main//button[normalize-space()=\"{text}\"]")

    @staticmethod
    def _field(label: str) -> Locator:
        """Champ (input ou textarea) qui suit directement son libelle."""
        return (
            By.XPATH,
            f"//main//label[normalize-space()=\"{label}\"]"
            "/following-sibling::*[self::input or self::textarea][1]",
        )

    def is_profile_setup_displayed(self) -> bool:
        return self.is_present(self._SETUP_MARKER)

    def _scroll_and_click(self, locator: Locator) -> None:
        """Le site defile en mode « smooth » : sans defilement instantane prealable,
        le clic peut tomber pendant l'animation et etre intercepte."""
        self.scroll_into_view(locator)
        self.click(locator)

    def _is_checked(self, text: str) -> bool:
        """Choix multiples : un element coche porte une icone ✓."""
        button = self.find(self._button(text))
        return bool(button.find_elements(By.CSS_SELECTOR, "svg.lucide-check"))

    def _check(self, text: str) -> None:
        if not self._is_checked(text):
            self._scroll_and_click(self._button(text))

    def next_step(self) -> None:
        self._scroll_and_click(self._NEXT)

    def _finish_with(self, locator: Locator) -> None:
        self._scroll_and_click(locator)
        self._wait.until(lambda _: not self.is_profile_setup_displayed())
