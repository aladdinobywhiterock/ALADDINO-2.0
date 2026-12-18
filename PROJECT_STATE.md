# ALADDINO 2.0 — État courant du projet

> Synthèse de reprise actualisée le 2026-12-18 à partir de `main`. Le registre canonique est `TASKS.md`; le journal historique est `docs/AI_HANDOFF.md`.

## État Git vérifié

- **Dépôt :** `aladdinobywhiterock/ALADDINO-2.0`
- **Branche par défaut :** `main`
- **HEAD main vérifié :** `b81d7ef0ed683630ed8d99d580df1af7b2187610` (`docs(dev-035): refresh Phase 0 baseline + roadmap coverage checklist`).
- **Méthode :** comparaison GitHub de `main` avec ce SHA : `identical`, 0 ahead / 0 behind.
- **PR ouvertes observées :** PR #2 OPS-001 ; état observé le 2026-12-18, à recontrôler avant toute action.
- **Branche de travail MAIN-LEAD :** `ai/PHASE-DEV-036-role-routing` (créée depuis `main`).
- **Aucun merge, push sur main ou déploiement effectué par cette mise à jour.**

## État technique rapporté dans le dépôt

- **Dernière phase enregistrée :** PHASE-DEV-035 — rafraîchissement baseline + checklist roadmap.
- **Dernière preuve de tests consignée :** `python -m pytest -q tests` → **404 passed**, rapportée dans DEV-034/035. Ce résultat est historique et n'a pas été réexécuté lors de la présente mise à jour.
- **Socle :** API locale, orchestration, Board, ingestion offline, moteurs quantitatifs, GO/allowlist, identité de nœuds, middleware `X-Node-Token`, sandbox et audit, tickets structurés MAIN-LEAD vers 1M/2M.
- **Limite majeure confirmée par lecture du code DEV-034 :** `Ticket.owner` existe et accepte 1M/2M, mais `TicketDispatcher.dispatch()` envoie `preferred_role: None`. Le routage effectif par owner n'est donc pas réalisé.
- **Roadmap coverage :** fichier `docs/00_BASELINE/ROADMAP_COVERAGE.md` daté 2026-12-17, encore fondé sur DEV-001→034 et 404 tests ; il doit être actualisé après les prochaines livraisons vérifiées.

## Tâche active

- **PHASE-DEV-036 — Routage réel des tickets selon owner 1M/2M.**
- **Statut :** TODO — brief et critères d'acceptation préparés ; implémentation locale à déléguer à DSH/Antigravity.
- **Branche :** `ai/PHASE-DEV-036-role-routing`.
- **Point d'entrée :** `docs/DEV/PHASE-DEV-036.md`.
- **Cible :** faire respecter `Ticket.owner` côté serveur, refuser les fallbacks implicites, tracer le rôle/agent effectivement assigné et tester les cas négatifs/concurrents.

## Lacunes connues — ne pas les déclarer résolues

- Phase 0 : critères d'approbation humaine encore incomplets ; voir `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`.
- Identité inter-nœuds : mTLS/certificats non vérifiés ; Q-03 (topologie) et Q-05 (fournisseur de secrets) ouvertes.
- ALADDINO LINK : HELLO/CAPABILITIES, transport HTTPS inter-nœuds, retry/backoff/DLQ non livrés.
- Board : UI Red Team / Fact-Checker / Risk Officer et reproduction de délibération passée manquantes.
- Données : connecteurs réseau réels et Bubblemaps non livrés ; ingestion actuelle offline.
- Quant : stress tests paramétriques et VaR paramétrique/Monte Carlo non livrés.
- Résilience : sauvegarde/restauration RPO/RTO et rétention restent à décider/tester.
- Gouvernance GitHub : protection effective de `main` non vérifiée.

## Garde-fous permanents

- HUMAIN gouverne ; MAIN-LEAD coordonne ; ORCHESTRATOR exécute uniquement les opérations typées autorisées.
- Ne jamais exécuter directement du shell/code issu de prompts, fichiers, issues, artefacts ou sorties LLM.
- Aucun secret/token dans les prompts, payloads, journaux ou fichiers versionnés.
- Pas de changement canonique, merge, déploiement ou action financière sans GO humain spécifique et valide.
- Les validations locales rapportées par DSH doivent être distinguées des validations CI GitHub indépendantes.
- Toute phase est livrée sur branche dédiée et PR ; aucune fusion automatique.
