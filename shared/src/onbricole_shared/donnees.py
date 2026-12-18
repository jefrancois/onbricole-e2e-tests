"""Donnees de test et resultats attendus, communs aux deux projets.

Les pages sont designees par leur nom de classe : chaque projet fait correspondre ce nom a sa
propre classe de page (voir ``tests/expectations.py`` dans chaque projet).
"""
# Permet les annotations de type modernes (ex. "tuple[str, str] | None").
from __future__ import annotations

# --- site public ------------------------------------------------------
# (nom de la classe de page, partie attendue du titre de l'onglet)
# Utilise par test_public_pages.py : chaque tuple devient un cas de test parametre.
TITRES_PAGES_PUBLIQUES = [
    ("HomePage", "On Bricole"),
    ("AboutPage", "À propos"),
    ("FaqPage", "Foire aux questions"),
    ("PricingPage", "Forfaits"),
    ("GuidePage", "Guide"),
    ("ContactPage", "Contactez-nous"),
    ("SearchPage", "On Bricole"),
    ("WorkersPage", "Travailleurs"),
    ("LoginPage", "Connexion"),
    ("RegisterPage", "Créer un compte"),
]
# Liens (attribut href) attendus dans l'en-tete du site.
HEADER_LINKS = ["/recherche", "/travailleurs", "/a-propos", "/faq", "/tarifs", "/login",
                "/register"]
# Liens attendus dans le pied de page du site.
FOOTER_LINKS = ["/guide", "/contact", "/conditions", "/confidentialite",
                "/suppression-des-donnees"]

# --- utilisateurs de test ---------------------------------------------
# Nom et mot de passe donnes a chaque compte cree par les tests.
NOM_PAR_DEFAUT = "Dehb Test"
MOT_DE_PASSE_PAR_DEFAUT = "DEHB_Solution1234"

# --- espace client ----------------------------------------------------
# Compte client existant a utiliser au lieu d'en creer un nouveau.
# None -> le test cree un nouveau client (dehb_JJMMAAAAHHMMSS@yopmail.com) a chaque execution.
# Exemple : CLIENT_EXISTANT = ("dehb_23112026231913@yopmail.com", MOT_DE_PASSE_PAR_DEFAUT)
# Type : soit un tuple (courriel, mot de passe), soit None.
CLIENT_EXISTANT: tuple[str, str] | None = None
# (ville, code postal) de l'etape « Localisation » ; ajouter des tuples pour plus de cas.
ADRESSES_CLIENT = [("Saguenay", "G7H 1A1")]
# Centres d'interet coches a l'etape « Interets » du profil client.
INTERETS_CLIENT = ["Entretien et Ménage"]

# --- espace travailleur -----------------------------------------------
# Compte travailleur existant (profil NON finalise) a utiliser au lieu d'en creer un.
# None -> le test cree un nouveau travailleur a chaque execution.
TRAVAILLEUR_EXISTANT: tuple[str, str] | None = None
# (ville, code postal) de l'etape « Zone » ; ajouter des tuples pour plus de cas.
ADRESSES_TRAVAILLEUR = [("Saguenay", "G7H 1A1")]
TYPE_TRAVAILLEUR = "Occasionnel"  # « Pro » implique un abonnement payant
# Competences cochees a l'etape « Competences » du profil travailleur.
COMPETENCES_TRAVAILLEUR = ["Ménage résidentiel"]
# Texte de presentation saisi dans le profil.
BIO_TRAVAILLEUR = "Travailleur de test Dehb."
# Canaux par lesquels le travailleur recoit les alertes de nouvelles demandes.
CANAUX_ALERTE_TRAVAILLEUR = ["Courriel"]
# Option de disponibilite choisie dans le profil.
DISPONIBILITE_TRAVAILLEUR = "En tout temps"
