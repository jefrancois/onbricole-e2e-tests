"""Pages de l'espace client (connecte)."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# Iterable : tout ce qu'on peut parcourir avec "for" (liste, tuple...).
from collections.abc import Iterable

# By : strategies de recherche Selenium.
from selenium.webdriver.common.by import By

# Classe mere : outils communs de l'assistant de configuration du profil.
from framework.pages.profile_setup_page import ProfileSetupPage


class ClientDashboardPage(ProfileSetupPage):
    """Tableau de bord client. A la premiere connexion, il affiche l'assistant
    « Configuration du profil » : 1. Localisation, 2. Interets."""

    # URL du tableau de bord client.
    path = "/client"

    # Marqueur de l'assistant : un <span> dont le texte commence par "Étape" et
    # contient "/ 2" (ex. "Étape 1 / 2"). Il disparait une fois le profil finalise.
    _SETUP_MARKER = (
        By.XPATH, "//main//span[starts-with(normalize-space(), 'Étape') and contains(., '/ 2')]"
    )
    # Bouton final, reconnu par un morceau de son texte ("C'est parti").
    _FINISH = (By.XPATH, "//main//button[contains(normalize-space(), 'parti')]")

    # --- etape 1 : localisation ---
    def fill_location(self, city: str, postal_code: str) -> None:
        # Remplit les champs reperes par leur libelle, puis passe a l'etape 2.
        self.type_text(self._field("Ville"), city)
        self.type_text(self._field("Code postal"), postal_code)
        self.next_step()

    # --- etape 2 : interets ---
    def is_interest_selected(self, name: str) -> bool:
        # True si le centre d'interet est coche.
        return self._is_checked(name)

    def choose_interests(self, names: Iterable[str]) -> None:
        # Coche chaque centre d'interet de la liste.
        for name in names:
            self._check(name)

    def finish_profile_setup(self) -> None:
        # Clique "C'est parti" et attend la fin de l'assistant.
        self._finish_with(self._FINISH)

    def complete_profile_setup(
        self, city: str, postal_code: str, interests: Iterable[str]
    ) -> None:
        # Parcours complet de l'assistant, en une seule methode pour les tests.
        self.fill_location(city, postal_code)
        self.choose_interests(interests)
        self.finish_profile_setup()
