"""Pages de l'espace client (connecte)."""
from __future__ import annotations

from collections.abc import Iterable

from selenium.webdriver.common.by import By

from framework.pages.profile_setup_page import ProfileSetupPage


class ClientDashboardPage(ProfileSetupPage):
    """Tableau de bord client. A la premiere connexion, il affiche l'assistant
    « Configuration du profil » : 1. Localisation, 2. Interets."""

    path = "/client"

    _SETUP_MARKER = (
        By.XPATH, "//main//span[starts-with(normalize-space(), 'Étape') and contains(., '/ 2')]"
    )
    _FINISH = (By.XPATH, "//main//button[contains(normalize-space(), 'parti')]")

    # --- etape 1 : localisation ---
    def fill_location(self, city: str, postal_code: str) -> None:
        self.type_text(self._field("Ville"), city)
        self.type_text(self._field("Code postal"), postal_code)
        self.next_step()

    # --- etape 2 : interets ---
    def is_interest_selected(self, name: str) -> bool:
        return self._is_checked(name)

    def choose_interests(self, names: Iterable[str]) -> None:
        for name in names:
            self._check(name)

    def finish_profile_setup(self) -> None:
        self._finish_with(self._FINISH)

    def complete_profile_setup(
        self, city: str, postal_code: str, interests: Iterable[str]
    ) -> None:
        self.fill_location(city, postal_code)
        self.choose_interests(interests)
        self.finish_profile_setup()
