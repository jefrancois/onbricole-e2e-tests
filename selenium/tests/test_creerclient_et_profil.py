"""Espace client : parcours de bout en bout (compte, connexion, profil)."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

import pytest

# Donnees de test : adresses a essayer, compte existant eventuel, interets a cocher.
from expectations import ADRESSES_CLIENT, CLIENT_EXISTANT, INTERETS_CLIENT

# Page du tableau de bord client.
from framework.pages.client_pages import ClientDashboardPage

# pytestmark applique le marqueur a TOUS les tests du fichier : "pytest -m client".
pytestmark = pytest.mark.client


# skip : le test est saute (affiche "s" et la raison dans le rapport) ; retirer la
# ligne pour le reactiver.
@pytest.mark.skip(reason="Test desactive temporairement")
# parametrize : le test est execute une fois par tuple (ville, code_postal) de la liste.
@pytest.mark.parametrize(("ville", "code_postal"), ADRESSES_CLIENT)
def test_client_finalise_son_profil(
    # creer_utilisateur et connexion sont des fixtures (conftest.py) ;
    # ville et code_postal viennent de parametrize.
    creer_utilisateur, connexion, ville: str, code_postal: str
) -> None:
    """Cree un client (ou reprend CLIENT_EXISTANT), se connecte et finalise son profil."""
    # Compte existant s'il est configure, sinon creation d'un nouveau client.
    client = CLIENT_EXISTANT or creer_utilisateur("client")
    # *client deballe (courriel, mot_de_passe) ; site = fabrique de pages connectee.
    site = connexion(*client)

    # Ouvre le tableau de bord : l'assistant doit s'afficher (profil pas encore fait).
    # Le texte apres la virgule est le message affiche si l'assertion echoue.
    dashboard = site(ClientDashboardPage).load()
    assert dashboard.is_profile_setup_displayed(), "assistant de configuration absent"

    # Parcourt les 2 etapes de l'assistant.
    dashboard.complete_profile_setup(ville, code_postal, INTERETS_CLIENT)

    # Verification finale : apres rechargement, l'assistant ne s'affiche plus.
    assert not site(ClientDashboardPage).load().is_profile_setup_displayed()
