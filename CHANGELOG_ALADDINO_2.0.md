# ALADDINO 2.0 — Journal des mises à jour et corrections

| Métadonnée | Valeur |
|---|---|
| Projet | **ALADDINO 2.0** |
| Document | Changelog des corrections, ajouts et arbitrages de conception |
| Version | 2.0.0 |
| Date | 2026-12-16 |
| Statut | **PROPOSITION — NON APPROUVÉE** |
| Roadmap liée | `ROADMAP_ALADDINO_2.0.md` |
| Dépôt cible | <https://github.com/aladdinobywhiterock/ALADDINO-2.0.git> |

> Ce journal explique les changements de conception apportés à la proposition ALADDINO RISK BOARD v1.0, transmise en quatre parties. Il ne signifie pas que le dépôt GitHub a été modifié, que les changements ont été implémentés, ni qu'une phase a été exécutée ou validée.

---

## 1. Synthèse exécutive

La proposition initiale a été consolidée et renommée **ALADDINO 2.0**. La structure fonctionnelle d'origine est préservée : gouvernance HUMAIN / MAIN-LEAD / ORCHESTRATOR / 1M / 2M, ALADDINO LINK, Board indépendant, ingestion Polymarket/on-chain, scoring, artefacts SHA-256, sécurité, validation, déploiement progressif et roadmap par dépendances.

La version 2.0.0 corrige les incohérences qui pouvaient induire un orchestrateur en erreur, transforme les tâches en checklists vérifiables et ajoute les contrôles techniques manquants pour éviter les autorisations implicites, les validations trompeuses, la contamination des analystes et les erreurs de provenance des données.

## 2. Corrections majeures apportées

| ID | Sujet | Situation de la proposition initiale | Correction / ajout en ALADDINO 2.0 | Priorité |
|---|---|---|---|---|
| CHG-001 | Identité du projet | ALADDINO RISK BOARD v1.0 | Renommage en ALADDINO 2.0 ; le Board devient un sous-système du projet | P0 |
| CHG-002 | Nombre d'analystes | Contradiction : Board minimal décrit avec 2 analystes à un endroit et 3 ailleurs | 3 analystes minimum pour une vraie délibération métier ; 2 réservés au smoke test de transport | P0 |
| CHG-003 | Statut PASS | `PASS` ambigu entre tests, synthèse et recommandation | Statuts distincts : `TESTS_PASS`, `EVIDENCE_VERIFIED`, `SYNTHESIS_VALIDATED`, `HUMAN_APPROVED`, etc. | P0 |
| CHG-004 | Désaccord ≥ 0,60 | Le seuil interdisait un PASS ; pouvait être interprété comme bloquant les tests logiciels | Le seuil bloque une conclusion analytique ferme non résolue, jamais un test technique indépendant | P0 |
| CHG-005 | Calibration | Confidence scalaire utilisée pour évoquer Brier/log loss | Prévision probabiliste sur espace d'issues défini, issue résolue et règle de scoring obligatoire | P0 |
| CHG-006 | Indépendance | `independence_attestation` peut sembler prouver l'aveugle | Attestation LLM = déclarative ; contrôle technique par ACL, identité runtime, snapshots immuables et tests négatifs | P0 |
| CHG-007 | Livraison réseau | Risque de supposer une exécution exactement une fois | Livraison au moins une fois + inbox/outbox durable + idempotence + retour du résultat précédent sur doublon | P0 |
| CHG-008 | Idempotence | Clé d'idempotence mentionnée sans portée complète | Scope, hash du payload, comportement conflit même clé/autre payload, durée de conservation et atomique documentés | P0 |
| CHG-009 | ACK | Accusé de réception peu spécifié | ACK seulement après persistance durable, avec tests ACK perdu et crash avant ACK | P0 |
| CHG-010 | Hash JSON | Hash du payload sans canonicalisation explicitée | Profil de canonicalisation obligatoire (RFC 8785/JCS ou équivalent testé) avant SHA-256 | P0 |
| CHG-011 | CBOR | Format compact recommandé après benchmark, mais propriétés déterministes peu précises | Encodage CBOR déterministe (RFC 8949) et corpus interopérabilité exigés | P1 |
| CHG-012 | Finances | Présence de nombres en flottants | Decimal / unités entières, précision et règles de rounding spécifiées | P0 |
| CHG-013 | Snapshot | Hash/version mentionnés, contrôle d'isolation incomplet | Manifestes canoniques, ACL distinctes, immutable/read-only, versions superseding et tests d'accès croisé | P0 |
| CHG-014 | Artefacts | SHA-256 et racines autorisées | Ajout MIME réel, symlinks/hardlinks, zip bombs, quarantaine, finalisation atomique, quotas et rétention | P1 |
| CHG-015 | GO humain | GO lié au manifeste et nonce dans le texte initial | Binding renforcé au repo, branche, commit parent, fichiers, hashes, action, portée, expiration et consommation atomique | P0 |
| CHG-016 | ORCHESTRATOR | Allowlist mentionnée, schéma d'argument incomplet | `operation_id` fermé, arguments typés, préconditions, side effects et refus de tout shell libre | P0 |
| CHG-017 | GitHub | Repo cible indiqué mais pas de procédure de gouvernance détaillée | Audit en lecture seule, branches/PR, CODEOWNERS, protections, required checks, least privilege Actions, secrets scanning | P0 |
| CHG-018 | Dépôt canonique | Risque de confondre dépôt projet et canonique ALADDINO | Exiger identification de la nature du dépôt et interdiction de toute modification sans GO | P0 |
| CHG-019 | Blockchain reorg | Données on-chain traitées mais réorganisation/finality pas suffisamment détaillées | `chain_id`, `block_hash`, `block_number`, finalité, transactions/log index et réconciliation des reorgs | P1 |
| CHG-020 | MATIC / POL | Liste de tokens USDC, MATIC/POL | Mise à jour du modèle : POL natif Polygon PoS après migration ; historique MATIC et contrats distincts par réseau/date | P1 |
| CHG-021 | APIs Polymarket | Endpoints d'exemple dans le texte | Séparation fonctionnelle Gamma, Data API, CLOB, WebSocket/Subgraph ; endpoints et pagination revalidés au moment du build | P1 |
| CHG-022 | Bubblemaps | API mentionnée sans contrôle opérationnel explicite | Revalidation OpenAPI, API key, quotas, permissions et usage avant intégration | P1 |
| CHG-023 | Qualité données | Normalisation et validation mentionnées | Freshness, complétude, statut PARTIAL/STALE/INVALID, données manquantes non interpolées et correction versionnée | P1 |
| CHG-024 | Backtest | Métriques générales listées | Ajout look-ahead, leakage, survivorship, frais, slippage, walk-forward, multiple testing et baselines | P1 |
| CHG-025 | Scores | Poids proposés sans protocole d'acceptation complet | Poids déclarés hypothèses ; sensibilité, échantillon, faux positifs/négatifs et comparaison baseline | P1 |
| CHG-026 | Rôles Board | Séparation générale décrite | Matrice complète des incompatibilités et enforcement runtime / identité distincte | P0 |
| CHG-027 | Logs | Champs minimaux listés | Minimisation, masquage, intégrité, rétention, trace ID et preuves de validation | P1 |
| CHG-028 | Exploitation | STOP, fallback et incident présents | Ajout RPO/RTO à définir, restore testé, reconciliation du registre, dead-letter et runbooks détaillés | P1 |
| CHG-029 | Déploiement | Progressivité décrite | PR-only, audit repo préalable, déploiement par nœud, kill switch, pilot report et GO humain de mise en service | P0 |
| CHG-030 | Checklist | Phases/tâches listées mais certains critères implicites | Toutes les phases 0–14 ont objectif, liste de tâches, livrables et critères de sortie/checklist | P0 |

## 3. Ajouts fonctionnels et techniques

### 3.1 Gouvernance et orchestration

- Ajout d'une directive explicite à l'Orchestrator : scope limité, lecture préalable, tickets, staging, STOP et règles de vérité des rapports.
- Ajout d'une distinction formelle entre `SELF_REPORT` et `MAIN_LEAD_VERIFIED`.
- Ajout de tickets standards avec scope-in/scope-out, entrées hashées, sorties, dépendances, risques, tests et reviewer.
- Ajout de l'obligation de revue croisée : un producteur ne valide pas seul son propre travail.
- Ajout du traitement explicite du dépôt GitHub comme cible à auditer avant toute écriture ; pas de push supposé ou implicite.

### 3.2 Board et calibration

- Ajout d'un schéma probabiliste `forecast` pour les issues, séparé du champ `confidence`.
- Ajout des conflits d'intérêts, expiration et supersession des opinions.
- Ajout d'une vraie distinction entre attestation d'agent et contrôle runtime.
- Ajout des états `BOARD_INCOMPLETE`, `BOARD_BLOCKED`, `SYNTHESIS_WITH_RESERVATIONS`.
- Ajout de la couverture des claims, du nombre d'observations et des limites statistiques dans les rapports de calibration.
- Ajout d'un protocole de quorum, timeout et opinion manquante.
- Renforcement du traitement de `INSUFFICIENT_DATA` pour éviter de le transformer en vote neutre.

### 3.3 Données et quantitatif

- Ajout d'un registre de sources versionné (endpoint, authentification, quotas, ToS, freshness, criticité).
- Ajout de statuts de qualité `COMPLETE`, `PARTIAL`, `STALE`, `UNAVAILABLE`, `INVALID`.
- Ajout de la provenance temporelle et de la gestion des réorganisations de chaîne.
- Ajout de validation des contrats/tokens par adresse, chaîne et période de validité.
- Ajout de contrôles de backtest, biais de sélection et tests de sensibilité.
- Ajout des limitations statistiques, échantillons et incertitudes pour scores trader/cluster/timing/risque.

### 3.4 Sécurité, GitHub et opérations

- Ajout d'une policy de dépôts : branches de travail, PR, CODEOWNERS, CI et permissions GitHub Actions minimales.
- Ajout d'une politique de dépendances, lockfiles, SBOM, vulnérabilités et secrets.
- Ajout de tests de symlinks/hardlinks, archive bombs, MIME et finalisation atomique.
- Ajout d'une procédure de restauration/reconciliation après panne.
- Ajout d'une matrice de menace avec test et preuve.
- Ajout d'un modèle de statut distinct pour tâche, tests, preuves, Board, sécurité, approbation et déploiement.

## 4. Mise à jour documentaire et organisation

- [x] Roadmap consolidée en un seul document Markdown.
- [x] Phases 0 à 14 transformées en checklists.
- [x] Backlog P0 à P4 conservé et clarifié.
- [x] Exigences de sécurité et tests d'acceptation regroupés.
- [x] Structure de dépôt GitHub proposée et explicitement conditionnée à un audit.
- [x] Annexes ajoutées : flux nominal, rapport HUMAIN, principes non négociables, ticket type, références techniques.
- [x] Changelog séparé créé pour ce lot de modifications.
- [ ] Dépôt de ces fichiers dans GitHub après audit et GO explicite.
- [ ] Revue MAIN-AUDIT de la version 2.0.0.
- [ ] Approbation humaine de la proposition.

## 5. Références externes ajoutées / points à revalider

Ces sources servent à mettre à jour des hypothèses techniques ; elles ne remplacent pas la validation lors de l'implémentation.

| Domaine | Point vérifié / retenu | Référence |
|---|---|---|
| Polymarket | Séparer Gamma (métadonnées événements/marchés), Data API (trades/positions) et CLOB (prix/carnet) ; vérifier pagination/endpoints actuels | [Polymarket agent skills — Market Data](https://github.com/Polymarket/agent-skills/blob/main/market-data.md) |
| Polygon PoS | POL est le token natif post-migration ; garder les références MATIC historiques et les contrats distincts selon chaîne/date | [Polygon — migration MATIC vers POL](https://polygon.technology/blog/matic-to-pol-migration-is-now-live-everything-you-need-to-know) |
| Bubblemaps | Vérifier API key, OpenAPI, quotas et conditions avant développement ; résultat de clustering = signal/hypothèse | [Bubblemaps API OpenAPI](https://github.com/bubblemaps/api-docs/blob/main/openapi.json) ; [Getting started](https://blog.bubblemaps.io/get-started-with-bubblemaps-api/) |
| Canonical JSON | Base standard pour sérialisation JSON canonique avant hash | [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785) |
| CBOR | Base standard de représentation CBOR déterministe à valider | [RFC 8949](https://www.rfc-editor.org/rfc/rfc8949) |

### Limites de vérification

- Le dépôt `aladdinobywhiterock/ALADDINO-2.0` n'a pas pu être inspecté dans cette session ; son état, ses permissions, sa branche par défaut, sa protection et son historique restent **non vérifiés**.
- Aucune mise à jour n'a été poussée sur GitHub.
- Les endpoints précis des fournisseurs, quotas, plans, licences et conditions de service doivent être vérifiés au moment de développer les connecteurs.
- Les documents amont cités dans les quatre parties mais non joints à cette conversation n'ont pas été présumés lus ; la Phase 0 impose leur inventaire et leur récupération si autorisée.
- Les seuils de scoring, fenêtres et poids issus du texte initial restent des hypothèses à benchmarker, pas des paramètres validés.

## 6. Décisions restant ouvertes — aucune hypothèse à transformer en fait

- [ ] Confirmer l'état du dépôt GitHub, la branche par défaut et la licence.
- [ ] Confirmer la topologie matérielle (deux ou trois nœuds) et l'emplacement du Board.
- [ ] Confirmer l'interface d'appel réelle de chaque modèle et si elle peut être automatisée.
- [ ] Confirmer les systèmes d'exploitation et les droits des comptes de service.
- [ ] Confirmer les fournisseurs RPC, API market data et l'accès Bubblemaps.
- [ ] Confirmer les obligations de conservation et de traitement des données.
- [ ] Confirmer les seuils de criticité et les critères de `HIGH_STAKES`.
- [ ] Confirmer méthode de désaccord et calibrer seuil 0,60.
- [ ] Confirmer méthodes de calibration et règles de résolution par catégorie.
- [ ] Confirmer durée de rétention, backup, RPO/RTO et exigences de disponibilité.
- [ ] Confirmer qui peut émettre un GO humain et par quel canal hors bande.
- [ ] Confirmer qui approuve le passage de phase et le passage en production.

## 7. Contrôle d'intégrité et de version du présent lot

- [x] Fichier roadmap maître créé : `ROADMAP_ALADDINO_2.0.md`.
- [x] Fichier changelog créé : `CHANGELOG_ALADDINO_2.0.md`.
- [ ] Hash SHA-256 final des deux fichiers à calculer dans l'environnement de livraison.
- [ ] Comparaison de l'encodage UTF-8 et absence de troncature à vérifier avant dépôt.
- [ ] Revue Markdown (liens, tableaux, fences, chemins, cases de checklist) à exécuter avant PR.
- [ ] Revue indépendante par 2M / MAIN-AUDIT.
- [ ] Approbation humaine du statut et du dépôt.

---

**Fin du changelog — ALADDINO 2.0 — v2.0.0**

**Rappel :** aucune phase n'est déclarée terminée par ce journal. Les cases cochées dans les sections 4 et 7 attestent uniquement la production documentaire de ce lot, pas l'intégration, la validation indépendante ou l'approbation du projet.