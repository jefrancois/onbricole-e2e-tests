"""Utilisateurs de test : identifiants et generation des courriels."""
from __future__ import annotations

from datetime import datetime
from typing import NamedTuple


class Utilisateur(NamedTuple):
    courriel: str
    mot_de_passe: str


def courriel_genere() -> str:
    """dehb_JJMMAAAAHHMMSS@yopmail.com"""
    return f"dehb_{datetime.now():%d%m%Y%H%M%S}@yopmail.com"
