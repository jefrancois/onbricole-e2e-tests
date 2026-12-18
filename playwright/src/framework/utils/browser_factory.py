"""Lancement des navigateurs Playwright.

Memes noms que le projet Selenium (``chrome``, ``firefox``, ``edge``), plus ``chromium`` et
``webkit`` propres a Playwright. ``chrome`` et ``edge`` utilisent les navigateurs installes sur
la machine ; ``chromium``, ``firefox`` et ``webkit`` ceux telecharges par ``playwright install``.

Pour ajouter un navigateur : l'enregistrer dans ``_BROWSERS``.
"""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# Browser : un navigateur lance ; Playwright : l'objet racine qui sait les lancer.
from playwright.sync_api import Browser, Playwright

# Taille de la fenetre (format attendu par Playwright pour "viewport").
WINDOW = {"width": 1920, "height": 1080}

# nom -> (moteur Playwright, canal du navigateur installe ou None)
# Le "canal" designe un navigateur deja installe sur la machine (Chrome, Edge) ;
# None = la version telechargee par "playwright install".
_BROWSERS: dict[str, tuple[str, str | None]] = {
    "chrome": ("chromium", "chrome"),
    "edge": ("chromium", "msedge"),
    "chromium": ("chromium", None),
    "firefox": ("firefox", None),
    "webkit": ("webkit", None),   # moteur de Safari
}


def launch_browser(playwright: Playwright, browser: str, headless: bool = True) -> Browser:
    try:
        # Deballe le tuple : ex. "edge" -> engine="chromium", channel="msedge".
        engine, channel = _BROWSERS[browser]
    except KeyError:
        # Nom inconnu : message clair avec la liste des choix possibles.
        # "from None" masque la KeyError d'origine dans la trace d'erreur.
        raise ValueError(
            f"Navigateur '{browser}' non supporte. Choix : {tuple(_BROWSERS)}"
        ) from None
    # getattr(playwright, "chromium") equivaut a playwright.chromium : on choisit
    # le moteur par son nom, puis on lance le navigateur.
    return getattr(playwright, engine).launch(headless=headless, channel=channel)
