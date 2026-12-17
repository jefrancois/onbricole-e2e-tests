"""Espace travailleur : parcours de bout en bout (compte, connexion, profil)."""
from __future__ import annotations

import pytest
from expectations import (
    ADRESSES_TRAVAILLEUR,
    BIO_TRAVAILLEUR,
    CANAUX_ALERTE_TRAVAILLEUR,
    COMPETENCES_TRAVAILLEUR,
    DISPONIBILITE_TRAVAILLEUR,
    TRAVAILLEUR_EXISTANT,
    TYPE_TRAVAILLEUR,
)

from framework.pages.worker_pages import WorkerDashboardPage

pytestmark = pytest.mark.worker

@pytest.mark.skip(reason="Test desactive temporairement")
@pytest.mark.parametrize(("ville", "code_postal"), ADRESSES_TRAVAILLEUR)
def test_travailleur_finalise_son_profil(
    creer_utilisateur, connexion, ville: str, code_postal: str
) -> None:
    """Cree un travailleur (ou reprend TRAVAILLEUR_EXISTANT), se connecte et finalise son profil."""
    travailleur = TRAVAILLEUR_EXISTANT or creer_utilisateur("travailleur")
    site = connexion(*travailleur)

    dashboard = site(WorkerDashboardPage).load()
    assert dashboard.is_profile_setup_displayed(), "assistant de configuration absent"

    dashboard.complete_profile_setup(
        worker_type=TYPE_TRAVAILLEUR,
        skills=COMPETENCES_TRAVAILLEUR,
        bio=BIO_TRAVAILLEUR,
        city=ville,
        postal_code=code_postal,
        channels=CANAUX_ALERTE_TRAVAILLEUR,
        availability=DISPONIBILITE_TRAVAILLEUR,
    )

    assert not site(WorkerDashboardPage).load().is_profile_setup_displayed()
