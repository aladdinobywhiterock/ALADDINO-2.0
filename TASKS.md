# ALADDINO 2.0 — Registre des tâches

> Registre unique. Les statuts sont définis dans `AGENTS.md`. Une tâche n'est DONE qu'avec preuves et critères satisfaits.

## Légende
- `TODO` : prête à être prise.
- `IN_PROGRESS` : travail actif.
- `BLOCKED` : dépendance ou décision manquante.
- `DONE` : critères satisfaits et preuve enregistrée.

## Tâche active

### [ ] PHASE0-001 — Audit de baseline et collecte des preuves locales
- **Statut :** IN_PROGRESS
- **Priorité :** P0 — bloque la spécification technique et toute implémentation connectée.
- **Pilote :** MAIN-LEAD.
- **Contributeurs attendus :** DeepSeekHarness / Antigravity pour les inventaires locaux en lecture seule ; MAIN-AUDIT pour la revue indépendante.
- **Branche de travail :** `ai/PHASE0-001-baseline-audit`
- **Objectif :** compléter la Phase 0 de la roadmap à partir de faits vérifiables.
- **Déjà réalisé dans cette branche :**
  - [x] Roadmap maîtresse v2.0.0 et changelog v2.0.0 ajoutés au dépôt de travail.
  - [x] Audit GitHub en lecture seule documenté.
  - [x] Cinq workloads proposés et versionnés (non mesurés).
  - [x] Inventaire environnement vierge, questions ouvertes, modèle de menace initial et critères de sortie créés.
- **Reste à faire :**
  - [ ] Recueillir l'inventaire réel des PC, OS, ressources, runtimes, modèles et interfaces selon `docs/00_BASELINE/LOCAL_COLLECTION_TASK.md`.
  - [ ] Cartographier permissions, staging, zone canonique et réseau sans lire ni transmettre de secrets.
  - [ ] Confirmer les sources de données et contraintes contractuelles.
  - [ ] Mesurer les workloads ou documenter précisément les limites de mesure.
  - [ ] Faire compléter et relire le modèle de menace par MAIN-AUDIT.
  - [ ] Obtenir les décisions humaines nécessaires et consigner les preuves.
- **Critères de sortie :** voir `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`.
- **Limites d'autorisation :** cette tâche autorise l'audit et la documentation en staging/branche PR. Elle n'autorise aucune installation, ouverture de port, création de secret, migration, transaction, écriture sur les PC ou zone canonique, merge, déploiement ou diffusion externe.
- **Preuves :** branche et commits consignés dans la PR associée ; inventaires locaux encore attendus.

## Tâches en attente

### [ ] AUDIT-001 — Validation du brief produit
- **Statut :** BLOCKED
- **Issue GitHub :** [#1](https://github.com/aladdinobywhiterock/ALADDINO-2.0/issues/1)
- **Motif :** les fichiers ROADMAP et CHANGELOG fournis apportent une définition produit substantielle ; ils restent explicitement PROPOSITION / NON APPROUVÉE. Il faut une revue et une approbation explicites du propriétaire sur les décisions produit encore ouvertes.
- **Sortie attendue :** `docs/PRODUCT_BRIEF.md` ou décision explicite de considérer la roadmap comme brief maître, après validation.

### [ ] OPS-001 — Corriger le contrat des agents IA
- **Statut :** IN_PROGRESS_REVIEW (PR non fusionnée)
- **Pull request :** [#2](https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/2)
- **Note :** changements présents sur branche dédiée, pas encore intégrés à `main`.

## Règle de séquencement

Ne pas commencer Phase 1 avant sortie et approbation de Phase 0. Après Phase 0, MAIN-LEAD prépare la spécification sémantique Phase 1 sous tickets atomiques, puis la fait relire. Aucun code applicatif connecté ne doit être produit sur la base de suppositions d'environnement.
