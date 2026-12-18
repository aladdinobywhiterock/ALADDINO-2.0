# Mission DSH — DEV-040 validation locale et revue ciblée

**Mission :** DSH-DEV-040-VALIDATION  
**Branche obligatoire :** `ai/PHASE-DEV-040-board-review-persistence`  
**PR :** https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/16  
**Périmètre :** validation locale, revue technique et correction des défauts DEV-040 uniquement.

## Objectif
Valider la persistance formelle FactCheck/RiskReview, les endpoints protégés par rôle, l'audit et les formulaires UI. Ne pas toucher à `main`.

## Préflight obligatoire
1. Lire `AGENTS.md`, `PROJECT_STATE.md`, `docs/DEV/PHASE-DEV-040.md` et ce document.
2. Vérifier `git status --short --branch`, branche courante et HEAD.
3. Vérifier que la branche courante est exactement `ai/PHASE-DEV-040-board-review-persistence`. Si ce n'est pas le cas, arrêter et signaler.
4. Faire `git fetch origin` puis vérifier l'alignement avec `origin/ai/PHASE-DEV-040-board-review-persistence`. Ne pas écraser de travail local.
5. Conserver le SHA exact du HEAD contrôlé dans le rapport.

## Tests à exécuter
- `python -m pytest -v tests/test_dev040_board_review_persistence.py tests/test_dev040_board_review_api.py tests/test_dev038_board_role_views.py`
- `python -m pytest tests`
- `git diff --check`

## Revue technique obligatoire
- Vérifier les routes `POST /api/deliberations/<id>/fact-checks` et `POST /api/deliberations/<id>/risk-reviews`.
- Confirmer que FactCheck exige le rôle `FACT-CHECKER` et RiskReview le rôle `RISK OFFICER` via la matrice RBAC existante.
- Confirmer qu'un registre de nœuds actif impose `X-Node-Token`, et qu'un rôle incorrect est refusé.
- Vérifier que les références claim/opinion appartiennent à la délibération visée.
- Vérifier l'append-only, l'unicité des identifiants, les bornes de confidence et la restauration après réouverture SQLite.
- Vérifier que les événements d'audit ne contiennent ni token ni données sensibles.
- Vérifier que l'UI transmet le token en en-tête, affiche les revues formelles séparément des déclarations et ne rend pas de texte non fiable via `innerHTML`.
- Vérifier les erreurs de parsing des chemins, les payloads invalides et les cas de délibération inconnue.
- Ne pas créer de données de production ni appeler de fournisseur externe.

## Corrections
Si un défaut est confirmé :
- corriger uniquement sur cette branche ;
- ajouter un test de régression ;
- mettre à jour les documents de pilotage ;
- commit et push sur la même branche ;
- ne jamais fusionner la PR.

Ne pas modifier les critères de sécurité pour faire passer les tests. Ne pas transformer le mode LEGACY existant en authentification forte : documenter explicitement le comportement de compatibilité déjà utilisé par le projet.

## Rapport final requis
Fournir :
- branche et SHA avant/après ;
- état Git avant/après ;
- commandes et résultats exacts (tests ciblés, suite complète, diff-check) ;
- revue RBAC/API/SQLite/UI ;
- défauts trouvés et commits correctifs éventuels ;
- confirmation explicite : aucun changement de `main`, aucun merge, aucun déploiement.
