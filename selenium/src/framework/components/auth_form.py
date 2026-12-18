"""Formulaire d'authentification partage par les pages de connexion et d'inscription."""
# Permet les annotations de type modernes sans guillemets.
from __future__ import annotations

# By : strategies de recherche Selenium (ici toujours By.CSS_SELECTOR).
from selenium.webdriver.common.by import By

# Classe mere : limite les recherches a l'interieur de ROOT.
from framework.components.base_component import BaseComponent


class AuthForm(BaseComponent):
    # Tous les locators ci-dessous sont cherches dans la balise <form>.
    ROOT = "form"

    # Locators (strategie, selecteur) des elements du formulaire ("_" = usage interne).
    _EMAIL = (By.CSS_SELECTOR, "#email")                                    # champ courriel
    _PASSWORD = (By.CSS_SELECTOR, "#password")                              # mot de passe
    _TOGGLE = (By.CSS_SELECTOR, "button[aria-label='Afficher le mot de passe']")  # "oeil"
    _SUBMIT = (By.CSS_SELECTOR, "button[type='submit']")                    # validation

    def fill_credentials(self, email: str, password: str) -> None:
        # Remplit le courriel puis le mot de passe (chaque champ est vide avant saisie).
        self.type_text(self._EMAIL, email)
        self.type_text(self._PASSWORD, password)

    def submit(self) -> None:
        # Envoie le formulaire.
        self.click(self._SUBMIT)

    def is_submit_enabled(self) -> bool:
        # False si le bouton est desactive (ex. tant que le formulaire est incomplet).
        return self.find(self._SUBMIT).is_enabled()

    def toggle_password_visibility(self) -> None:
        # Clic sur l'oeil : affiche ou masque le mot de passe.
        self.click(self._TOGGLE)

    @property
    def password_type(self) -> str:
        # "password" quand le mot de passe est masque, "text" quand il est affiche.
        # "or ''" renvoie une chaine vide si l'attribut est absent (None).
        return self.attribute_of(self._PASSWORD, "type") or ""
