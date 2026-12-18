"""Pages publiques (sans connexion) du site On Bricole."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# By : strategies de recherche Selenium ; WebDriver : le navigateur pilote.
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

# Formulaire courriel / mot de passe, partage par connexion et inscription.
from framework.components.auth_form import AuthForm

# Classe mere : page du site avec en-tete, menus, pied de page.
from framework.pages.site_page import SitePage


# Chaque classe represente une page : "path" donne son URL, les constantes "_XXX" ses
# elements, et les methodes ce qu'on peut y faire ou y verifier.
# --- Accueil -------------------------------------------------------------
class HomePage(SitePage):
    path = "/"

    # Cartes de categorie : liens dont le href commence par (^=) "/recherche?categorie=".
    _CATEGORY_CARDS = (By.CSS_SELECTOR, "a[href^='/recherche?categorie=']")

    def category_card_count(self) -> int:
        # Nombre de cartes de categorie affichees.
        return len(self.find_all(self._CATEGORY_CARDS))


# --- Pages sans comportement particulier : seul leur chemin change -----
class AboutPage(SitePage):
    path = "/a-propos"


# --- FAQ -----------------------------------------------------------------
class FaqPage(SitePage):
    path = "/faq"

    # Chaque question est un bouton qui porte l'attribut aria-expanded (ouvert/ferme).
    _QUESTIONS = (By.CSS_SELECTOR, "main button[aria-expanded]")

    def question_count(self) -> int:
        return len(self.find_all(self._QUESTIONS))

    def toggle_question(self, index: int) -> None:
        # Clique la question numero "index" (0 = la premiere) pour l'ouvrir ou la fermer.
        self.find_all(self._QUESTIONS)[index].click()

    def is_question_open(self, index: int) -> bool:
        # aria-expanded="true" : la reponse de la question est affichee.
        return self.find_all(self._QUESTIONS)[index].get_attribute("aria-expanded") == "true"


class PricingPage(SitePage):
    path = "/tarifs"


class GuidePage(SitePage):
    path = "/guide"


# --- Contact -------------------------------------------------------------
class ContactPage(SitePage):
    path = "/contact"

    # Expression generatrice : construit un tuple de 5 locators, un par champ
    # du formulaire (nom, courriel, sujet, message, bouton d'envoi).
    _FIELDS = tuple(
        (By.CSS_SELECTOR, f"main form {sel}")
        for sel in ("#name", "#email", "#subject", "#message", "button[type='submit']")
    )

    def has_form(self) -> bool:
        # all() : True seulement si TOUS les champs sont visibles.
        return all(self.is_visible(field) for field in self._FIELDS)


# --- Recherche de boulots ------------------------------------------------
class SearchPage(SitePage):
    """Boulots ouverts."""

    path = "/recherche"

    # Champ de recherche par mot-cle (placeholder commencant par "Mot-clé").
    _KEYWORD = (By.CSS_SELECTOR, "main input[placeholder^='Mot-clé']")

    def has_search_form(self) -> bool:
        return self.is_visible(self._KEYWORD)


# --- Recherche de travailleurs ------------------------------------------
class WorkersPage(SitePage):
    path = "/travailleurs"

    # Champ de localisation (aria-label commencant par "Ville ou code postal").
    _LOCATION = (By.CSS_SELECTOR, "main input[aria-label^='Ville ou code postal']")

    def has_search_form(self) -> bool:
        return self.is_visible(self._LOCATION)


# --- Base des pages de connexion et d'inscription -----------------------
class _AuthPage(SitePage):
    """Pages portant un formulaire email / mot de passe."""

    def __init__(
        self, driver: WebDriver, base_url: str, timeout: int = 10, *,
        # **components : recupere les autres composants nommes (header=..., etc.)
        # pour les transmettre tels quels a SitePage.
        form: AuthForm | None = None, **components,
    ) -> None:
        super().__init__(driver, base_url, timeout, **components)
        # Formulaire fourni, sinon construit par defaut.
        self.form = form or AuthForm(driver, timeout)


# Exception propre au framework : distingue une connexion ratee d'un test en echec.
class LoginError(RuntimeError):
    """La page de connexion n'a pas atteint l'etat attendu (pas une assertion de test)."""


# --- Connexion -----------------------------------------------------------
class LoginPage(_AuthPage):
    path = "/login"

    def log_in(self, email: str, password: str) -> None:
        """Se connecte et attend que la session soit etablie (avatar visible)."""
        self.form.fill_credentials(email, password)
        self.form.submit()
        # is_logged_in() attend l'avatar jusqu'au delai ; s'il n'apparait pas, on arrete.
        if not self.user_menu.is_logged_in():
            raise LoginError("Connexion echouee : le menu utilisateur n'apparait pas")


# Exception propre au framework pour une inscription ratee.
class RegisterError(RuntimeError):
    """L'inscription n'a pas atteint l'etat attendu (pas une assertion de test)."""


# --- Inscription ---------------------------------------------------------
class RegisterPage(_AuthPage):
    path = "/register"

    # Role (nom utilise dans les tests) -> texte du bouton correspondant sur le site.
    ROLES = {"client": "Trouver un travailleur", "travailleur": "Offrir mes services"}

    _NAME = (By.CSS_SELECTOR, "form #name")                     # champ du nom
    _TERMS = (By.CSS_SELECTOR, "form input[type='checkbox']")   # case des conditions

    @staticmethod
    def _role_button(role: str) -> tuple[str, str]:
        # XPath du bouton de <form> qui contient le texte du role.
        return (By.XPATH, f"//form//button[contains(., '{RegisterPage.ROLES[role]}')]")

    def choose_role(self, role: str) -> None:
        # Refuse un role inconnu avec un message clair.
        if role not in self.ROLES:
            raise ValueError(f"Role '{role}' inconnu. Choix : {tuple(self.ROLES)}")
        button = self._role_button(role)
        self.click(button)
        # Attend que le bouton soit marque comme selectionne (aria-pressed="true").
        self._wait.until(lambda _: self.attribute_of(button, "aria-pressed") == "true")

    def sign_up(self, role: str, name: str, email: str, password: str) -> None:
        """Cree le compte et attend que la session soit ouverte (avatar visible)."""
        self.choose_role(role)
        self.type_text(self._NAME, name)
        self.form.fill_credentials(email, password)
        # Coche les conditions seulement si elles ne le sont pas deja
        # (is_selected() : etat coche d'une case en Selenium).
        if not self.find(self._TERMS).is_selected():
            self.click(self._TERMS)
        self.form.submit()
        # Apres inscription, le site connecte directement : l'avatar doit apparaitre.
        if not self.user_menu.is_logged_in():
            raise RegisterError(f"Inscription echouee pour {email} : aucune session ouverte")
