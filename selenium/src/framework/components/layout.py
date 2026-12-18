"""Sections communes a toutes les pages : en-tete, pied de page."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# By : strategies de recherche Selenium (ici toujours By.CSS_SELECTOR).
from selenium.webdriver.common.by import By

# Classe mere : limite les recherches a l'interieur de ROOT.
from framework.components.base_component import BaseComponent


# --- En-tete du site -----------------------------------------------------
class Header(BaseComponent):
    # Recherches limitees a la balise <header>.
    ROOT = "header"

    # Le logo est un lien vers la page d'accueil.
    _LOGO = (By.CSS_SELECTOR, "a[href='/']")
    def go_to(self, href: str) -> None:
        # Clique le lien de l'en-tete dont l'attribut href vaut "href"...
        self.click((By.CSS_SELECTOR, f"a[href='{href}']"))
        # ... puis attend que l'URL corresponde, pour etre sur que la page a change.
        self.wait_for_path(href)

    def click_logo(self) -> None:
        # Le logo ramene a l'accueil ("/").
        self.click(self._LOGO)
        self.wait_for_path("/")

    def shows_login_links(self) -> bool:
        # Le lien "Connexion" n'est affiche que pour un visiteur non connecte.
        return self.is_present((By.CSS_SELECTOR, "a[href='/login']"))


# --- Choix de la langue --------------------------------------------------
class LanguageSwitcher(BaseComponent):
    """Bascule FR / EN, situee dans la barre du haut (hors de <header>)."""

    # Les boutons ne sont pas dans <header> : on cherche dans toute la page.
    ROOT = "body"

    # Dictionnaire code langue -> locator du bouton correspondant.
    _BUTTONS = {
        "fr": (By.CSS_SELECTOR, "button[title='Français']"),
        "en": (By.CSS_SELECTOR, "button[title='English']"),
    }

    def switch_to(self, lang: str) -> None:
        # lang vaut "fr" ou "en" ; une autre valeur leve KeyError.
        self.click(self._BUTTONS[lang])

    def is_active(self, lang: str) -> bool:
        # aria-pressed="true" indique le bouton de la langue actuellement active.
        return self.attribute_of(self._BUTTONS[lang], "aria-pressed") == "true"


# --- Pied de page --------------------------------------------------------
class Footer(BaseComponent):
    # Recherches limitees a la balise <footer>.
    ROOT = "footer"

    def go_to(self, href: str) -> None:
        link = (By.CSS_SELECTOR, f"a[href='{href}']")
        # Le pied de page est en bas : on y fait defiler la page avant de cliquer.
        self.scroll_into_view(link)
        self.click(link)
        # Attend d'etre arrive sur la nouvelle page.
        self.wait_for_path(href)
