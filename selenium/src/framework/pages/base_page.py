"""Page de base : ajoute a ElementActions la notion d'URL (ouverture d'une page)."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# logging : trace des pages ouvertes ("Ouverture de ...").
import logging

# WebDriver : le navigateur pilote par Selenium.
from selenium.webdriver.remote.webdriver import WebDriver

# Socle des actions (find, click...) et alias de type Locator.
from framework.core.element_actions import ElementActions, Locator

# Noms exportes par "from framework.pages.base_page import *". Locator est reexporte
# pour que les pages puissent l'importer d'ici.
__all__ = ["BasePage", "Locator"]

# Logger nomme d'apres le module.
log = logging.getLogger(__name__)


# Classe mere de toutes les pages du site.
class BasePage(ElementActions):
    def __init__(self, driver: WebDriver, base_url: str, timeout: int = 10) -> None:
        # Appelle le constructeur de _Context (via ElementActions) : garde driver et attente.
        super().__init__(driver, timeout)
        # Adresse du site (ex. "https://onbricole.ca"), sans "/" final.
        self.base_url = base_url

    def open(self, path: str = "") -> None:
        # lstrip('/') evite un double "/" : "/login" et "login" donnent la meme URL.
        url = f"{self.base_url}/{path.lstrip('/')}"
        log.info("Ouverture de %s", url)
        # get() charge l'URL et attend la fin du chargement de la page.
        self.driver.get(url)

    @property
    def body_text(self) -> str:
        # Tout le texte visible de la page (utile pour chercher un message).
        return self.driver.find_element("tag name", "body").text
