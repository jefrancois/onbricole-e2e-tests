"""Contenu et composants des pages publiques : un comportement par test."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

import pytest

# Fabrique de pages (type des parametres public_site / fresh_site).
from framework.pages.page_factory import PageFactory

# Pages publiques testees dans ce fichier.
from framework.pages.public_pages import (
    ContactPage,
    FaqPage,
    HomePage,
    LoginPage,
    RegisterPage,
    SearchPage,
    WorkersPage,
)

# Marqueur applique a tous les tests du fichier : "pytest -m navigation".
pytestmark = pytest.mark.navigation


# public_site : onglet partage (tests en lecture seule, plus rapides).
def test_home_lists_categories(public_site: PageFactory) -> None:
    home = public_site(HomePage).load()

    # Au moins une carte de categorie sur l'accueil.
    assert home.category_card_count() > 0


def test_faq_has_several_questions(public_site: PageFactory) -> None:
    faq = public_site(FaqPage).load()

    assert faq.question_count() > 1


def test_faq_question_opens(public_site: PageFactory) -> None:
    faq = public_site(FaqPage).load()

    # Ouvre la 2e question (index 1 ; la 1re est peut-etre deja ouverte par defaut).
    faq.toggle_question(1)

    assert faq.is_question_open(1)


def test_contact_form_is_complete(public_site: PageFactory) -> None:
    # Tous les champs du formulaire de contact sont visibles.
    assert public_site(ContactPage).load().has_form()


# Meme test pour deux pages ; ids=lambda... nomme chaque cas d'apres la classe.
@pytest.mark.parametrize("page_cls", [SearchPage, WorkersPage], ids=lambda c: c.__name__)
def test_search_pages_expose_their_form(public_site: PageFactory, page_cls) -> None:
    assert public_site(page_cls).load().has_search_form()


def test_login_password_is_masked_by_default(public_site: PageFactory) -> None:
    login = public_site(LoginPage).load()

    # type="password" : le navigateur affiche des points a la place des caracteres.
    assert login.form.password_type == "password"


def test_login_password_can_be_revealed(public_site: PageFactory) -> None:
    login = public_site(LoginPage).load()

    # Clic sur l'oeil...
    login.form.toggle_password_visibility()

    # ... le champ passe en type="text" : le mot de passe est lisible.
    assert login.form.password_type == "text"


def test_register_is_disabled_until_form_is_filled(public_site: PageFactory) -> None:
    register = public_site(RegisterPage).load()

    # Formulaire vide : le bouton d'inscription doit etre desactive.
    assert not register.form.is_submit_enabled()


# fresh_site (onglet neuf) : changer de langue modifie l'etat memorise par le site,
# ce qui fausserait les autres tests s'ils partageaient le meme onglet.
def test_language_can_be_switched_to_english(fresh_site: PageFactory) -> None:
    """Navigateur neuf : la langue choisie est memorisee par le site."""
    home = fresh_site(HomePage).load()

    home.language.switch_to("en")

    assert home.language.is_active("en")
