"""Page de base : ajoute a ElementActions la notion d'URL (ouverture d'une page)."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# logging : trace des pages ouvertes ("Ouverture de ...").
import logging

# Page : un onglet du navigateur Playwright.
from playwright.sync_api import Page

# Socle des actions (find, click...) et alias de type Locator.
from framework.core.element_actions import ElementActions, Locator

# Noms exportes par "from framework.pages.base_page import *". Locator est reexporte
# pour que les pages puissent l'importer d'ici.
__all__ = ["BasePage", "Locator"]

# Logger nomme d'apres le module.
log = logging.getLogger(__name__)


# Classe mere de toutes les pages du site.
class BasePage(ElementActions):
    def __init__(self, page: Page, base_url: str, timeout: int = 10) -> None:
        # Appelle le constructeur de _Context (via ElementActions) : garde page et timeout.
        super().__init__(page, timeout)
        # Adresse du site (ex. "https://onbricole.ca"), sans "/" final.
        self.base_url = base_url

    def open(self, path: str = "") -> None:
        # lstrip('/') evite un double "/" : "/login" et "login" donnent la meme URL.
        url = f"{self.base_url}/{path.lstrip('/')}"
        log.info("Ouverture de %s", url)
        # Le chargement d'une page peut etre long : delai triple par rapport aux elements.
        self.page.goto(url, timeout=self._timeout_ms * 3)

    @property
    def body_text(self) -> str:
        # Tout le texte visible de la page (utile pour chercher un message).
        return self.page.inner_text("body")
