# Règles obligatoires pour les agents IA — ALADDINO 2.0

Ce fichier est le contrat de travail de toute IA, quel que soit le fournisseur ou le modèle. Il s'applique à chaque session et à chaque branche.

## 1. Démarrage rapide — lecture obligatoire et minimale

Avant toute action :
1. Lire ce fichier.
2. Lire `PROJECT_STATE.md` (résumé court).
3. Lire uniquement la fiche de la tâche attribuée dans `TASKS.md` et les fichiers directement concernés.
4. Vérifier `git status`, la branche et les derniers commits avant toute modification.
5. Si une tâche est déjà `IN_PROGRESS`, ne pas la reprendre ou la remplacer sans vérifier son état et ses changements.

Ne pas parcourir tout le dépôt ni relire l'historique complet par défaut. Élargir l'inspection uniquement si la tâche l'exige, et expliquer pourquoi.

## 2. Source de vérité et prévention des doublons

- `TASKS.md` est le registre canonique : chaque tâche possède un identifiant unique (ex. `AUDIT-001`).
- `PROJECT_STATE.md` est le résumé de reprise, pas un deuxième backlog.
- Avant de commencer, rechercher l'identifiant et les tâches équivalentes dans `TASKS.md`.
- Ne jamais créer une tâche qui duplique une tâche existante. Si le besoin est couvert, mettre à jour la tâche existante.
- Une tâche doit avoir un périmètre, des critères d'acceptation et des preuves de validation.
- Statuts autorisés : `TODO`, `IN_PROGRESS`, `BLOCKED`, `DONE`. Ne pas utiliser `DONE` sans satisfaire tous les critères.
- Si le périmètre est ambigu, ne pas inventer une décision produit : documenter le blocage et demander une clarification.

## 3. Exécution d'une tâche

1. Choisir la tâche `TODO` prioritaire non bloquée, ou respecter la tâche explicitement attribuée.
2. Passer son statut à `IN_PROGRESS` et noter l'agent/modèle, la date et l'objectif.
3. Lire les seuls fichiers nécessaires ; suivre les conventions déjà présentes.
4. Faire des changements ciblés. Ne pas réécrire ou reformater des parties sans rapport.
5. Exécuter les tests, vérifications statiques et contrôles pertinents. Ne jamais prétendre avoir exécuté une commande non exécutée.
6. Vérifier le diff, les régressions possibles et l'absence de secrets, données personnelles ou fichiers générés inutiles.
7. Si la tâche est validée, cocher ses critères et passer à `DONE`. Sinon, laisser `IN_PROGRESS` ou `BLOCKED` et expliquer précisément ce qui manque.
8. Mettre à jour `PROJECT_STATE.md` et ajouter une entrée au journal de transmission dans `docs/AI_HANDOFF.md`.

## 4. Fin de tâche et transmission obligatoire

À chaque tâche terminée :
- Mettre à jour la checklist dans `TASKS.md` (statut, critères cochés, preuve et commit/PR).
- Mettre à jour `PROJECT_STATE.md` : dernière tâche terminée, état des tests, risques, et prochaine tâche unique recommandée.
- Ajouter une entrée concise dans `docs/AI_HANDOFF.md` : date, identifiant, résultat, fichiers touchés, tests réellement exécutés, commit/PR, points à surveiller et prochaine action.
- Créer un commit avec un message explicite. Ne jamais inclure les changements non liés d'un autre agent.
- Publier une notification dans la discussion de la PR ou l'issue associée si elle existe. À défaut, le commit et le journal de transmission constituent la trace persistante dans le dépôt. Ne pas prétendre avoir envoyé une notification externe.
- Ne pas commencer une deuxième tâche si la transmission de la première n'est pas enregistrée.

## 5. Travail Git et sécurité

- Travailler sur une branche dédiée : `ai/<task-id>-<short-description>`, sauf consigne explicite contraire.
- Ne jamais pousser directement sur `main` ni contourner les contrôles de revue.
- Utiliser une Pull Request pour proposer les changements ; garder les PR petites et limitées à une tâche.
- Ne jamais écraser, supprimer ou réinitialiser le travail d'un autre agent.
- En cas de conflit, arrêt et documentation du conflit ; ne pas choisir arbitrairement.
- Ne jamais committer de clés API, tokens, mots de passe, fichiers `.env`, certificats privés ou données confidentielles.
- Ne pas modifier les workflows, permissions, règles de sécurité ou protections GitHub pour les affaiblir.

Le workflow `.github/workflows/ai-handoff-check.yml` vérifie dans chaque PR la présence de `TASKS.md`, `PROJECT_STATE.md` et `docs/AI_HANDOFF.md` dans le diff. Pour rendre ce contrôle bloquant avant fusion, un administrateur doit activer les protections de `main` et exiger le check `AI handoff checklist / Verify task handoff files` dans les paramètres GitHub. Le fichier d'instructions seul n'est pas une barrière technique.

## 6. Qualité et honnêteté

- Préserver les comportements existants sauf si la tâche demande explicitement de les modifier.
- Ajouter/adapter les tests avec le code lorsque c'est pertinent.
- Toute affirmation « testé », « corrigé » ou « terminé » doit être appuyée par un résultat observable.
- Si les tests ne peuvent pas être exécutés, le signaler et garder la tâche non terminée si la validation est indispensable.
- Ne pas inventer de stack, d'architecture, d'exigences produit ou d'état d'avancement.
- Respecter les fichiers de consignes plus spécifiques présents dans les sous-dossiers.

## 7. Format de reprise pour une nouvelle IA

Commencer par lire les trois fichiers indiqués en section 1. Ensuite, annoncer en interne/à l'utilisateur :
- tâche et identifiant repris ;
- état Git ;
- fichiers qu'il est nécessaire d'inspecter ;
- éventuels blocages.

Ne pas repartir de zéro si le registre et les preuves indiquent que le travail est déjà fait.

## 8. Sobriété des sorties et consommation de tokens

- Pendant l'exécution d'une tâche, ne pas produire de narration, de commentaire d'avancement, de résumé intermédiaire ni de répétition des étapes effectuées.
- Ne pas expliquer ce que l'agent est en train de faire. L'utilisateur n'a pas besoin de voir le déroulé interne.
- Privilégier le travail silencieux : écrire directement les fichiers/code nécessaires, ou ne produire aucune sortie conversationnelle tant qu'aucune décision ou intervention humaine n'est requise.
- Ne pas afficher les tâches, sous-tâches, plans détaillés, raisonnements, journaux de progression ou contenus de fichiers dans la conversation, sauf demande explicite de l'utilisateur.
- Éviter les appels modèle inutiles : ne pas demander de reformulation, validation ou résumé à un autre modèle si ce n'est pas nécessaire au critère d'acceptation.
- Ne pas découper artificiellement une tâche en échanges successifs. Regrouper les lectures, modifications et vérifications utiles dans une seule exécution cohérente.
- Ne pas répéter dans le message final les changements déjà visibles dans le diff ou le commit.
- À la fin, fournir uniquement un compte rendu bref : résultat, fichiers/commit concernés, tests réellement exécutés et éventuel blocage. Si aucune information n'est nécessaire à l'utilisateur, ne rien envoyer.
- Cette sobriété ne dispense jamais des mises à jour obligatoires dans le dépôt (registre, état et journal de transmission) ni de la traçabilité technique requise.
