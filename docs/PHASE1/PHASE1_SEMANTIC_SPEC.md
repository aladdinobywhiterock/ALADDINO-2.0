# Spécification sémantique — Phase 1 (ALADDINO 2.0)

**Date :** 2026-12-29  
**Statut :** `PROPOSED` (à relire avant exécution)  
**Prérequis :** `PHASE0-001` clôturée et approuvée par HUMAIN (`37a175c`).

---

## 1. Objectif de la Phase 1

Préparer et valider les spécifications et briques atomiques de Phase 1 sans suppositions d'environnement non vérifiées, en maintenant les garde-fous de sécurité (aucun secret en clair, aucune exposition réseau non autorisée, tests locaux + CI verts).

---

## 2. Tickets atomiques proposés

### `PHASE1-001` — Contrat sémantique d'orchestration & validation des états
- **Périmètre :** formaliser les invariants de transition (`TODO` → `IN_PROGRESS` → `DONE`/`BLOCKED`), l'idempotence des commandes et la traçabilité d'audit.
- **Critères d'acceptation :**
  - Schéma des transitions et erreurs normalisées documenté.
  - Tests unitaires couvrant les transitions invalides et la reprise après échec.

### `PHASE1-002` — Intégration contrôlée des adaptateurs et observabilité
- **Périmètre :** aligner les adaptateurs de modèles/outils sur les contraintes de sécurité (`security_guard.py`, journalisation structurée sans fuite de secrets).
- **Critères d'acceptation :**
  - Aucune clé/token journalisé ; rédaction vérifiée par tests.
  - Métriques d'exécution cohérentes avec `METRICS_BASELINE.csv`.

### `PHASE1-003` — Durcissement LINK / transport inter-nœuds (conditionnel)
- **Périmètre :** spécifier le protocole `HELLO/CAPABILITIES`, retry/backoff/DLQ et mTLS selon `DEC-0012/0013/0014` (mono-hôte logique).
- **Critères d'acceptation :**
  - Spécification validée par HUMAIN avant toute ouverture de port ou socket.
  - Tests simulés offline passants sans exposition réseau réelle.
