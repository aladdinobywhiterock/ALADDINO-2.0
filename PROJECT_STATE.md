# ALADDINO 2.0 — État du projet

> Résumé de reprise inter-IA. Lire ce fichier après `AGENTS.md`. Garder ce document court : il pointe vers le registre et le journal au lieu de recopier leur contenu.

## État vérifié

- **Dépôt :** `aladdinobywhiterock/ALADDINO-2.0`
- **Branche de référence :** `main`
- **État initial observé le :** 2026-12-16
- **Contenu initial :** dépôt quasiment vide ; seul `README.md` existait avec le titre du projet.
- **Fonctionnalités produit :** aucune fonctionnalité vérifiée à ce stade.
- **Stack technique :** non déterminée ; ne pas en supposer une.

## Reprise

- **Maintenance du processus :** correction mineure du contrat des agents en cours de proposition sur la branche `ai/OPS-001-fix-agent-instructions` (OPS-001). Aucun changement du périmètre produit.

- **Dernière tâche produit terminée :** aucune.
- **Tâche active :** aucune.
- **Prochaine tâche recommandée :** `AUDIT-001` — [issue #1](https://github.com/aladdinobywhiterock/ALADDINO-2.0/issues/1), recueillir les objectifs, utilisateurs, parcours et exigences avant de choisir une architecture.
- **Contrôle PR :** workflow `.github/workflows/ai-handoff-check.yml` créé ; il exige la mise à jour des trois fichiers de transmission dans chaque PR. Pour bloquer réellement les fusions, activer les protections de branche/règles GitHub et exiger le check `AI handoff checklist / Verify task handoff files`. Aucun ruleset n'est actuellement listé par l'API GitHub ; la lecture des protections de branche est refusée à l'intégration, donc leur état n'a pas pu être confirmé ni modifié.
- **Tests :** aucun test de projet disponible/identifié à l'initialisation.
- **Blocages / décisions attendues :** le périmètre fonctionnel du produit doit être confirmé par le propriétaire du projet.

## Fichiers de pilotage

1. `AGENTS.md` — règles obligatoires pour toutes les IA.
2. `TASKS.md` — registre canonique des tâches et checklist.
3. `docs/AI_HANDOFF.md` — journal append-only des transmissions.
4. `.github/PULL_REQUEST_TEMPLATE.md` — contrôle des PR.

## Règle de mise à jour

À chaque tâche terminée ou bloquée, mettre à jour ce résumé et le journal. Ne pas marquer une tâche terminée sur la seule base d'une intention ou d'une modification non vérifiée.
