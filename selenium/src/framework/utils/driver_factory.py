"""Creation des WebDriver (Selenium Manager telecharge les drivers automatiquement).

Pour ajouter un navigateur : ecrire un constructeur et l'enregistrer dans ``_BUILDERS``.
"""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# Callable : type "fonction" utilise dans les annotations.
from collections.abc import Callable

# webdriver : classes Chrome, Edge, Firefox et leurs options.
from selenium import webdriver

# WebDriver : type commun a tous les navigateurs pilotes.
from selenium.webdriver.remote.webdriver import WebDriver

# Taille de la fenetre (largeur, hauteur).
_WINDOW = (1920, 1080)


# Options communes a Chrome et Edge (tous deux bases sur Chromium).
def _chromium(options: webdriver.ChromeOptions | webdriver.EdgeOptions, headless: bool):
    if headless:
        # Nouveau mode sans fenetre de Chromium (plus fidele que l'ancien "--headless").
        options.add_argument("--headless=new")
    # En headless, la fenetre par defaut est petite : on fixe sa taille explicitement.
    options.add_argument(f"--window-size={_WINDOW[0]},{_WINDOW[1]}")
    return options


# Un constructeur par navigateur : recoit headless, renvoie un navigateur lance.
def _chrome(headless: bool) -> WebDriver:
    return webdriver.Chrome(options=_chromium(webdriver.ChromeOptions(), headless))


def _edge(headless: bool) -> WebDriver:
    return webdriver.Edge(options=_chromium(webdriver.EdgeOptions(), headless))


def _firefox(headless: bool) -> WebDriver:
    # Firefox a ses propres options, avec une syntaxe differente de Chromium.
    options = webdriver.FirefoxOptions()
    if headless:
        options.add_argument("-headless")
    options.add_argument(f"--width={_WINDOW[0]}")
    options.add_argument(f"--height={_WINDOW[1]}")
    return webdriver.Firefox(options=options)


# Registre : nom du navigateur (valeur de BROWSER) -> fonction qui le construit.
_BUILDERS: dict[str, Callable[[bool], WebDriver]] = {
    "chrome": _chrome,
    "firefox": _firefox,
    "edge": _edge,
}


def create_driver(browser: str, headless: bool = True) -> WebDriver:
    try:
        # Recupere la fonction de construction correspondant au nom.
        builder = _BUILDERS[browser]
    except KeyError:
        # Nom inconnu : message clair avec la liste des choix possibles.
        # "from None" masque la KeyError d'origine dans la trace d'erreur.
        raise ValueError(
            f"Navigateur '{browser}' non supporte. Choix : {tuple(_BUILDERS)}"
        ) from None
    # Appelle la fonction : le navigateur est lance ici.
    return builder(headless)
