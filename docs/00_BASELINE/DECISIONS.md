# Registre des décisions — Phase 0

| ID | Sujet | État | Décision / fait | Preuve / condition |
|---|---|---|---|---|
| DEC-0001 | Roadmap v2.0.0 | PROPOSED | Document maître fourni par le propriétaire ; non approuvé en l'état | ROADMAP_ALADDINO_2.0.md |
| DEC-0002 | Changelog v2.0.0 | PROPOSED | Historique associé fourni par le propriétaire ; non approuvé en l'état | CHANGELOG_ALADDINO_2.0.md |
| DEC-0003 | Dépôt GitHub | VERIFIED | Dépôt public, branche main observée ; état et fichiers listés dans l'audit | REPOSITORY_AUDIT.md |
| DEC-0004 | PR #2 | VERIFIED | PR ouverte, non fusionnée au moment de l'audit | GitHub API snapshot |
| DEC-0005 | Environnement PC | UNKNOWN | Un poste Windows a été décrit par Antigravity ; rôle logique non confirmé et preuves brutes/revue indépendante manquantes | ENVIRONMENT_INVENTORY.md et PHASE0-001_LOCAL_COLLECTION_REPORT.md |
| DEC-0006 | Stack applicative | UNKNOWN | Aucun manifeste ni code applicatif repéré sur main | REPOSITORY_AUDIT.md |
| DEC-0007 | Passage Phase 1 | BLOCKED | Attend la complétion et l'approbation de Phase 0 | ACCEPTANCE_CRITERIA.md |
| DEC-0008 | Attribution PC-A au poste Windows | PENDING_HUMAN | Aucune attribution décidée ; PC-A reste une hypothèse non approuvée | Réponse explicite du propriétaire à OPEN_QUESTIONS.md |
| DEC-0009 | Existence et rôles PC-B / PC-C | UNKNOWN | Aucun inventaire vérifié à ce jour | Rapport indépendant et inventaires des autres nœuds éventuels |

Les propositions de conception ne deviennent des décisions approuvées qu'après enregistrement de l'autorité, date, portée et preuve d'approbation.


| DEC-0010 | Reproduction de l'inventaire du poste Windows | REPORTED_TO_MAIN_AUDIT | Une seconde collecte Antigravity a reproduit les principaux constats matériels, logiciels, disques et routes ; preuves expurgées consignées dans PHASE0-002_ANTIGRAVITY_REPRODUCTION_REPORT.md. Pas encore de revue indépendante. | Rapport PHASE0-002 ; contre-vérification DeepSeekHarness et revue MAIN-AUDIT à obtenir |
| DEC-0011 | WSL/Hyper-V et VirtualBox comme mécanisme d'isolation ALADDINO | UNKNOWN | Interfaces et routes virtuelles présentes, mais leur finalité et leur configuration de sécurité ne sont pas établies. | Réponse propriétaire et inventaire autorisé |

## Decisions ajoutees apres DEV-024 (2026-12-17)

| # | Decision | Motif |
|---|---|---|
| D-14 | Identite de noeud : token secret retourne une seule fois, stocke hashe SHA-256 | DEV-029 |
| D-15 | Matrice Action x Zone x Role (18 actions, 10 zones, 11 roles) | DEV-029 |
| D-16 | Middleware X-Node-Token sur routes sensibles, mode LEGACY si aucun noeud | DEV-031 |
| D-17 | Operations reelles dans un sandbox (staging/canonical/deploy/deploy_backup), pas dans le vrai depot Git | DEV-033 |
| D-18 | Journal d'audit SQLite separe (audit.db), expose via GET /api/audit | DEV-033 |
| D-19 | Tickets structures (9 kinds) : DIFF_JSON par paires find/replace exactes, CODE avec criteres d'acceptation, owner 1M/2M uniquement | DEV-034 |
| D-20 | UI : patch global window.fetch pour injecter X-Node-Token, stockage localStorage | DEV-032 |
| D-21 | `data/` entierement ignore par git (SQLite WAL, sandbox, audit) | DEV-028 |


## Propositions PHASE0-003 — non approuvées

| ID | Sujet | État | Proposition | Condition d'approbation |
|---|---|---|---|---|
| DEC-0012 | Topologie (Q-03) | APPROVED_BY_HUMAN — 2026-12-18 | Option A : un hôte, avec séparation logique des services/nœuds. Choix cohérent avec l'infrastructure actuellement disponible ; B/C reportées jusqu'à existence et inventaire d'une infrastructure multi-hôtes. Révision possible lors de la spécification du transport mTLS. | Instruction explicite du propriétaire dans la conversation du 2026-12-18 ; portée : architecture mono-hôte logique, sans attribution de rôles PC-A/B/C. |
| DEC-0013 | Gestion des secrets (Q-05) | APPROVED_BY_HUMAN — 2026-12-18 | Option A : variables d'environnement, mécanisme existant conservé pour le stade actuel. Aucun coffre OS ni gestionnaire centralisé introduit. Révision si déploiement multi-hôtes ou besoin de secrets persistés. Aucun secret réel ni valeur sensible n'est autorisé dans le dépôt, les prompts ou les journaux. | Instruction explicite du propriétaire dans la conversation du 2026-12-18 ; portée : configuration actuelle mono-hôte. |

Les décisions DEC-0012 et DEC-0013 sont approuvées par HUMAIN le 2026-12-18 dans la portée indiquée. Elles autorisent la spécification et les tests locaux simulés ; elles n'autorisent pas à elles seules l'ouverture de ports, l'exposition réseau, la création ou le déploiement de secrets réels, ni la mise en production d'un transport mTLS.
