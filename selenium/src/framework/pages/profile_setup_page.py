"""Base des tableaux de bord qui affichent l'assistant « Configuration du profil »
a la premiere connexion (client et travailleur)."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# By : strategies de recherche Selenium (ici surtout By.XPATH).
from selenium.webdriver.common.by import By

# Alias de type : un locator est un tuple (strategie, valeur).
from framework.core.element_actions import Locator

# Classe mere : page du site avec en-tete, menus, pied de page.
from framework.pages.site_page import SitePage


class ProfileSetupPage(SitePage):
    # Chaque sous-classe definit le marqueur qui n'existe que pendant l'assistant.
    _SETUP_MARKER: Locator
    # XPath : bouton dont le texte (espaces normalises) est exactement "Suivant",
    # n'importe ou dans <main>.
    _NEXT = (By.XPATH, "//main//button[normalize-space()='Suivant']")

    # @staticmethod : n'utilise pas self, simple fonction rangee dans la classe.
    @staticmethod
    def _button(text: str) -> Locator:
        # XPath d'un bouton de <main> d'apres son texte. Le texte est entoure de
        # guillemets doubles pour accepter les apostrophes (ex. "C'est parti").
        return (By.XPATH, f"//main//button[normalize-space()=\"{text}\"]")

    @staticmethod
    def _field(label: str) -> Locator:
        """Champ (input ou textarea) qui suit directement son libelle."""
        # 1re ligne de l'XPath : le <label> qui a ce texte.
        # 2e ligne : le premier element frere qui le suit et qui est un input ou un textarea.
        return (
            By.XPATH,
            f"//main//label[normalize-space()=\"{label}\"]"
            "/following-sibling::*[self::input or self::textarea][1]",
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
        # Cherche, a l'interieur du bouton, l'icone "check" de la librairie Lucide ;
        # bool(liste) vaut False si la liste est vide.
        return bool(button.find_elements(By.CSS_SELECTOR, "svg.lucide-check"))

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
        # ... puis attend que l'assistant disparaisse. La lambda recoit le driver,
        # inutile ici, d'ou le nom "_".
        self._wait.until(lambda _: not self.is_profile_setup_displayed())
