"""Pages de l'espace travailleur (connecte)."""
from __future__ import annotations

from collections.abc import Iterable

from selenium.webdriver.common.by import By

from framework.pages.profile_setup_page import ProfileSetupPage


class WorkerDashboardPage(ProfileSetupPage):
    """Tableau de bord travailleur. A la premiere connexion, il affiche l'assistant
    « Configuration du profil » : 1. Type, 2. Competences, 3. Zone, 4. Alertes,
    5. Recapitulatif."""

    path = "/worker"

    # Titre du panneau lateral de l'assistant (affiche en majuscules par le CSS).
    _SETUP_MARKER = (
        By.XPATH,
        "//main//*[text()[contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), "
        "'configuration du profil')]]",
    )
    _BIO = (By.XPATH, "//main//label[normalize-space()='Présentation (bio)']"
                      "/following-sibling::textarea[1]")
    _FINISH = (By.XPATH, "//main//button[normalize-space()='Terminer']")

    @staticmethod
    def _worker_type(name: str) -> tuple[str, str]:
        """Carte de type : le bouton contient le nom puis une description."""
        return (By.XPATH, f"//main//button[.//*[normalize-space()=\"{name}\"]]")

    # --- etape 1 : type (obligatoire) ---
    def choose_worker_type(self, name: str) -> None:
        self._scroll_and_click(self._worker_type(name))
        self.next_step()

    # --- etape 2 : competences ---
    def choose_skills(self, skills: Iterable[str]) -> None:
        for skill in skills:
            self._check(skill)
        self.next_step()

    # --- etape 3 : zone et presentation (rayon laisse a sa valeur par defaut) ---
    def fill_zone(self, bio: str, city: str, postal_code: str) -> None:
        self.type_text(self._BIO, bio)
        self.type_text(self._field("Ville"), city)
        self.type_text(self._field("Code postal"), postal_code)
        self.next_step()

    # --- etape 4 : alertes ---
    def choose_alerts(self, channels: Iterable[str], availability: str) -> None:
        for channel in channels:
            self._check(channel)
        self._scroll_and_click(self._button(availability))
        self.next_step()

    # --- etape 5 : recapitulatif ---
    def finish_profile_setup(self) -> None:
        self._finish_with(self._FINISH)

    def complete_profile_setup(
        self,
        *,
        worker_type: str,
        skills: Iterable[str],
        bio: str,
        city: str,
        postal_code: str,
        channels: Iterable[str],
        availability: str,
    ) -> None:
        self.choose_worker_type(worker_type)
        self.choose_skills(skills)
        self.fill_zone(bio, city, postal_code)
        self.choose_alerts(channels, availability)
        self.finish_profile_setup()
