"""Page du site : compose les sections communes (en-tete, menus, pied de page).

Les composants sont injectables (parametres nommes) et construits par defaut sinon.
"""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# By : strategies de recherche Selenium ; WebDriver : le navigateur pilote.
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

# Composants presents sur toutes les pages.
from framework.components.layout import Footer, Header, LanguageSwitcher
from framework.components.menus import NotificationsMenu, UserMenu

# Classe mere : ouverture d'une URL.
from framework.pages.base_page import BasePage


class SitePage(BasePage):
    # Chemin de la page ; chaque sous-classe le redefinit (ex. "/faq").
    path = "/"
    # Titre principal de la page, attendu pour considerer la page comme chargee.
    _HEADING = (By.CSS_SELECTOR, "h1")

    def __init__(
        self,
        driver: WebDriver,
        base_url: str,
        timeout: int = 10,
        # "*" : les parametres suivants doivent etre donnes par leur nom (header=...).
        *,
        # Chaque composant peut etre fourni de l'exterieur (ex. un faux composant pour
        # un test) ; None par defaut = on construit le vrai composant.
        header: Header | None = None,
        footer: Footer | None = None,
        user_menu: UserMenu | None = None,
        notifications: NotificationsMenu | None = None,
        language: LanguageSwitcher | None = None,
    ) -> None:
        # Initialise BasePage (driver, base_url, timeout).
        super().__init__(driver, base_url, timeout)
        # "x or Y(...)" : utilise le composant fourni, sinon en cree un.
        self.header = header or Header(driver, timeout)
        self.footer = footer or Footer(driver, timeout)
        self.user_menu = user_menu or UserMenu(driver, timeout)
        self.notifications = notifications or NotificationsMenu(driver, timeout)
        self.language = language or LanguageSwitcher(driver, timeout)

    def load(self):
        # Ouvre l'URL de la page...
        self.open(self.path)
        # ... et attend que son titre <h1> soit visible.
        self.find(self._HEADING)
        # Renvoie la page elle-meme pour enchainer : site(HomePage).load().heading
        return self

    @property
    def title(self) -> str:
        # Titre de l'onglet (balise <title>).
        return self.driver.title

    @property
    def heading(self) -> str:
        # Texte du titre principal <h1>.
        return self.text_of(self._HEADING)
