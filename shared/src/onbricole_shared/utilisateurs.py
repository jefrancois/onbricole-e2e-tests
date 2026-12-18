"""Utilisateurs de test : identifiants et generation des courriels."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# datetime : date et heure courantes, pour fabriquer un courriel unique.
from datetime import datetime

# NamedTuple : un tuple dont les elements ont un nom (u.courriel au lieu de u[0]).
from typing import NamedTuple


# Identifiants d'un utilisateur de test. Comme c'est un tuple, on peut aussi le "deballer" :
# courriel, mot_de_passe = utilisateur
class Utilisateur(NamedTuple):
    courriel: str
    mot_de_passe: str


def courriel_genere() -> str:
    """dehb_JJMMAAAAHHMMSS@yopmail.com"""
    # f-string avec format de date : %d jour, %m mois, %Y annee, %H heure, %M minutes,
    # %S secondes. Le courriel change chaque seconde, donc chaque compte cree est nouveau.
    # yopmail.com : boites mail jetables, consultables sans mot de passe.
    return f"dehb_{datetime.now():%d%m%Y%H%M%S}@yopmail.com"
