"""Actions Playwright, decoupees en petites interfaces (ISP).

- ``Locating``    : trouver / lire des elements
- ``Interacting`` : agir sur des elements
- ``UrlAware``    : suivre l'URL courante
``ElementActions`` les assemble pour les pages et composants qui ont besoin des trois.

Memes methodes que la version Selenium. Un locator est une chaine : selecteur CSS, ou XPath
s'il commence par ``//``. Comme ``find_element`` de Selenium, on agit sur le premier element
trouve (``.first``). Playwright attend lui-meme qu'un element soit pret avant d'agir.
"""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# logging : messages de debogage (ex. "Clic sur ...").
import logging

# time : horloge pour calculer la date limite d'une attente.
import time

# Callable : type "fonction" utilise dans les annotations.
from collections.abc import Callable

# Le Locator de Playwright est renomme PwLocator pour ne pas le confondre avec
# notre alias Locator (une simple chaine), defini plus bas.
from playwright.sync_api import Locator as PwLocator

# Page : un onglet du navigateur, point d'entree de toutes les actions Playwright.
from playwright.sync_api import Page

# Exception levee par Playwright quand une attente depasse le delai.
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

# Alias de type : dans ce framework, un locator est une chaine (CSS ou XPath).
Locator = str
# Logger nomme d'apres le module (framework.core.element_actions).
log = logging.getLogger(__name__)


# Classe de base commune (le "_" indique qu'elle est interne au module).
# Elle garde la page et le delai, et fournit les outils de base aux autres classes.
class _Context:
    def __init__(self, page: Page, timeout: int = 10) -> None:
        # Onglet Playwright sur lequel toutes les actions sont faites.
        self.page = page
        # Playwright compte en millisecondes, la configuration en secondes.
        self._timeout_ms = timeout * 1000

    def _resolve(self, locator: Locator) -> Locator:
        """Point d'extension : les composants restreignent le locator a leur racine."""
        # Par defaut, le locator est utilise tel quel (BaseComponent redefinit cette methode).
        return locator

    def _locate(self, locator: Locator) -> PwLocator:
        # .first : on ne garde que le premier element trouve, comme find_element de Selenium.
        # Un locator Playwright est "paresseux" : rien n'est cherche avant la premiere action.
        return self.page.locator(self._resolve(locator)).first

    def wait_until(self, condition: Callable[[], bool], message: str = "") -> None:
        """Attend qu'une condition devienne vraie (equivalent de ``WebDriverWait.until``)."""
        # Heure limite : maintenant + delai. monotonic() ne recule jamais (contrairement
        # a l'heure systeme), ce qui la rend fiable pour mesurer une duree.
        deadline = time.monotonic() + self._timeout_ms / 1000
        # On reevalue la condition tant qu'elle est fausse...
        while not condition():
            # ... et on abandonne avec une erreur si le delai est depasse.
            if time.monotonic() > deadline:
                raise PlaywrightTimeoutError(message or "Condition non remplie a temps")
            # Pause de 100 ms entre deux essais (sans bloquer la boucle de Playwright).
            self.page.wait_for_timeout(100)


# --- Locating : trouver et lire des elements ---------------------------
class Locating(_Context):
    def find(self, locator: Locator) -> PwLocator:
        # Premier element correspondant au locator...
        element = self._locate(locator)
        # ... dont on attend qu'il soit visible (leve PlaywrightTimeoutError sinon).
        element.wait_for(state="visible", timeout=self._timeout_ms)
        return element

    def find_all(self, locator: Locator) -> list[PwLocator]:
        # Tous les elements correspondants, presents maintenant (aucune attente).
        return self.page.locator(self._resolve(locator)).all()

    def is_visible(self, locator: Locator) -> bool:
        # Essaie de trouver l'element visible pendant le delai...
        try:
            self.find(locator)
        # ... et repond False au lieu de lever une erreur s'il n'apparait pas.
        except PlaywrightTimeoutError:
            return False
        return True

    def is_present(self, locator: Locator) -> bool:
        # Present dans la page (meme cache), verifie immediatement, sans attendre.
        return self.page.locator(self._resolve(locator)).count() > 0

    def text_of(self, locator: Locator) -> str:
        # Texte visible de l'element (comme element.text en Selenium).
        return self.find(locator).inner_text()

    def texts_of(self, locator: Locator) -> list[str]:
        # Textes de tous les elements correspondants, sans espaces autour,
        # en ignorant les textes vides.
        return [t.strip() for t in self.page.locator(self._resolve(locator)).all_inner_texts()
                if t.strip()]

    def attribute_of(self, locator: Locator, name: str) -> str | None:
        # Valeur d'un attribut HTML (ex. "href", "type") ; None s'il n'existe pas.
        return self.find(locator).get_attribute(name)

    def selected_text(self, locator: Locator) -> str:
        # Execute du JavaScript sur un <select> : texte de l'option selectionnee,
        # ou '' si aucune (?. et ?? evitent une erreur quand selectedIndex vaut -1).
        return self.find(locator).evaluate("s => s.options[s.selectedIndex]?.text ?? ''")

    def option_texts(self, locator: Locator) -> list[str]:
        # JavaScript : liste des textes de toutes les options d'un <select>.
        return self.find(locator).evaluate("s => [...s.options].map(o => o.text)")


# --- Interacting : agir sur des elements (herite de Locating pour find) ---
class Interacting(Locating):
    def click(self, locator: Locator) -> None:
        # Message visible seulement si le niveau de log est DEBUG.
        log.debug("Clic sur %s", locator)
        # Playwright attend seul que l'element soit visible, stable et cliquable.
        self._locate(locator).click(timeout=self._timeout_ms)

    def type_text(self, locator: Locator, text: str) -> None:
        # fill() vide le champ puis saisit le texte (comme clear() + send_keys() en Selenium).
        self.find(locator).fill(text, timeout=self._timeout_ms)

    def scroll_into_view(self, locator: Locator) -> None:
        # JavaScript : fait defiler la page pour centrer l'element, sans animation.
        self.find(locator).evaluate(
            "e => e.scrollIntoView({block: 'center', behavior: 'instant'})"
        )

    def select_by_text(self, locator: Locator, text: str) -> None:
        # Choisit l'option d'un <select> par son texte affiche (label).
        self.find(locator).select_option(label=text, timeout=self._timeout_ms)


# --- UrlAware : suivre l'URL courante -----------------------------------
class UrlAware(_Context):
    # @property : s'utilise comme un attribut (self.current_path, sans parentheses).
    @property
    def current_path(self) -> str:
        # Chemin de l'URL courante, sans domaine ni parametres (ex. "/login").
        return self.page.evaluate("location.pathname")

    def wait_for_path(self, path: str) -> None:
        # Attend que le navigateur soit sur le chemin donne. La fonction JavaScript est
        # reevaluee jusqu'a renvoyer true ; arg=path lui est passe en parametre p.
        self.page.wait_for_function(
            "p => location.pathname === p", arg=path, timeout=self._timeout_ms
        )


# Heritage multiple : reunit les trois interfaces en une seule classe.
class ElementActions(Interacting, UrlAware):
    """Socle complet pour pages et composants."""
