"""Configuration centralisee commune aux deux projets, lue depuis l'environnement.

Le fichier .env optionnel est cherche en remontant les dossiers (il vit a la racine du depot).
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    base_url: str
    browser: str
    headless: bool
    timeout: int

    @classmethod
    def from_env(cls) -> Settings:
        return cls(
            base_url=os.getenv("BASE_URL", "https://onbricole.ca").rstrip("/"),
            browser=os.getenv("BROWSER", "chrome").lower(),
            headless=os.getenv("HEADLESS", "true").lower() in {"1", "true", "yes"},
            timeout=int(os.getenv("TIMEOUT", "10")),
        )
