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
from __future__ import annotations

import base64
import re
from collections.abc import Callable, Iterator
from dataclasses import replace
from pathlib import Path

import pytest
from expectations import MOT_DE_PASSE_PAR_DEFAUT, NOM_PAR_DEFAUT
from onbricole_shared.config import Settings
from onbricole_shared.utilisateurs import Utilisateur, courriel_genere
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright

from framework.pages.page_factory import PageFactory
from framework.pages.public_pages import HomePage, LoginPage, RegisterPage
from framework.utils.browser_factory import WINDOW, launch_browser

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"
TRACES_DIR = REPORTS_DIR / "traces"
# Comptes crees pendant l'execution : (role, courriel, mot de passe), affiches a la fin.
UTILISATEURS_CREES = pytest.StashKey[list[tuple[str, str, str]]]()
# Rapport de la phase « call » de chaque test, pour savoir au teardown si le test a echoue.
RAPPORT_APPEL = pytest.StashKey[pytest.TestReport]()


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--browser", help="chrome | edge | chromium | firefox | webkit (ecrase BROWSER)"
    )
    parser.addoption("--headed", action="store_true", help="Navigateur avec interface")


def pytest_html_report_title(report) -> None:
    report.title = "On Bricole - Rapport de tests UI (Playwright)"


@pytest.hookimpl(tryfirst=True)
def pytest_cmdline_main(config: pytest.Config) -> None:
    """Rapport toujours dans <projet>/reports, meme si pytest est lance depuis la racine."""
    htmlpath = getattr(config.option, "htmlpath", None)
    if htmlpath and not Path(htmlpath).is_absolute():
        config.option.htmlpath = str(config.rootpath / htmlpath)


def pytest_configure(config: pytest.Config) -> None:
    from pytest_metadata.plugin import metadata_key

    settings = Settings.from_env()
    meta = config.stash[metadata_key]
    meta["Outil"] = "Playwright"
    meta["URL testee"] = settings.base_url
    meta["Navigateur"] = config.getoption("--browser") or settings.browser
    config.stash[UTILISATEURS_CREES] = []


def pytest_terminal_summary(terminalreporter, exitstatus: int, config: pytest.Config) -> None:
    utilisateurs = config.stash.get(UTILISATEURS_CREES, [])
    if not utilisateurs:
        return
    terminalreporter.section(f"Utilisateurs crees ({len(utilisateurs)})")
    for role, courriel, mot_de_passe in utilisateurs:
        terminalreporter.write_line(f"{role:<12} {courriel}  /  {mot_de_passe}")


def pytest_html_results_summary(prefix, summary, postfix, session) -> None:
    utilisateurs = session.config.stash.get(UTILISATEURS_CREES, [])
    if not utilisateurs:
        return
    lignes = "".join(
        f"<li>{role} : {courriel} / {mdp}</li>" for role, courriel, mdp in utilisateurs
    )
    prefix.append(f"<h3>Utilisateurs crees ({len(utilisateurs)})</h3><ul>{lignes}</ul>")


# --- configuration ----------------------------------------------------
@pytest.fixture(scope="session")
def settings(request: pytest.FixtureRequest) -> Settings:
    base = Settings.from_env()
    browser = request.config.getoption("--browser") or base.browser
    headless = False if request.config.getoption("--headed") else base.headless
    return replace(base, browser=browser, headless=headless)


# --- navigateurs ------------------------------------------------------
@pytest.fixture(scope="session")
def _playwright() -> Iterator[Playwright]:
    with sync_playwright() as pw:
        yield pw


@pytest.fixture(scope="session")
def browser(_playwright: Playwright, settings: Settings) -> Iterator[Browser]:
    navigateur = launch_browser(_playwright, settings.browser, settings.headless)
    yield navigateur
    navigateur.close()


def _new_context(browser: Browser, settings: Settings) -> BrowserContext:
    context = browser.new_context(viewport=WINDOW)
    context.set_default_timeout(settings.timeout * 1000)
    context.tracing.start(screenshots=True, snapshots=True, sources=True)
    return context


def _test_failed(request: pytest.FixtureRequest) -> bool:
    rapport = request.node.stash.get(RAPPORT_APPEL, None)
    return rapport is not None and rapport.failed


def _trace_path(request: pytest.FixtureRequest) -> str:
    TRACES_DIR.mkdir(parents=True, exist_ok=True)
    nom = re.sub(r"[^\w.-]+", "_", request.node.name)
    return str(TRACES_DIR / f"{nom}.zip")


@pytest.fixture
def page(browser: Browser, settings: Settings, request: pytest.FixtureRequest) -> Iterator[Page]:
    """Contexte neuf (cookies, stockage vides) pour un seul test."""
    context = _new_context(browser, settings)
    yield context.new_page()
    context.tracing.stop(path=_trace_path(request) if _test_failed(request) else None)
    context.close()


@pytest.fixture(scope="session")
def _public_page(browser: Browser, settings: Settings) -> Iterator[Page]:
    context = _new_context(browser, settings)
    yield context.new_page()
    context.tracing.stop()
    context.close()


# --- fabriques de pages ----------------------------------------------
@pytest.fixture
def public_site(
    _public_page: Page, settings: Settings, request: pytest.FixtureRequest
) -> Iterator[PageFactory]:
    tracing = _public_page.context.tracing
    tracing.start_chunk()
    yield PageFactory(_public_page, settings.base_url, settings.timeout)
    tracing.stop_chunk(path=_trace_path(request) if _test_failed(request) else None)


@pytest.fixture
def fresh_site(page: Page, settings: Settings) -> PageFactory:
    return PageFactory(page, settings.base_url, settings.timeout)


# --- utilisateurs -----------------------------------------------------
@pytest.fixture
def creer_utilisateur(
    fresh_site: PageFactory, request: pytest.FixtureRequest
) -> Callable[..., Utilisateur]:
    """Cree un client ou un travailleur, puis ferme la session.

    Sans courriel, l'adresse est generee (``courriel_genere``). La validation du courriel
    sur yopmail n'est pas faite : yopmail bloque les navigateurs automatises (Cloudflare),
    et la connexion fonctionne sans validation.
    """

    def _creer(role: str, courriel: str | None = None) -> Utilisateur:
        utilisateur = Utilisateur(courriel or courriel_genere(), MOT_DE_PASSE_PAR_DEFAUT)
        fresh_site(RegisterPage).load().sign_up(role, NOM_PAR_DEFAUT, *utilisateur)
        request.config.stash[UTILISATEURS_CREES].append((role, *utilisateur))
        fresh_site(HomePage).load().user_menu.log_out()
        return utilisateur

    return _creer


@pytest.fixture
def connexion(fresh_site: PageFactory) -> Callable[[str, str], PageFactory]:
    """Connecte l'utilisateur donne et renvoie la fabrique de pages du navigateur connecte."""

    def _connecter(courriel: str, mot_de_passe: str) -> PageFactory:
        fresh_site(LoginPage).load().log_in(courriel, mot_de_passe)
        return fresh_site

    return _connecter


@pytest.fixture
def deconnexion(fresh_site: PageFactory) -> Callable[[], LoginPage]:
    """Deconnecte l'utilisateur courant via le menu utilisateur."""

    def _deconnecter() -> LoginPage:
        fresh_site(HomePage).load().user_menu.log_out()
        return fresh_site(LoginPage)

    return _deconnecter


# --- rapport ----------------------------------------------------------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call":
        return
    item.stash[RAPPORT_APPEL] = report
    if not report.failed:
        return
    pw_page = next(
        (
            v.page if isinstance(v, PageFactory) else v
            for v in getattr(item, "funcargs", {}).values()
            if isinstance(v, Page | PageFactory)
        ),
        None,
    )
    if pw_page is None or pw_page.is_closed():
        return
    REPORTS_DIR.mkdir(exist_ok=True)
    capture = pw_page.screenshot(path=str(REPORTS_DIR / f"{item.name}.png"))
    pytest_html = item.config.pluginmanager.getplugin("html")
    if pytest_html is not None:
        extras = getattr(report, "extras", [])
        extras.append(pytest_html.extras.image(base64.b64encode(capture).decode()))
        extras.append(pytest_html.extras.url(pw_page.url, name="URL au moment de l'echec"))
        report.extras = extras
