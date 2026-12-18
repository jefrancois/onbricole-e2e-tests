"""Menus deroulants de l'en-tete (visibles uniquement une fois connecte)."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# re : expressions regulieres, pour extraire un nombre d'un texte.
import re

# By : strategies de recherche Selenium (ici toujours By.CSS_SELECTOR).
from selenium.webdriver.common.by import By

# Classe mere : limite les recherches a l'interieur de ROOT.
from framework.components.base_component import BaseComponent


# --- Menu utilisateur (avatar) ------------------------------------------
class UserMenu(BaseComponent):
    """Avatar + menu : Mon espace, profil, paiements, facturation, deconnexion."""

    # Le menu deroulant s'affiche hors de <header> : on cherche dans toute la page.
    ROOT = "body"

    # Bouton avatar : ouvre un menu (aria-haspopup) et n'a pas d'aria-label,
    # ce qui le distingue du bouton des notifications.
    _TRIGGER = (By.CSS_SELECTOR, "header button[aria-haspopup='menu']:not([aria-label])")
    # Liens du menu ouvert.
    _ITEMS = (By.CSS_SELECTOR, "[role='menu'] a")
    # Bouton de deconnexion (seul <button> du menu).
    _LOGOUT = (By.CSS_SELECTOR, "[role='menu'] button")

    def is_logged_in(self) -> bool:
        # L'avatar visible signifie qu'un utilisateur est connecte (attend jusqu'au delai).
        return self.is_visible(self._TRIGGER)

    def is_signed_out(self) -> bool:
        # Plus d'avatar dans la page : l'utilisateur est deconnecte (verification immediate).
        return not self.is_present(self._TRIGGER)

    def open(self) -> None:
        # aria-expanded="true" quand le menu est deja ouvert : on ne clique que s'il
        # est ferme, sinon le clic le refermerait.
        if self.attribute_of(self._TRIGGER, "aria-expanded") != "true":
            self.click(self._TRIGGER)
        # Attend qu'un lien du menu soit visible : le menu est bien ouvert.
        self.find(self._ITEMS)

    def hrefs(self) -> list[str]:
        """Attributs href bruts (non resolus) : getAttribute, pas la propriete .href."""
        # Recupere le selecteur CSS complet ("_" ignore la strategie By).
        _, selector = self._resolve(self._ITEMS)
        # JavaScript : lit le href de tous les liens en un seul aller-retour.
        # getAttribute('href') donne "/client" et non "https://onbricole.ca/client".
        paths = self.driver.execute_script(
            "return [...document.querySelectorAll(arguments[0])].map(a => a.getAttribute('href'))",
            selector,
        )
        return list(paths)

    def go_to(self, href: str) -> None:
        # Ouvre le menu, clique le lien voulu et attend la nouvelle page.
        self.open()
        self.click((By.CSS_SELECTOR, f"[role='menu'] a[href='{href}']"))
        self.wait_for_path(href)

    def log_out(self) -> None:
        # Ouvre le menu, clique "Deconnexion" ; le site redirige vers /login.
        self.open()
        self.click(self._LOGOUT)
        self.wait_for_path("/login")


# --- Menu des notifications (cloche) ------------------------------------
class NotificationsMenu(BaseComponent):
    ROOT = "body"

    # Bouton dont l'aria-label commence par "Notifications" (^= : "commence par").
    _TRIGGER = (By.CSS_SELECTOR, "header button[aria-label^='Notifications']")
    # Lien "Voir tout" du menu ouvert.
    _SEE_ALL = (By.CSS_SELECTOR, "[role='menu'] a[href='/worker/notifications']")

    @property
    def unread_count(self) -> int:
        # L'aria-label ressemble a "Notifications (3 non lues)" : la regex capture
        # les chiffres apres "(" -> "3". group(1) = contenu de la premiere parenthese.
        match = re.search(r"\((\d+)", self.attribute_of(self._TRIGGER, "aria-label") or "")
        # Pas de nombre dans le label -> aucune notification non lue.
        return int(match.group(1)) if match else 0

    def open(self) -> None:
        # Comme UserMenu.open : ne clique que si le menu est ferme.
        if self.attribute_of(self._TRIGGER, "aria-expanded") != "true":
            self.click(self._TRIGGER)
        # Attend que le lien "Voir tout" soit visible.
        self.find(self._SEE_ALL)

    def see_all(self) -> None:
        # Ouvre le menu puis va sur la page de toutes les notifications.
        self.open()
        self.click(self._SEE_ALL)
        self.wait_for_path("/worker/notifications")
