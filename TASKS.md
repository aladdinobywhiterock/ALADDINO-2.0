# ALADDINO 2.0 — Registre des tâches

> Registre unique. Les IA doivent rechercher un ID ou un besoin équivalent ici avant de créer une tâche. Une tâche = un résultat vérifiable. Les statuts sont définis dans `AGENTS.md`.

## Légende
- `TODO` : prête à être prise.
- `IN_PROGRESS` : un agent travaille dessus ; ne pas dupliquer.
- `BLOCKED` : dépendance ou décision manquante.
- `DONE` : critères satisfaits et preuve enregistrée.

## Prochaine tâche

### [ ] AUDIT-001 — Définir le périmètre produit d'ALADDINO 2.0
- **Statut :** TODO
- **Issue GitHub :** [#1](https://github.com/aladdinobywhiterock/ALADDINO-2.0/issues/1)
- **Priorité :** P0 — préalable à toute conception technique
- **Objectif :** obtenir et consigner une description validée du produit, de ses utilisateurs et de ses parcours principaux.
- **Dépendances :** aucune.
- **Périmètre :** audit des informations réellement disponibles dans le dépôt et recueil des décisions du propriétaire. Ne pas inventer de fonctionnalités.
- **Critères d'acceptation :**
  - [ ] Le problème que le produit résout et ses utilisateurs cibles sont documentés.
  - [ ] Les parcours et fonctionnalités attendus sont décrits et priorisés.
  - [ ] Les intégrations, contraintes, plateformes et exigences non fonctionnelles sont recensées ou explicitement notées « à décider ».
  - [ ] Les hypothèses et questions ouvertes sont séparées des décisions confirmées.
  - [ ] Une synthèse produit validable par le propriétaire est ajoutée dans `docs/PRODUCT_BRIEF.md`.
- **Preuves :** à renseigner à la clôture.
- **Agent / date de prise :** à renseigner au démarrage.

## Tâches à créer après AUDIT-001

Ne pas créer de tickets techniques détaillés avant validation du brief produit. Après validation, créer des tâches atomiques et ordonnées pour :
1. architecture et choix de stack justifiés ;
2. fondations du dépôt, environnements et CI ;
3. conception UX/UI et parcours ;
4. développement des fonctionnalités, une par tâche ;
5. sécurité, tests, documentation et déploiement.

Chaque nouvelle tâche doit inclure un ID unique, un objectif, le périmètre, les dépendances, les critères d'acceptation et la preuve attendue. Découper les tâches trop larges. Ne jamais cocher une tâche future sur la base de cette liste indicative.


## Maintenance du processus

### [x] OPS-001 — Corriger une coquille dans le contrat des agents
- **Statut :** DONE
- **Résultat :** correction de la syntaxe du statut `DONE` dans la procédure d'exécution de `AGENTS.md`.
- **Validation :** contenu relu ; aucune suite de tests produit n'est concernée.
- **Preuve :** branche `ai/OPS-001-fix-agent-instructions` ; [PR #2](https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/2).
