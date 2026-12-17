"""Lancement des navigateurs Playwright.

Memes noms que le projet Selenium (``chrome``, ``firefox``, ``edge``), plus ``chromium`` et
``webkit`` propres a Playwright. ``chrome`` et ``edge`` utilisent les navigateurs installes sur
la machine ; ``chromium``, ``firefox`` et ``webkit`` ceux telecharges par ``playwright install``.

Pour ajouter un navigateur : l'enregistrer dans ``_BROWSERS``.
"""
from __future__ import annotations

from playwright.sync_api import Browser, Playwright

WINDOW = {"width": 1920, "height": 1080}

# nom -> (moteur Playwright, canal du navigateur installe ou None)
_BROWSERS: dict[str, tuple[str, str | None]] = {
    "chrome": ("chromium", "chrome"),
    "edge": ("chromium", "msedge"),
    "chromium": ("chromium", None),
    "firefox": ("firefox", None),
    "webkit": ("webkit", None),
}


def launch_browser(playwright: Playwright, browser: str, headless: bool = True) -> Browser:
    try:
        engine, channel = _BROWSERS[browser]
    except KeyError:
        raise ValueError(
            f"Navigateur '{browser}' non supporte. Choix : {tuple(_BROWSERS)}"
        ) from None
    return getattr(playwright, engine).launch(headless=headless, channel=channel)
