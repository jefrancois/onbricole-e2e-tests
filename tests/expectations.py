"""Donnees attendues, separees de la logique des tests."""
from __future__ import annotations

from framework.pages.public_pages import (
    AboutPage,
    ContactPage,
    FaqPage,
    GuidePage,
    HomePage,
    LoginPage,
    PricingPage,
    RegisterPage,
    SearchPage,
    WorkersPage,
)

# --- site public ------------------------------------------------------
PUBLIC_PAGES = [
    (HomePage, "On Bricole"),
    (AboutPage, "À propos"),
    (FaqPage, "Foire aux questions"),
    (PricingPage, "Forfaits"),
    (GuidePage, "Guide"),
    (ContactPage, "Contactez-nous"),
    (SearchPage, "On Bricole"),
    (WorkersPage, "Travailleurs"),
    (LoginPage, "Connexion"),
    (RegisterPage, "Créer un compte"),
]
HEADER_LINKS = ["/recherche", "/travailleurs", "/a-propos", "/faq", "/tarifs", "/login",
                "/register"]
FOOTER_LINKS = ["/guide", "/contact", "/conditions", "/confidentialite",
                "/suppression-des-donnees"]
