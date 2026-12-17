# On Bricole — Tests E2E

Tests UI automatisés du site [On Bricole](https://onbricole.ca), écrits en **Python + pytest**,
en deux versions indépendantes qui font exactement la même chose :

| Dossier | Outil | Workflow GitHub Actions |
|---|---|---|
| [`selenium/`](selenium/) | Selenium 4 | [Tests Selenium](.github/workflows/selenium.yml) |
| [`playwright/`](playwright/) | Playwright | [Tests Playwright](.github/workflows/playwright.yml) |

Ce qui ne dépend d'aucun outil (configuration, données de test, utilisateurs) est écrit une seule
fois dans [`shared/`](shared/) et sert aux deux projets.

## Structure

```
.
├─ shared/src/onbricole_shared/
│  ├─ config.py           configuration lue depuis l'environnement / .env
│  ├─ donnees.py          données de test et résultats attendus
│  └─ utilisateurs.py     Utilisateur, courriel_genere()
├─ selenium/              projet Selenium
│  ├─ src/framework/      core/, components/, pages/, utils/
│  ├─ tests/              conftest.py, expectations.py, test_*.py
│  ├─ pyproject.toml      configuration pytest + ruff
│  └─ requirements.txt
├─ playwright/            projet Playwright (même structure, mêmes noms)
├─ .github/workflows/     selenium.yml, playwright.yml
└─ .env.example           configuration commune aux deux projets
```

Les deux projets ont **les mêmes classes, méthodes, fixtures et fichiers de tests**. Seule la
couche qui pilote le navigateur change (`core/element_actions.py`, `utils/`, `conftest.py`).

## Bonnes pratiques appliquées
- **Page Object Model par blocs** : `components/` (sections, limitées à leur racine DOM),
  `pages/` (écrans, sans assertion), `core/` (actions sur le navigateur, découpées en petites
  interfaces : `Locating` / `Interacting` / `UrlAware`)
- **Données attendues séparées** de la logique des tests (`shared/…/donnees.py`)
- **Tests atomiques** (un comportement par test) et parcours de bout en bout
- **Attentes explicites** uniquement (pas de `sleep`)
- **Configuration externalisée** (`.env`, variables d'environnement, options de ligne de commande)
- **Isolation à 2 niveaux** : navigateur partagé en lecture seule (`public_site`) ou neuf par test
  (`fresh_site`) dès qu'un test modifie la session
- **Markers** pour filtrer (`smoke`, `navigation`, `client`, `worker`)
- **Capture d'écran** automatique en cas d'échec, et **trace** en plus côté Playwright
- **Lint** avec ruff

## Installation

Un seul environnement virtuel à la racine suffit pour les deux projets :

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r selenium/requirements.txt -r playwright/requirements.txt
playwright install chromium        # navigateurs Playwright (ajouter firefox / webkit au besoin)
copy .env.example .env
```

## Exécution

Chaque projet se lance séparément (les deux ont un paquet `framework`, ils ne peuvent pas être
lancés dans la même commande pytest) :

```powershell
pytest selenium/tests               # tous les tests Selenium
pytest playwright/tests             # tous les tests Playwright

pytest playwright/tests -m smoke    # smoke uniquement
pytest selenium/tests --headed      # avec interface
pytest playwright/tests --browser firefox
ruff check .                        # lint des deux projets et de shared/
```

On peut aussi se placer dans le dossier du projet : `cd playwright` puis `pytest`.

### Navigateurs (`BROWSER` dans `.env`, ou `--browser`)
| Valeur | Selenium | Playwright |
|---|---|---|
| `chrome` | Chrome installé | Chrome installé |
| `edge` | Edge installé | Edge installé |
| `firefox` | Firefox installé | Firefox de Playwright |
| `chromium` | — | Chromium de Playwright |
| `webkit` | — | WebKit de Playwright (moteur de Safari) |

## Rapports

Chaque exécution génère `<projet>/reports/report.html` (autonome, captures intégrées aux échecs,
liste des comptes créés).

Côté Playwright, chaque test en échec produit aussi une trace dans
`playwright/reports/traces/<test>.zip` : elle rejoue le test étape par étape (captures, DOM,
réseau). Pour l'ouvrir :

```powershell
playwright show-trace playwright/reports/traces/<test>.zip
```

ou en la déposant sur [trace.playwright.dev](https://trace.playwright.dev).

## Intégration continue (GitHub Actions)

- **Tests Selenium** se lance quand `selenium/`, `shared/` ou son workflow change ;
  **Tests Playwright** quand `playwright/`, `shared/` ou son workflow change.
- Déclenchement sur push et pull request vers `Dev` et `main`, ou à la main depuis l'onglet
  *Actions* (« Run workflow ») en choisissant un marqueur (ex. `smoke`) et, pour Playwright,
  le navigateur.
- Le rapport (et les traces Playwright) est publié comme artefact `rapport-selenium` /
  `rapport-playwright`, même si des tests échouent.

## Ajouter une fonctionnalité aux deux projets

1. **Données** (nouvelle valeur attendue, nouveau cas de test) : dans
   `shared/src/onbricole_shared/donnees.py`, puis l'exposer dans `tests/expectations.py` de
   chaque projet.
2. **Page ou composant** : écrire la classe dans `selenium/src/framework/…` et dans
   `playwright/src/framework/…` avec **les mêmes noms de classe et de méthodes**. Seule la
   syntaxe des locators change :

   | | Selenium | Playwright |
   |---|---|---|
   | CSS | `(By.CSS_SELECTOR, "form #email")` | `"form #email"` |
   | XPath | `(By.XPATH, "//main//button")` | `"//main//button"` |

3. **Test** : le même fichier `test_*.py` dans `selenium/tests/` et `playwright/tests/`.

## Garder un seul projet

Pour abandonner un des deux projets : supprimer son dossier et son workflow
(`.github/workflows/<projet>.yml`). L'historique Git conserve tout.
