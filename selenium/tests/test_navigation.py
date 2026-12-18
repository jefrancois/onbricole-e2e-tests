"""Navigation publique : un comportement par test (atomique)."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

import pytest

# Donnees attendues : liens du pied de page, de l'en-tete, et (classe de page, titre).
from expectations import FOOTER_LINKS, HEADER_LINKS, PUBLIC_PAGES

# Fabrique de pages (type du parametre public_site) et pages utilisees directement.
from framework.pages.page_factory import PageFactory
from framework.pages.public_pages import FaqPage, HomePage

# Marqueur applique a tous les tests du fichier : "pytest -m navigation".
pytestmark = pytest.mark.navigation


def _page_id(value: object) -> str | None:
    # Nom lisible de chaque cas dans le rapport : "HomePage" au lieu de "page_cls0".
    # Pour une valeur sans __name__ (le titre), None laisse pytest choisir l'id.
    return getattr(value, "__name__", None)


# Chaque test ci-dessous suit le schema Arrange / Act / Assert :
# ouvrir la page, faire l'action, verifier le resultat.

# smoke : fait partie des tests rapides ("pytest -m smoke").
@pytest.mark.smoke
# Un cas par page publique ; "_title" commence par "_" car il n'est pas utilise ici.
@pytest.mark.parametrize(("page_cls", "_title"), PUBLIC_PAGES, ids=_page_id)
def test_public_page_is_served_on_its_path(public_site: PageFactory, page_cls, _title) -> None:
    page = public_site(page_cls).load()

    # Le site ne doit pas rediriger ailleurs : l'URL finale est celle de la page.
    assert page.current_path == page_cls.path


@pytest.mark.parametrize(("page_cls", "title_part"), PUBLIC_PAGES, ids=_page_id)
def test_public_page_title(public_site: PageFactory, page_cls, title_part: str) -> None:
    page = public_site(page_cls).load()

    # Le titre de l'onglet contient le texte attendu ("in" : sous-chaine).
    assert title_part in page.title


@pytest.mark.parametrize(("page_cls", "_title"), PUBLIC_PAGES, ids=_page_id)
def test_public_page_has_heading(public_site: PageFactory, page_cls, _title) -> None:
    page = public_site(page_cls).load()

    # Le <h1> n'est pas vide (une chaine vide est consideree comme fausse).
    assert page.heading


# Un cas par lien de l'en-tete.
@pytest.mark.parametrize("href", HEADER_LINKS)
def test_header_link_navigates(public_site: PageFactory, href: str) -> None:
    home = public_site(HomePage).load()

    home.header.go_to(href)

    # Le clic a bien mene a la page du lien.
    assert home.current_path == href


# Un cas par lien du pied de page.
@pytest.mark.parametrize("href", FOOTER_LINKS)
def test_footer_link_navigates(public_site: PageFactory, href: str) -> None:
    home = public_site(HomePage).load()

    home.footer.go_to(href)

    assert home.current_path == href


def test_logo_returns_home(public_site: PageFactory) -> None:
    # Part d'une autre page que l'accueil...
    page = public_site(FaqPage).load()

    # ... clique le logo...
    page.header.click_logo()

    # ... et doit revenir a l'accueil.
    assert page.current_path == "/"
