# Journal de transmission entre IA

Ce journal est append-only : chaque agent ajoute une entrée à la fin. Ne pas recopier ici tout le code ou l'historique Git. Le résumé courant reste dans `PROJECT_STATE.md`, le travail planifié dans `TASKS.md`.

## Procédure de fin de session

Avant de céder la main, l'agent doit :
1. Enregistrer le statut et cocher uniquement les critères effectivement validés dans `TASKS.md`.
2. Mettre à jour `PROJECT_STATE.md` avec une prochaine tâche unique.
3. Ajouter une entrée au journal ci-dessous.
4. Committer les changements de sa tâche et mentionner le SHA ou le lien de PR.
5. Signaler les tests réellement exécutés et les tests non exécutés.
6. Si la tâche est bloquée, décrire la décision ou dépendance exacte nécessaire.

## Format obligatoire d'une entrée

### YYYY-MM-DD — TASK-ID — DONE / IN_PROGRESS / BLOCKED
- **Agent / modèle :**
- **Résumé :**
- **Fichiers modifiés :**
- **Validation exécutée :**
- **Résultat / preuves :**
- **Commit / PR :**
- **Risques ou points d'attention :**
- **Prochaine action recommandée :**

---

## Journal

### 2026-12-16 — INIT-001 — DONE
- **Agent / modèle :** Assistant IA (initialisation du processus)
- **Résumé :** inspection du dépôt initial et création du système de suivi multi-IA.
- **Fichiers modifiés :** à compléter après création des fichiers de pilotage.
- **Validation exécutée :** lecture des métadonnées du dépôt et du README initial ; aucune suite de tests produit disponible à ce stade.
- **Résultat / preuves :** le dépôt initial ne contenait qu'un README avec le titre du projet ; aucune fonctionnalité produit n'a été déclarée terminée.
- **Commit / PR :** à renseigner après commit.
- **Risques ou points d'attention :** périmètre produit, stack et fonctionnalités encore inconnus.
- **Prochaine action recommandée :** prendre `AUDIT-001` et recueillir les exigences du propriétaire.
