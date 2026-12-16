# Guide de démarrage développement — ALADDINO 2.0

## Prérequis observés sur le poste

- Python `>= 3.10` (`Python 3.12.10` vérifié localement).
- `pytest` (`9.1.1` vérifié localement).
- Aucun paquet tiers supplémentaire n'est requis pour exécuter le socle et les tests unitaires.

## Structure du projet

```text
ALADDINO-2.0/
  config/
    aladdino.example.json       # Configuration non sensible (modèle)
  docs/
    DEV/                        # Documentation technique de développement
  scripts/
    dev_check.ps1               # Vérification rapide locale (tests + structure)
  src/
    aladdino/
      domain/                   # Modèles, statuts, FSM
      orchestration/            # Coordinateur MAIN-LEAD et moteur ORCHESTRATOR
      adapters/                 # Adaptateurs modèles IA et sécurité
      storage/                  # Persistance SQLite WAL et migrations
      api/                      # Serveur HTTP local 127.0.0.1
      ui/                       # Interface web statique
  tests/                        # Suite de tests pytest
  pyproject.toml
  pytest.ini
```

## Configuration non sensible

Copier `config/aladdino.example.json` si besoin dans un répertoire de données local non versionné.
Ne jamais écrire de clé API, token ou secret dans un fichier suivi par Git : renseigner uniquement le **nom** de la variable d'environnement dans `secret_env_var` (ex. `OPENAI_API_KEY`).

## Commandes de lancement et de vérification

Exécuter les tests depuis la racine du dépôt :

```powershell
$env:PYTHONPATH = "src"
python -m pytest -v
```

Ou via le script de contrôle :

```powershell
powershell -ExecutionPolicy Bypass -File scripts/dev_check.ps1
```
