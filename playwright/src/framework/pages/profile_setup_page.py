"""Base des tableaux de bord qui affichent l'assistant « Configuration du profil »
a la premiere connexion (client et travailleur)."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# Alias de type : un locator est une chaine.
from framework.core.element_actions import Locator

# Classe mere : page du site avec en-tete, menus, pied de page.
from framework.pages.site_page import SitePage


class ProfileSetupPage(SitePage):
    # Chaque sous-classe definit le marqueur qui n'existe que pendant l'assistant.
    _SETUP_MARKER: Locator
    # XPath : bouton dont le texte (espaces normalises) est exactement "Suivant",
    # n'importe ou dans <main>.
    _NEXT = "//main//button[normalize-space()='Suivant']"

    # @staticmethod : n'utilise pas self, simple fonction rangee dans la classe.
    @staticmethod
    def _button(text: str) -> Locator:
        # XPath d'un bouton de <main> d'apres son texte. Le texte est entoure de
        # guillemets doubles pour accepter les apostrophes (ex. "C'est parti").
        return f"//main//button[normalize-space()=\"{text}\"]"

    @staticmethod
    def _field(label: str) -> Locator:
        """Champ (input ou textarea) qui suit directement son libelle."""
        # 1re ligne : le <label> qui a ce texte.
        # 2e ligne : le premier element frere qui le suit et qui est un input ou un textarea.
        return (
            f"//main//label[normalize-space()=\"{label}\"]"
            "/following-sibling::*[self::input or self::textarea][1]"
        )

    def is_profile_setup_displayed(self) -> bool:
        # L'assistant est affiche tant que son marqueur est dans la page.
        return self.is_present(self._SETUP_MARKER)

    def _scroll_and_click(self, locator: Locator) -> None:
        """Le site defile en mode « smooth » : sans defilement instantane prealable,
        le clic peut tomber pendant l'animation et etre intercepte."""
        self.scroll_into_view(locator)
        self.click(locator)

    def _is_checked(self, text: str) -> bool:
        """Choix multiples : un element coche porte une icone ✓."""
        button = self.find(self._button(text))
        # Cherche, a l'interieur du bouton, l'icone "check" de la librairie Lucide.
        return button.locator("svg.lucide-check").count() > 0

    def _check(self, text: str) -> None:
        # Ne clique que si l'option n'est pas deja cochee (un 2e clic la decocherait).
        if not self._is_checked(text):
            self._scroll_and_click(self._button(text))

    def next_step(self) -> None:
        # Passe a l'etape suivante de l'assistant.
        self._scroll_and_click(self._NEXT)

    def _finish_with(self, locator: Locator) -> None:
        # Clique le bouton final (son texte differe entre client et travailleur)...
        self._scroll_and_click(locator)
        # ... puis attend que l'assistant disparaisse. lambda = petite fonction anonyme,
        # reevaluee par wait_until jusqu'a renvoyer True ; le message sert en cas d'echec.
        self.wait_until(
            lambda: not self.is_profile_setup_displayed(),
            "L'assistant de configuration du profil est toujours affiche",
        )
