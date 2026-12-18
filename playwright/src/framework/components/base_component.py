"""Composant : une section de l'interface, cherchee uniquement a l'interieur de sa racine."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# Socle des actions (find, click...) et alias de type Locator.
from framework.core.element_actions import ElementActions, Locator


# Classe mere de tous les composants (en-tete, pied de page, formulaire, menus...).
class BaseComponent(ElementActions):
    # Selecteur CSS de l'element racine du composant ; chaque sous-classe le redefinit.
    ROOT: str = "body"

    # Redefinit _resolve de _Context : chaque locator est cherche DANS la racine.
    def _resolve(self, locator: Locator) -> Locator:
        # Un XPath ne peut pas etre prefixe par un selecteur CSS : on l'interdit ici.
        if locator.startswith(("//", "xpath=")):
            raise ValueError("Les composants n'utilisent que des locators CSS")
        # Selecteur CSS "descendant" : ex. "header" + "a[href='/']" -> "header a[href='/']".
        return f"{self.ROOT} {locator}"
