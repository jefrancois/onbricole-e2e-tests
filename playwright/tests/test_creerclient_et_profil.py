"""Espace client : parcours de bout en bout (compte, connexion, profil)."""
from __future__ import annotations

import pytest
from expectations import ADRESSES_CLIENT, CLIENT_EXISTANT, INTERETS_CLIENT

from framework.pages.client_pages import ClientDashboardPage

pytestmark = pytest.mark.client


@pytest.mark.skip(reason="Test desactive temporairement")
@pytest.mark.parametrize(("ville", "code_postal"), ADRESSES_CLIENT)
def test_client_finalise_son_profil(
    creer_utilisateur, connexion, ville: str, code_postal: str
) -> None:
    """Cree un client (ou reprend CLIENT_EXISTANT), se connecte et finalise son profil."""
    client = CLIENT_EXISTANT or creer_utilisateur("client")
    site = connexion(*client)

    dashboard = site(ClientDashboardPage).load()
    assert dashboard.is_profile_setup_displayed(), "assistant de configuration absent"

    dashboard.complete_profile_setup(ville, code_postal, INTERETS_CLIENT)

    assert not site(ClientDashboardPage).load().is_profile_setup_displayed()
