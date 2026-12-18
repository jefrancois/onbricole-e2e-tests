"""Fixtures partagees : configuration, navigateurs, fabriques de pages, rapport et captures.

Memes fixtures que le projet Selenium. Un seul navigateur est lance pour la session ;
l'isolation se fait par contexte Playwright (equivalent d'un profil de navigateur neuf).

Deux niveaux d'isolation :
- ``public_site`` : contexte partage pour toute la session, reserve aux
  tests en lecture seule (chaque test recharge sa page par URL) ;
- ``fresh_site`` : contexte neuf par test, pour tout test qui modifie l'etat de la session.

Utilisateurs (partagent le contexte de ``fresh_site`` dans un meme test) :
- ``creer_utilisateur(role, courriel=None)`` -> ``Utilisateur`` (session fermee a la fin) ;
- ``connexion(courriel, mot_de_passe)`` -> ``PageFactory`` connectee ;
- ``deconnexion()`` -> ``LoginPage``.

En cas d'echec : capture d'ecran dans le rapport et trace Playwright dans
``reports/traces/<test>.zip`` (a ouvrir avec ``playwright show-trace`` ou trace.playwright.dev).
"""
# conftest.py est charge automatiquement par pytest : ses fixtures sont disponibles dans
# tous les tests du dossier sans import. Une fixture est une fonction qui prepare (et
# nettoie) une ressource ; un test la recoit en la nommant dans ses parametres.
# Les fonctions "pytest_xxx" sont des hooks : pytest les appelle a des moments precis.

# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# base64 : encode la capture d'ecran en texte pour l'integrer au rapport HTML.
import base64

# re : expressions regulieres, pour nettoyer les noms de fichiers.
import re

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

# Objets Playwright : navigateur, contexte (profil isole), onglet, et le demarreur.
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright

# Framework du projet.
from framework.pages.page_factory import PageFactory
from framework.pages.public_pages import HomePage, LoginPage, RegisterPage
from framework.utils.browser_factory import WINDOW, launch_browser

# Dossier des rapports : <projet>/reports (parent.parent remonte de tests/ au projet).
REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"
# Sous-dossier des traces Playwright ("/" sur un Path assemble les chemins).
TRACES_DIR = REPORTS_DIR / "traces"
# Une StashKey est une cle typee pour ranger des donnees dans le "stash" de pytest
# (un dictionnaire attache a la configuration ou a un test).
# Comptes crees pendant l'execution : (role, courriel, mot de passe), affiches a la fin.
UTILISATEURS_CREES = pytest.StashKey[list[tuple[str, str, str]]]()
# Rapport de la phase « call » de chaque test, pour savoir au teardown si le test a echoue.
RAPPORT_APPEL = pytest.StashKey[pytest.TestReport]()


# =============================================================================
# HOOKS : options de ligne de commande et personnalisation du rapport
# =============================================================================

def pytest_addoption(parser: pytest.Parser) -> None:
    # Ajoute l'option "pytest --browser firefox" (prioritaire sur BROWSER du .env).
    parser.addoption(
        "--browser", help="chrome | edge | chromium | firefox | webkit (ecrase BROWSER)"
    )
    # Ajoute "pytest --headed" : store_true = True si l'option est presente.
    parser.addoption("--headed", action="store_true", help="Navigateur avec interface")


def pytest_html_report_title(report) -> None:
    # Titre du rapport HTML (hook du plugin pytest-html).
    report.title = "On Bricole - Rapport de tests UI (Playwright)"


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
    meta["Outil"] = "Playwright"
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
@pytest.fixture(scope="session")
def _playwright() -> Iterator[Playwright]:
    # Demarre Playwright pour toute la session. Tout ce qui suit "yield" (ici la sortie
    # du "with") s'execute a la fin : Playwright est alors arrete proprement.
    with sync_playwright() as pw:
        yield pw


@pytest.fixture(scope="session")
def browser(_playwright: Playwright, settings: Settings) -> Iterator[Browser]:
    # Un seul navigateur pour toute la session (lancer un navigateur est lent).
    navigateur = launch_browser(_playwright, settings.browser, settings.headless)
    yield navigateur
    # Apres le dernier test : fermeture du navigateur.
    navigateur.close()


def _new_context(browser: Browser, settings: Settings) -> BrowserContext:
    # Un contexte = un profil de navigateur neuf (cookies et stockage vides).
    context = browser.new_context(viewport=WINDOW)
    # Delai par defaut de toutes les actions Playwright de ce contexte, en ms.
    context.set_default_timeout(settings.timeout * 1000)
    # Enregistre une trace (captures, DOM, code source) pour analyser un echec apres coup.
    context.tracing.start(screenshots=True, snapshots=True, sources=True)
    return context


def _test_failed(request: pytest.FixtureRequest) -> bool:
    # Rapport du test courant, range par pytest_runtest_makereport (en bas du fichier).
    rapport = request.node.stash.get(RAPPORT_APPEL, None)
    return rapport is not None and rapport.failed


def _trace_path(request: pytest.FixtureRequest) -> str:
    # Cree le dossier des traces s'il n'existe pas (parents=True : dossiers parents aussi).
    TRACES_DIR.mkdir(parents=True, exist_ok=True)
    # Nom du test rendu compatible avec un nom de fichier : tout caractere autre que
    # lettre, chiffre, "_", "." ou "-" est remplace par "_" (ex. "test_x[Paris-75001]").
    nom = re.sub(r"[^\w.-]+", "_", request.node.name)
    return str(TRACES_DIR / f"{nom}.zip")


@pytest.fixture
def page(browser: Browser, settings: Settings, request: pytest.FixtureRequest) -> Iterator[Page]:
    """Contexte neuf (cookies, stockage vides) pour un seul test."""
    # Sans scope : la fixture est recreee pour chaque test.
    context = _new_context(browser, settings)
    # Le test s'execute pendant ce yield, avec un onglet neuf.
    yield context.new_page()
    # Apres le test : la trace n'est enregistree que si le test a echoue (path=None
    # = trace jetee), puis le contexte est ferme.
    context.tracing.stop(path=_trace_path(request) if _test_failed(request) else None)
    context.close()


@pytest.fixture(scope="session")
def _public_page(browser: Browser, settings: Settings) -> Iterator[Page]:
    # Un seul onglet partage par tous les tests en lecture seule (plus rapide).
    context = _new_context(browser, settings)
    yield context.new_page()
    # Fin de session : arret de la trace sans l'enregistrer, fermeture du contexte.
    context.tracing.stop()
    context.close()


# --- fabriques de pages ----------------------------------------------
@pytest.fixture
def public_site(
    _public_page: Page, settings: Settings, request: pytest.FixtureRequest
) -> Iterator[PageFactory]:
    tracing = _public_page.context.tracing
    # Le contexte etant partage, on decoupe la trace en "morceaux" : un par test.
    tracing.start_chunk()
    yield PageFactory(_public_page, settings.base_url, settings.timeout)
    # Le morceau de trace n'est enregistre que si ce test a echoue.
    tracing.stop_chunk(path=_trace_path(request) if _test_failed(request) else None)


@pytest.fixture
def fresh_site(page: Page, settings: Settings) -> PageFactory:
    # Fabrique de pages sur un onglet neuf : pour les tests qui modifient la session.
    return PageFactory(page, settings.base_url, settings.timeout)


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
        # Meme fabrique, meme onglet : les pages ouvertes ensuite sont connectees.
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
    # Un test a 3 phases (setup, call, teardown) : seule "call" (le test lui-meme) compte.
    if report.when != "call":
        return
    # Range le rapport dans le test : les fixtures le liront au teardown (_test_failed).
    item.stash[RAPPORT_APPEL] = report
    if not report.failed:
        return
    # Cherche parmi les fixtures du test une Page, ou une PageFactory dont on prend
    # la page. next(..., None) renvoie la premiere trouvee, ou None s'il n'y en a pas.
    pw_page = next(
        (
            v.page if isinstance(v, PageFactory) else v
            for v in getattr(item, "funcargs", {}).values()
            if isinstance(v, Page | PageFactory)
        ),
        None,
    )
    # Pas d'onglet utilisable : pas de capture possible.
    if pw_page is None or pw_page.is_closed():
        return
    REPORTS_DIR.mkdir(exist_ok=True)
    # Capture d'ecran enregistree en PNG ; screenshot() renvoie aussi les octets de l'image.
    capture = pw_page.screenshot(path=str(REPORTS_DIR / f"{item.name}.png"))
    # Plugin pytest-html (None s'il n'est pas actif).
    pytest_html = item.config.pluginmanager.getplugin("html")
    if pytest_html is not None:
        # Ajoute au rapport HTML de ce test : l'image (encodee en base64) et l'URL.
        extras = getattr(report, "extras", [])
        extras.append(pytest_html.extras.image(base64.b64encode(capture).decode()))
        extras.append(pytest_html.extras.url(pw_page.url, name="URL au moment de l'echec"))
        report.extras = extras
