"""Fixtures partagees : configuration, drivers, fabriques de pages, rapport et captures.

Deux niveaux d'isolation :
- ``public_site`` : navigateur partage pour toute la session, reserve aux
  tests en lecture seule (chaque test recharge sa page par URL) ;
- ``fresh_site`` : navigateur neuf par test, pour tout test qui modifie l'etat de la session.

Utilisateurs (partagent le navigateur de ``fresh_site`` dans un meme test) :
- ``creer_utilisateur(role, courriel=None)`` -> ``Utilisateur`` (session fermee a la fin) ;
- ``connexion(courriel, mot_de_passe)`` -> ``PageFactory`` connectee ;
- ``deconnexion()`` -> ``LoginPage``.
"""
# conftest.py est charge automatiquement par pytest : ses fixtures sont disponibles dans
# tous les tests du dossier sans import. Une fixture est une fonction qui prepare (et
# nettoie) une ressource ; un test la recoit en la nommant dans ses parametres.
# Les fonctions "pytest_xxx" sont des hooks : pytest les appelle a des moments precis.

# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# Types de fonctions et de generateurs, pour les annotations.
from collections.abc import Callable, Iterator

# replace : copie d'une dataclass gelee avec certains champs modifies.
from dataclasses import replace

# Path : manipulation des chemins de fichiers, independante du systeme.
from pathlib import Path

import pytest

# Donnees de test (nom et mot de passe des comptes crees).
from expectations import MOT_DE_PASSE_PAR_DEFAUT, NOM_PAR_DEFAUT

# Code commun : configuration et utilisateurs.
from onbricole_shared.config import Settings
from onbricole_shared.utilisateurs import Utilisateur, courriel_genere

# WebDriver : le navigateur pilote par Selenium.
from selenium.webdriver.remote.webdriver import WebDriver

# Framework du projet.
from framework.pages.page_factory import PageFactory
from framework.pages.public_pages import HomePage, LoginPage, RegisterPage
from framework.utils.driver_factory import create_driver

# Dossier des rapports : <projet>/reports (parent.parent remonte de tests/ au projet).
REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"
# Une StashKey est une cle typee pour ranger des donnees dans le "stash" de pytest
# (un dictionnaire attache a la configuration ou a un test).
# Comptes crees pendant l'execution : (role, courriel, mot de passe), affiches a la fin.
UTILISATEURS_CREES = pytest.StashKey[list[tuple[str, str, str]]]()


# =============================================================================
# HOOKS : options de ligne de commande et personnalisation du rapport
# =============================================================================

def pytest_addoption(parser: pytest.Parser) -> None:
    # Ajoute l'option "pytest --browser firefox" (prioritaire sur BROWSER du .env).
    parser.addoption("--browser", help="chrome | firefox | edge (ecrase BROWSER)")
    # Ajoute "pytest --headed" : store_true = True si l'option est presente.
    parser.addoption("--headed", action="store_true", help="Navigateur avec interface")

#test ok juste un commentaire
def pytest_html_report_title(report) -> None:
    # Titre du rapport HTML (hook du plugin pytest-html).
    report.title = "On Bricole - Rapport de tests UI (Selenium)"


# tryfirst=True : ce hook passe avant celui de pytest-html, qui lit ensuite le chemin.
@pytest.hookimpl(tryfirst=True)
def pytest_cmdline_main(config: pytest.Config) -> None:
    """Rapport toujours dans <projet>/reports, meme si pytest est lance depuis la racine."""
    # Chemin donne par --html (None si l'option n'existe pas).
    htmlpath = getattr(config.option, "htmlpath", None)
    # Un chemin relatif est rattache au dossier du projet (rootpath) et non au
    # dossier courant.
    if htmlpath and not Path(htmlpath).is_absolute():
        config.option.htmlpath = str(config.rootpath / htmlpath)


def pytest_configure(config: pytest.Config) -> None:
    # Import local : pytest_metadata (installe avec pytest-html) n'est utile qu'ici.
    from pytest_metadata.plugin import metadata_key

    settings = Settings.from_env()
    # Tableau "Environment" en tete du rapport HTML : on y ajoute nos informations.
    meta = config.stash[metadata_key]
    meta["Outil"] = "Selenium"
    meta["URL testee"] = settings.base_url
    meta["Navigateur"] = config.getoption("--browser") or settings.browser
    # Liste vide, remplie par la fixture creer_utilisateur.
    config.stash[UTILISATEURS_CREES] = []


def pytest_terminal_summary(terminalreporter, exitstatus: int, config: pytest.Config) -> None:
    # En fin d'execution, affiche dans le terminal les comptes crees (pour les reutiliser).
    utilisateurs = config.stash.get(UTILISATEURS_CREES, [])
    if not utilisateurs:
        return
    terminalreporter.section(f"Utilisateurs crees ({len(utilisateurs)})")
    for role, courriel, mot_de_passe in utilisateurs:
        # {role:<12} : aligne le role a gauche sur 12 caracteres.
        terminalreporter.write_line(f"{role:<12} {courriel}  /  {mot_de_passe}")


def pytest_html_results_summary(prefix, summary, postfix, session) -> None:
    # Meme liste, ajoutee dans le resume du rapport HTML (liste <ul> de <li>).
    utilisateurs = session.config.stash.get(UTILISATEURS_CREES, [])
    if not utilisateurs:
        return
    lignes = "".join(
        f"<li>{role} : {courriel} / {mdp}</li>" for role, courriel, mdp in utilisateurs
    )
    prefix.append(f"<h3>Utilisateurs crees ({len(utilisateurs)})</h3><ul>{lignes}</ul>")


# --- configuration ----------------------------------------------------
# scope="session" : la fixture est creee une seule fois pour toute l'execution.
@pytest.fixture(scope="session")
def settings(request: pytest.FixtureRequest) -> Settings:
    # Reglages du .env / de l'environnement...
    base = Settings.from_env()
    # ... ecrases par les options de ligne de commande si elles sont donnees.
    browser = request.config.getoption("--browser") or base.browser
    headless = False if request.config.getoption("--headed") else base.headless
    # Settings est gele : replace() en renvoie une copie modifiee.
    return replace(base, browser=browser, headless=headless)


# --- navigateurs ------------------------------------------------------
# Sans scope : un navigateur neuf pour CHAQUE test qui utilise cette fixture.
@pytest.fixture
def driver(settings: Settings) -> Iterator[WebDriver]:
    drv = create_driver(settings.browser, settings.headless)
    # Le test s'execute pendant ce yield ; le code qui suit est le nettoyage.
    yield drv
    # Apres le test : fermeture du navigateur et du driver.
    drv.quit()


# scope="session" : un seul navigateur partage par tous les tests en lecture seule.
@pytest.fixture(scope="session")
def _public_driver(settings: Settings) -> Iterator[WebDriver]:
    drv = create_driver(settings.browser, settings.headless)
    yield drv
    # Fermeture apres le dernier test de la session.
    drv.quit()


# --- fabriques de pages ----------------------------------------------
@pytest.fixture
def public_site(_public_driver: WebDriver, settings: Settings) -> PageFactory:
    # Fabrique de pages sur le navigateur partage (tests en lecture seule, plus rapides).
    return PageFactory(_public_driver, settings.base_url, settings.timeout)


@pytest.fixture
def fresh_site(driver: WebDriver, settings: Settings) -> PageFactory:
    # Fabrique de pages sur un navigateur neuf : pour les tests qui modifient la session.
    return PageFactory(driver, settings.base_url, settings.timeout)


# --- utilisateurs -----------------------------------------------------
# Ces fixtures renvoient une FONCTION (fabrique) : le test l'appelle avec ses parametres.
@pytest.fixture
def creer_utilisateur(
    fresh_site: PageFactory, request: pytest.FixtureRequest
) -> Callable[..., Utilisateur]:
    """Cree un client ou un travailleur, puis ferme la session.

    Sans courriel, l'adresse est generee (``courriel_genere``). La validation du courriel
    sur yopmail n'est pas faite : yopmail bloque les navigateurs automatises (Cloudflare),
    et la connexion fonctionne sans validation.
    """

    # Fonction interne : elle "capture" fresh_site et request de la fixture.
    def _creer(role: str, courriel: str | None = None) -> Utilisateur:
        utilisateur = Utilisateur(courriel or courriel_genere(), MOT_DE_PASSE_PAR_DEFAUT)
        # *utilisateur deballe le tuple : sign_up(role, nom, courriel, mot_de_passe).
        fresh_site(RegisterPage).load().sign_up(role, NOM_PAR_DEFAUT, *utilisateur)
        # Memorise le compte pour l'afficher en fin d'execution.
        request.config.stash[UTILISATEURS_CREES].append((role, *utilisateur))
        # Deconnexion : le test repart d'une session fermee.
        fresh_site(HomePage).load().user_menu.log_out()
        return utilisateur

    return _creer


@pytest.fixture
def connexion(fresh_site: PageFactory) -> Callable[[str, str], PageFactory]:
    """Connecte l'utilisateur donne et renvoie la fabrique de pages du navigateur connecte."""

    def _connecter(courriel: str, mot_de_passe: str) -> PageFactory:
        fresh_site(LoginPage).load().log_in(courriel, mot_de_passe)
        # Meme fabrique, meme navigateur : les pages ouvertes ensuite sont connectees.
        return fresh_site

    return _connecter


@pytest.fixture
def deconnexion(fresh_site: PageFactory) -> Callable[[], LoginPage]:
    """Deconnecte l'utilisateur courant via le menu utilisateur."""

    def _deconnecter() -> LoginPage:
        fresh_site(HomePage).load().user_menu.log_out()
        # Apres deconnexion, le site est sur /login : on renvoie l'objet page correspondant.
        return fresh_site(LoginPage)

    return _deconnecter


# --- rapport ----------------------------------------------------------
# hookwrapper=True : le hook "entoure" celui de pytest ; le code apres "yield" s'execute
# une fois le rapport du test construit.
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    outcome = yield
    report = outcome.get_result()
    # Un test a 3 phases (setup, call, teardown) : on ne traite que l'echec du test
    # lui-meme ("call").
    if report.when != "call" or not report.failed:
        return
    # Cherche parmi les fixtures du test un WebDriver, ou une PageFactory dont on prend
    # le driver. next(..., None) renvoie le premier trouve, ou None s'il n'y en a pas.
    drv = next(
        (
            v.driver if isinstance(v, PageFactory) else v
            for v in getattr(item, "funcargs", {}).values()
            if isinstance(v, WebDriver | PageFactory)
        ),
        None,
    )
    # Pas de navigateur : pas de capture possible.
    if drv is None:
        return
    REPORTS_DIR.mkdir(exist_ok=True)
    # Capture d'ecran enregistree en PNG dans reports/.
    drv.save_screenshot(str(REPORTS_DIR / f"{item.name}.png"))
    # Plugin pytest-html (None s'il n'est pas actif).
    pytest_html = item.config.pluginmanager.getplugin("html")
    if pytest_html is not None:
        # Ajoute au rapport HTML de ce test : l'image (en base64) et l'URL de l'echec.
        extras = getattr(report, "extras", [])
        extras.append(pytest_html.extras.image(drv.get_screenshot_as_base64()))
        extras.append(pytest_html.extras.url(drv.current_url, name="URL au moment de l'echec"))
        report.extras = extras
