"""Donnees de test et resultats attendus, communs aux deux projets.

Les pages sont designees par leur nom de classe : chaque projet fait correspondre ce nom a sa
propre classe de page (voir ``tests/expectations.py`` dans chaque projet).
"""
from __future__ import annotations

# --- site public ------------------------------------------------------
# (nom de la classe de page, partie attendue du titre de l'onglet)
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
HEADER_LINKS = ["/recherche", "/travailleurs", "/a-propos", "/faq", "/tarifs", "/login",
                "/register"]
FOOTER_LINKS = ["/guide", "/contact", "/conditions", "/confidentialite",
                "/suppression-des-donnees"]

# --- utilisateurs de test ---------------------------------------------
NOM_PAR_DEFAUT = "Dehb Test"
MOT_DE_PASSE_PAR_DEFAUT = "DEHB_Solution1234"

# --- espace client ----------------------------------------------------
# Compte client existant a utiliser au lieu d'en creer un nouveau.
# None -> le test cree un nouveau client (dehb_JJMMAAAAHHMMSS@yopmail.com) a chaque execution.
# Exemple : CLIENT_EXISTANT = ("dehb_23112026231913@yopmail.com", MOT_DE_PASSE_PAR_DEFAUT)
CLIENT_EXISTANT: tuple[str, str] | None = None
# (ville, code postal) de l'etape « Localisation » ; ajouter des tuples pour plus de cas.
ADRESSES_CLIENT = [("Saguenay", "G7H 1A1")]
INTERETS_CLIENT = ["Entretien et Ménage"]

# --- espace travailleur -----------------------------------------------
# Compte travailleur existant (profil NON finalise) a utiliser au lieu d'en creer un.
# None -> le test cree un nouveau travailleur a chaque execution.
TRAVAILLEUR_EXISTANT: tuple[str, str] | None = None
# (ville, code postal) de l'etape « Zone » ; ajouter des tuples pour plus de cas.
ADRESSES_TRAVAILLEUR = [("Saguenay", "G7H 1A2")]
TYPE_TRAVAILLEUR = "Occasionnel"  # « Pro » implique un abonnement payant
COMPETENCES_TRAVAILLEUR = ["Ménage résidentiel"]
BIO_TRAVAILLEUR = "Travailleur de test Dehb."
CANAUX_ALERTE_TRAVAILLEUR = ["Courriel"]
DISPONIBILITE_TRAVAILLEUR = "En tout temps"
