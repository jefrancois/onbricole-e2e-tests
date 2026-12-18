"""Pages de l'espace travailleur (connecte)."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# Iterable : tout ce qu'on peut parcourir avec "for" (liste, tuple...).
from collections.abc import Iterable

# By : strategies de recherche Selenium (ici By.XPATH).
from selenium.webdriver.common.by import By

# Classe mere : outils communs de l'assistant de configuration du profil.
from framework.pages.profile_setup_page import ProfileSetupPage


class WorkerDashboardPage(ProfileSetupPage):
    """Tableau de bord travailleur. A la premiere connexion, il affiche l'assistant
    « Configuration du profil » : 1. Type, 2. Competences, 3. Zone, 4. Alertes,
    5. Recapitulatif."""

    # URL du tableau de bord travailleur.
    path = "/worker"

    # Titre du panneau lateral de l'assistant (affiche en majuscules par le CSS).
    # XPath 1.0 n'a pas de lower-case() : translate() remplace chaque majuscule par sa
    # minuscule, ce qui rend la recherche insensible a la casse.
    _SETUP_MARKER = (
        By.XPATH,
        "//main//*[text()[contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), "
        "'configuration du profil')]]",
    )
    # Zone de texte qui suit le libelle "Présentation (bio)".
    # Deux chaines cote a cote sont collees par Python en une seule.
    _BIO = (By.XPATH, "//main//label[normalize-space()='Présentation (bio)']"
                      "/following-sibling::textarea[1]")
    # Bouton final de l'assistant.
    _FINISH = (By.XPATH, "//main//button[normalize-space()='Terminer']")

    @staticmethod
    def _worker_type(name: str) -> tuple[str, str]:
        """Carte de type : le bouton contient le nom puis une description."""
        # .//* : un descendant du bouton dont le texte est exactement le nom du type.
        return (By.XPATH, f"//main//button[.//*[normalize-space()=\"{name}\"]]")

    # --- etape 1 : type (obligatoire) ---
    def choose_worker_type(self, name: str) -> None:
        # Clique la carte "Occasionnel" ou "Pro", puis "Suivant".
        self._scroll_and_click(self._worker_type(name))
        self.next_step()

    # --- etape 2 : competences ---
    def choose_skills(self, skills: Iterable[str]) -> None:
        # Coche chaque competence (sans decocher celles deja cochees), puis "Suivant".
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
        # Coche les canaux d'alerte (ex. "Courriel")...
        for channel in channels:
            self._check(channel)
        # ... choisit la disponibilite (choix unique : un simple clic)...
        self._scroll_and_click(self._button(availability))
        # ... et passe au recapitulatif.
        self.next_step()

    # --- etape 5 : recapitulatif ---
    def finish_profile_setup(self) -> None:
        # Clique "Terminer" et attend la fin de l'assistant.
        self._finish_with(self._FINISH)

    def complete_profile_setup(
        self,
        # "*" : tous les parametres doivent etre nommes a l'appel (worker_type=..., ...),
        # ce qui evite d'inverser par erreur deux valeurs de meme type.
        *,
        worker_type: str,
        skills: Iterable[str],
        bio: str,
        city: str,
        postal_code: str,
        channels: Iterable[str],
        availability: str,
    ) -> None:
        # Parcours complet des 5 etapes de l'assistant.
        self.choose_worker_type(worker_type)
        self.choose_skills(skills)
        self.fill_zone(bio, city, postal_code)
        self.choose_alerts(channels, availability)
        self.finish_profile_setup()
