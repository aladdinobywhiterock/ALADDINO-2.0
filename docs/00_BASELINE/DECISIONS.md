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


## Propositions PHASE0-003 — approuvées par HUMAIN le 2026-12-18 (historique du libellé « non approuvées » corrigé par DEV-042)

| ID | Sujet | État | Proposition | Condition d'approbation |
|---|---|---|---|---|
| DEC-0012 | Topologie (Q-03) | APPROVED_BY_HUMAN — 2026-12-18 | Option A : un hôte, avec séparation logique des services/nœuds. Choix cohérent avec l'infrastructure actuellement disponible ; B/C reportées jusqu'à existence et inventaire d'une infrastructure multi-hôtes. Révision possible lors de la spécification du transport mTLS. | Instruction explicite du propriétaire dans la conversation du 2026-12-18 ; portée : architecture mono-hôte logique, sans attribution de rôles PC-A/B/C. |
| DEC-0013 | Gestion des secrets (Q-05) | APPROVED_BY_HUMAN — 2026-12-18 | Option A : variables d'environnement, mécanisme existant conservé pour le stade actuel. Aucun coffre OS ni gestionnaire centralisé introduit. Révision si déploiement multi-hôtes ou besoin de secrets persistés. Aucun secret réel ni valeur sensible n'est autorisé dans le dépôt, les prompts ou les journaux. | Instruction explicite du propriétaire dans la conversation du 2026-12-18 ; portée : configuration actuelle mono-hôte. |

Les décisions DEC-0012 et DEC-0013 sont approuvées par HUMAIN le 2026-12-18 dans la portée indiquée. Elles autorisent la spécification et les tests locaux simulés ; elles n'autorisent pas à elles seules l'ouverture de ports, l'exposition réseau, la création ou le déploiement de secrets réels, ni la mise en production d'un transport mTLS.


## Décisions humaines complémentaires — 2026-12-18

| ID | Sujet | État | Décision / portée | Preuve / condition |
|---|---|---|---|---|
| DEC-0014 | Poste principal et périmètre des machines | APPROVED_BY_HUMAN — 2026-12-18 | Le poste Windows HP OMEN (hostname VR) est désigné comme poste principal du projet. En cohérence avec Q-03=A, un seul hôte avec séparation logique ; aucun autre PC, serveur ou VM n'est un nœud distinct. VirtualBox Host-Only ×2 et vEthernet WSL/Hyper-V sont des interfaces locales du même hôte. Cette décision de périmètre ne vaut pas vérification technique indépendante. | Instruction explicite HUMAIN dans la conversation du 2026-12-18 ; inventaire et revue MAIN-AUDIT encore requis. |
| DEC-0015 | Attribution des dossiers | APPROVED_BY_HUMAN — 2026-12-18 | Emplacement canonique déclaré : `V:\\10_PROJECTS\\ALADDINO 2.0`. Legacy : `ALADDINO`, `ALADDINO 1.0`, `ORCHESTRATOR`, `SANDBOX`. Hors périmètre : `CAROL`, `CARTER`, `APP_IA`, `UPGRADE`, `test_orch_sandbox`, `test_sandbox_patchgate`. Aucun dossier staging n'est actuellement attribué ; `ALADDINO 2.0-staging` reste une proposition future, et les branches dédiées assurent le staging logique dans l'intervalle. Les observations de présence de `.git`/HEAD restent FACT_REPORTED jusqu'à vérification MAIN-AUDIT. | Instruction explicite HUMAIN dans la conversation du 2026-12-18 ; divergence `.git` à examiner par MAIN-AUDIT. |
| DEC-0016 | TEMP/TMP | APPROVED_BY_HUMAN — 2026-12-18 | Séparation stricte des répertoires temporaires décidée à terme. La redirection actuelle rapportée vers `V:\\10_PROJECTS\\CAROL\\.tmp` reste FACT_REPORTED jusqu'à reproduction. Aucun changement de configuration locale n'est autorisé par cette décision. | Instruction explicite HUMAIN dans la conversation du 2026-12-18 ; re-mesure indépendante requise. |
| DEC-0017 | Sources externes | APPROVED_BY_HUMAN — 2026-12-18 | Polymarket, RPC/on-chain Polygon et Bubblemaps sont des sources envisagées dans le cadre OFFLINE ONLY. Aucun appel réseau réel n'est autorisé pendant Phase 0. ToS, licences et quotas doivent être documentés avant toute ingestion réelle. | Instruction explicite HUMAIN ; aucune autorisation réseau, aucun connecteur réel. |
| DEC-0018 | Workloads WL-001 à WL-005 | APPROVED_BY_HUMAN — 2026-12-18 | Mesures autorisées uniquement sur des entrées synthétiques figées, sans réseau ni données de production. Tout workload non mesuré doit être documenté comme tel. | Instruction explicite HUMAIN ; aucune mesure production ou collecte externe. |
| DEC-0019 | Validation du threat model | APPROVED_BY_HUMAN à 2026-12-18 | Le modèle de menace `docs/00_BASELINE/THREAT_MODEL.md` tel que revu par PR #29 (entrée routage 1M/2M obsolète retirée ; 4 surfaces DEV-036→040 ajoutées) est approuvé comme modèle de référence pour Phase 0. Les 8 menaces non couvertes sont acceptées comme risques résiduels connus. L'angle mort opérateur local hostile est reconnu sans mitigation exigée avant Phase 1. Réévaluation obligatoire avant ouverture réseau, déploiement multi-hôtes ou activation LINK. | Décision explicite HUMAIN dans la conversation du 2026-12-18 ; revue documentaire préalable PR #29 et brouillon MAIN-AUDIT PR #30 (DRAFT/NOT_SIGNED). |
| DEC-0020 | Démarrage Phase 1 | APPROVED_BY_HUMAN — 2026-12-18 | Phase 1 ne démarre pas avant clôture formelle et approbation de Phase 0. | Instruction explicite HUMAIN ; critères de sortie Phase 0 à satisfaire. |
| DEC-0021 | LINK / transport connecté | APPROVED_BY_HUMAN — 2026-12-18 | Aucun transport connecté, socket, certificat réel ou déploiement. Toute évolution exige un GO HUMAIN distinct et explicite. | Instruction explicite HUMAIN ; aucun GO réseau/transport/déploiement accordé. |
| DEC-0022 | Q-06 - Sources externes (ToS/licences/quotas) | APPROVED_BY_HUMAN à 2026-12-18 | Q-06 est fermée. Sources Polymarket, RPC/on-chain Polygon et Bubblemaps restent envisagées en OFFLINE ONLY pendant Phase 0 (DEC-0017). Aucune vérification ToS/licence/quota n'est requise avant la clôture de Phase 0. La vérification contractuelle est reportée à l'ouverture d'une phase d'ingestion réseau réelle, qui exigera une décision HUMAIN distincte. Aucun appel réseau réel n'est autorisé. | Décision explicite HUMAIN dans la conversation du 2026-12-18. |

Ces décisions documentent le périmètre et les interdictions ; elles ne requalifient aucune collecte en FACT_VERIFIED. DEC-0012/0013 demeurent les décisions canoniques Q-03/Q-05.
