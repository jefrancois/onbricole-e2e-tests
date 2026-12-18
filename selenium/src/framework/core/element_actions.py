"""Actions Selenium (attentes explicites), decoupees en petites interfaces (ISP).

- ``Locating``    : trouver / lire des elements
- ``Interacting`` : agir sur des elements
- ``UrlAware``    : suivre l'URL courante
``ElementActions`` les assemble pour les pages et composants qui ont besoin des trois.
"""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# logging : messages de debogage (ex. "Clic sur ...").
import logging

# Exception levee par WebDriverWait quand une attente depasse le delai.
from selenium.common.exceptions import TimeoutException

# WebDriver : le navigateur pilote ; WebElement : un element HTML trouve dans la page.
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement

# expected_conditions (ec) : conditions toutes faites (visible, cliquable...).
from selenium.webdriver.support import expected_conditions as ec

# Select : manipule les listes deroulantes <select> ; WebDriverWait : attente explicite.
from selenium.webdriver.support.ui import Select, WebDriverWait

# Alias de type : un locator Selenium est un tuple (strategie, valeur),
# ex. (By.CSS_SELECTOR, "#email") ou (By.XPATH, "//button").
Locator = tuple[str, str]
# Logger nomme d'apres le module.
log = logging.getLogger(__name__)


# Classe de base commune (le "_" indique qu'elle est interne au module).
class _Context:
    def __init__(self, driver: WebDriver, timeout: int = 10) -> None:
        # Navigateur sur lequel toutes les actions sont faites.
        self.driver = driver
        # Objet d'attente reutilise partout : reessaie une condition jusqu'au delai.
        self._wait = WebDriverWait(driver, timeout)

    def _resolve(self, locator: Locator) -> Locator:
        """Point d'extension : les composants restreignent le locator a leur racine."""
        # Par defaut, le locator est utilise tel quel (BaseComponent redefinit cette methode).
        return locator


# --- Locating : trouver et lire des elements ---------------------------
class Locating(_Context):
    def find(self, locator: Locator) -> WebElement:
        # Attend que l'element soit present ET visible, puis le renvoie
        # (leve TimeoutException sinon).
        return self._wait.until(ec.visibility_of_element_located(self._resolve(locator)))

    def find_all(self, locator: Locator) -> list[WebElement]:
        # Tous les elements correspondants, presents maintenant (aucune attente).
        # *locator deballe le tuple : find_elements(By.CSS_SELECTOR, "...").
        return self.driver.find_elements(*self._resolve(locator))

    def is_visible(self, locator: Locator) -> bool:
        # Essaie de trouver l'element visible pendant le delai...
        try:
            self.find(locator)
        # ... et repond False au lieu de lever une erreur s'il n'apparait pas.
        except TimeoutException:
            return False
        return True

    def is_present(self, locator: Locator) -> bool:
        # Present dans la page (meme cache), verifie immediatement, sans attendre.
        return len(self.find_all(locator)) > 0

    def text_of(self, locator: Locator) -> str:
        # Texte visible de l'element.
        return self.find(locator).text

    def texts_of(self, locator: Locator) -> list[str]:
        # Textes de tous les elements correspondants, sans espaces autour,
        # en ignorant les textes vides.
        return [e.text.strip() for e in self.find_all(locator) if e.text.strip()]

    def attribute_of(self, locator: Locator, name: str) -> str | None:
        # Valeur d'un attribut HTML (ex. "href", "type") ; None s'il n'existe pas.
        return self.find(locator).get_attribute(name)

    def selected_text(self, locator: Locator) -> str:
        # Texte de l'option selectionnee d'un <select>.
        return Select(self.find(locator)).first_selected_option.text

    def option_texts(self, locator: Locator) -> list[str]:
        # Textes de toutes les options d'un <select>.
        return [o.text for o in Select(self.find(locator)).options]


# --- Interacting : agir sur des elements (herite de Locating pour find) ---
class Interacting(Locating):
    def click(self, locator: Locator) -> None:
        # Message visible seulement si le niveau de log est DEBUG.
        log.debug("Clic sur %s", locator)
        # Attend que l'element soit visible et actif (cliquable), puis clique.
        self._wait.until(ec.element_to_be_clickable(self._resolve(locator))).click()

    def type_text(self, locator: Locator, text: str) -> None:
        element = self.find(locator)
        # Vide le champ avant de saisir, pour ne pas ajouter au texte existant.
        element.clear()
        # Simule la frappe au clavier.
        element.send_keys(text)

    def scroll_into_view(self, locator: Locator) -> None:
        element = self.find(locator)
        # JavaScript : fait defiler la page pour centrer l'element, sans animation.
        # arguments[0] designe le premier parametre passe apres le script (element).
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center', behavior: 'instant'});", element
        )

    def select_by_text(self, locator: Locator, text: str) -> None:
        # Choisit l'option d'un <select> par son texte affiche.
        Select(self.find(locator)).select_by_visible_text(text)


# --- UrlAware : suivre l'URL courante -----------------------------------
class UrlAware(_Context):
    # @property : s'utilise comme un attribut (self.current_path, sans parentheses).
    @property
    def current_path(self) -> str:
        # Chemin de l'URL courante, sans domaine ni parametres (ex. "/login").
        return self.driver.execute_script("return location.pathname")

    def wait_for_path(self, path: str) -> None:
        # WebDriverWait accepte n'importe quelle fonction : la lambda recoit le driver (d)
        # et est reevaluee jusqu'a renvoyer True ou jusqu'au delai.
        self._wait.until(lambda d: d.execute_script("return location.pathname") == path)


# Heritage multiple : reunit les trois interfaces en une seule classe.
class ElementActions(Interacting, UrlAware):
    """Socle complet pour pages et composants."""
