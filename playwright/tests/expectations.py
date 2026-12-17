"""Donnees attendues du projet Playwright.

Les donnees elles-memes sont communes aux deux projets (``onbricole_shared.donnees``) ;
ce module y ajoute seulement ce qui depend des classes de pages de ce projet.
"""
from __future__ import annotations

from onbricole_shared.donnees import (
    ADRESSES_CLIENT,
    ADRESSES_TRAVAILLEUR,
    BIO_TRAVAILLEUR,
    CANAUX_ALERTE_TRAVAILLEUR,
    CLIENT_EXISTANT,
    COMPETENCES_TRAVAILLEUR,
    DISPONIBILITE_TRAVAILLEUR,
    FOOTER_LINKS,
    HEADER_LINKS,
    INTERETS_CLIENT,
    MOT_DE_PASSE_PAR_DEFAUT,
    NOM_PAR_DEFAUT,
    TITRES_PAGES_PUBLIQUES,
    TRAVAILLEUR_EXISTANT,
    TYPE_TRAVAILLEUR,
)

from framework.pages import public_pages

__all__ = [
    "ADRESSES_CLIENT",
    "ADRESSES_TRAVAILLEUR",
    "BIO_TRAVAILLEUR",
    "CANAUX_ALERTE_TRAVAILLEUR",
    "CLIENT_EXISTANT",
    "COMPETENCES_TRAVAILLEUR",
    "DISPONIBILITE_TRAVAILLEUR",
    "FOOTER_LINKS",
    "HEADER_LINKS",
    "INTERETS_CLIENT",
    "MOT_DE_PASSE_PAR_DEFAUT",
    "NOM_PAR_DEFAUT",
    "PUBLIC_PAGES",
    "TRAVAILLEUR_EXISTANT",
    "TYPE_TRAVAILLEUR",
]

# (classe de page, partie attendue du titre)
PUBLIC_PAGES = [(getattr(public_pages, nom), titre) for nom, titre in TITRES_PAGES_PUBLIQUES]
