"""Espace travailleur : parcours de bout en bout (compte, connexion, profil)."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

import pytest

# Donnees de test du travailleur (communes aux deux projets).
from expectations import (
    ADRESSES_TRAVAILLEUR,
    BIO_TRAVAILLEUR,
    CANAUX_ALERTE_TRAVAILLEUR,
    COMPETENCES_TRAVAILLEUR,
    DISPONIBILITE_TRAVAILLEUR,
    TRAVAILLEUR_EXISTANT,
    TYPE_TRAVAILLEUR,
)

# Page du tableau de bord travailleur.
from framework.pages.worker_pages import WorkerDashboardPage

# Marqueur applique a tous les tests du fichier : "pytest -m worker".
pytestmark = pytest.mark.worker

# skip : le test est saute ; retirer la ligne pour le reactiver.
@pytest.mark.skip(reason="Test desactive temporairement")
# Le test est execute une fois par tuple (ville, code_postal) de la liste.
@pytest.mark.parametrize(("ville", "code_postal"), ADRESSES_TRAVAILLEUR)
def test_travailleur_finalise_son_profil(
    # Fixtures (conftest.py) puis parametres de parametrize.
    creer_utilisateur, connexion, ville: str, code_postal: str
) -> None:
    """Cree un travailleur (ou reprend TRAVAILLEUR_EXISTANT), se connecte et finalise son profil."""
    # Compte existant s'il est configure, sinon creation d'un nouveau travailleur.
    travailleur = TRAVAILLEUR_EXISTANT or creer_utilisateur("travailleur")
    # Connexion ; site = fabrique de pages du navigateur connecte.
    site = connexion(*travailleur)

    # L'assistant doit s'afficher a la premiere visite du tableau de bord.
    dashboard = site(WorkerDashboardPage).load()
    assert dashboard.is_profile_setup_displayed(), "assistant de configuration absent"

    # Parcourt les 5 etapes de l'assistant (parametres nommes obligatoires).
    dashboard.complete_profile_setup(
        worker_type=TYPE_TRAVAILLEUR,
        skills=COMPETENCES_TRAVAILLEUR,
        bio=BIO_TRAVAILLEUR,
        city=ville,
        postal_code=code_postal,
        channels=CANAUX_ALERTE_TRAVAILLEUR,
        availability=DISPONIBILITE_TRAVAILLEUR,
    )

    # Verification finale : apres rechargement, l'assistant ne s'affiche plus.
    assert not site(WorkerDashboardPage).load().is_profile_setup_displayed()
