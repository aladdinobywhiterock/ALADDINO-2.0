# PHASE-DEV-040 — Persistance formelle des revues Board

**Statut :** IN_PROGRESS — persistance, API de lecture/écriture authentifiée et formulaires UI ajoutés ; validation CI/DSH et revue à compléter.
**Branche :** `ai/PHASE-DEV-040-board-review-persistence`
**Base :** `main` à `f3d4f85ce358f39f0363bbb27ea524b7ba9d83d9`
**Dépendance :** DEV-038 (vues Board), intégrée à main.

## Objectif
Persister les objets métier `FactCheck` et `RiskReview` comme enregistrements formels, séparés des claims et facteurs simplement déclarés dans les opinions. Conserver l'historique : identifiants uniques, insertion append-only, aucune mise à jour destructive.

## Livré dans cette première tranche
- `BoardStore` crée les tables `fact_checks` et `risk_reviews` avec index par délibération.
- Méthodes `add_fact_check`, `list_fact_checks`, `add_risk_review`, `list_risk_reviews` et `review_record_counts`.
- Sérialisation/restauration des facteurs de risque et des preuves associées.
- Contrôle de la confiance FactCheck dans [0,1] ; clés primaires empêchant la réutilisation d'un identifiant et l'écrasement d'un avis existant.
- Tests ajoutés : round-trip après réouverture SQLite, restauration des champs imbriqués, append-only/identifiants dupliqués, bornes de confiance.
- `GET /api/deliberations/<id>` expose maintenant les enregistrements formels et des compteurs distincts ; les indicateurs de persistance ne sont plus codés en dur à `false`.

## À terminer
- POST `/api/deliberations/<id>/fact-checks` : rôle `FACT-CHECKER`, authentification nœud, claim appartenant à la délibération, champs bornés et audit.
- POST `/api/deliberations/<id>/risk-reviews` : rôle `RISK OFFICER`, authentification nœud, opinion appartenant à la délibération, validation facteurs/preuves et audit.
- UI : formulaires d'enregistrement dédiés ; le token courant est transmis dans `X-Node-Token` ; affichage distinct des revues formelles et déclarations.
- Enrichissement de `GET /api/deliberations/<id>` avec les revues formelles et compteurs réels.
- Affichage UI distinct entre déclarations d'opinion et revues formelles.
- Tests API négatifs (rôle incorrect, non authentifié, opinion/claim invalide), succès et audit ; tests UI et migrations/rétrocompatibilité.
- Revue de sécurité/architecture et CI verte sur le HEAD final.

## Garde-fous
- Aucune approbation automatique, aucun GO, aucune clôture de délibération.
- Ne pas présenter un claim ou facteur déclaré comme une revue formelle.
- Les enregistrements sont append-only ; une correction future doit créer une nouvelle revue liée, pas modifier l'historique.
- Aucun changement de `main`, merge ou déploiement dans cette phase.
- MAIN-LEAD ne prétend pas avoir exécuté les tests localement.

## Validation
Mission DSH : `docs/DEV/DSH_HANDOFF_DEV-040.md`. Validation locale non exécutée par MAIN-LEAD. Les tests ajoutés doivent être exécutés par CI GitHub et DSH local avant de considérer la phase comme terminée.
