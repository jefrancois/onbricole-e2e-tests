"""Configuration centralisee commune aux deux projets, lue depuis l'environnement.

Le fichier .env optionnel est cherche en remontant les dossiers (il vit a la racine du depot).
"""
# Permet d'ecrire les annotations de type modernes (ex. "-> Settings") sans guillemets.
from __future__ import annotations

# os : lecture des variables d'environnement (os.getenv).
import os

# dataclass : genere automatiquement __init__, __repr__, __eq__ a partir des champs.
from dataclasses import dataclass

# python-dotenv : charge le fichier .env dans les variables d'environnement.
from dotenv import load_dotenv

# Execute une seule fois, a l'import du module : les valeurs du .env deviennent visibles
# par os.getenv. Une variable deja definie (ex. dans la CI) n'est PAS ecrasee par le .env.
load_dotenv()


# frozen=True : l'objet est immuable, on ne peut pas modifier un reglage apres sa creation.
@dataclass(frozen=True)
class Settings:
    # Les 4 reglages du framework (un champ = une variable d'environnement).
    base_url: str    # adresse du site teste, sans "/" final
    browser: str     # nom du navigateur, en minuscules
    headless: bool   # True = navigateur sans fenetre
    timeout: int     # attente maximale des elements, en secondes

    # Constructeur alternatif : Settings.from_env() construit l'objet depuis l'environnement.
    @classmethod
    def from_env(cls) -> Settings:
        return cls(
            # Valeur par defaut si BASE_URL est absente ; rstrip("/") retire le "/" final
            # pour pouvoir ecrire base_url + "/chemin" sans obtenir "//".
            base_url=os.getenv("BASE_URL", "https://onbricole.ca").rstrip("/"),
            # .lower() : "Chrome" et "chrome" sont acceptes de la meme facon.
            browser=os.getenv("BROWSER", "chrome").lower(),
            # Une variable d'environnement est toujours du texte : on la convertit en booleen.
            # "1", "true" ou "yes" -> True ; toute autre valeur -> False.
            headless=os.getenv("HEADLESS", "true").lower() in {"1", "true", "yes"},
            # Conversion du texte en entier (leve une erreur si la valeur n'est pas un nombre).
            timeout=int(os.getenv("TIMEOUT", "10")),
        )
