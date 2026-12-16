# Interface utilisateur ALADDINO 2.0 (PHASE-DEV-004)

## Lancement local

```powershell
$env:PYTHONPATH = "src"
python -m aladdino.api.server --port 8090 --db data/aladdino.db --config config/aladdino.example.json
```

Ou via PowerShell :

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_ui.ps1 -Port 8090
```

Ouvrir ensuite `http://127.0.0.1:8090/` dans le navigateur.

## Écrans disponibles

1. **Tableau de bord général** (`/api/dashboard`)
2. **Agents et état** (`/api/agents`, bascule disponibilité)
3. **Création et suivi des tâches** (`/api/tasks`, lancement manuel)
4. **Vue des exécutions** (`/api/executions`)
5. **Historique des messages et décisions** (`/api/messages` + `audit_events`)
6. **Configuration des modèles** (`/api/models`, sans secret en clair)
7. **Gestion des erreurs** (`/api/errors`)
8. **Validations humaines et autorisations** (`/api/approvals`, confirmation explicite `confirm=true` obligatoire)

## Sécurité et données de démonstration

- Écoute strictement sur `127.0.0.1`, vérification de l'en-tête `Host` et CSP stricte.
- Les données de démonstration chargées via `/api/demo/seed` sont explicitement marquées `is_demo: true` et affichent un bandeau d'avertissement permanent dans l'interface.
