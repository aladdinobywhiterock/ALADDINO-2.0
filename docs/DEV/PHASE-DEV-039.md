# PHASE-DEV-039 — File ROLE_UNAVAILABLE et retry idempotent

## Objectif
Remplacer l'échec 409 immédiat dû à l'absence d'agent disponible pour le rôle demandé par une mise en attente durable, puis une reprise explicite, idempotente et bornée. Aucun fallback silencieux 1M/2M.

## Livré sur la branche
- Migrations SQLite v4/v5 : table role_retry_queue, unicité de task_id, clé stable role-unavailable:<task_id>, états PENDING / PROCESSING / COMPLETED / EXHAUSTED / FAILED, puis colonnes lease_until/lease_token et index d'expiration.
- Enqueue idempotent depuis OrchestratorEngine.execute_task lorsqu'une réservation atomique échoue avec NoEligibleAgentError.
- Claim atomique des lignes échues, évitant le double traitement par plusieurs workers ; lease temporaire, récupération des leases expirés et token de fencing qui empêche un ancien worker de finaliser le retry d'un nouveau worker.
- Backoff exponentiel borné (1 à 60 secondes), maximum 5 tentatives par défaut, épuisement terminal.
- Audit des événements d'enqueue et de traitement.
- GET /api/role-retries pour consultation ; POST /api/role-retries/process pour déclencher explicitement le traitement, protégé par _require_node_auth(Action.EXECUTE_ALLOWLISTED, Zone.CANONICAL) : rôle ORCHESTRATOR requis en mode strict ; compatibilité LEGACY maintenue lorsqu'aucun nœud n'est enregistré ; le body exige aussi confirm=true.
- Aucun thread de fond, aucune exécution implicite, aucun fallback vers un autre rôle.

## Validation
- Tests ajoutés dans tests/test_dev039_role_retry_queue.py : idempotence, persistance, disponibilité différée pour agent non assigné et agent assigné/BUSY, claim concurrent, récupération/fencing de lease, backoff/épuisement, endpoints.
- Mise à jour du test de migration pour v4/v5 et test d'upgrade depuis un schéma v4 existant.
- MAIN-LEAD n'a pas exécuté Python localement. Attendre le rapport DSH et la CI GitHub sur le HEAD final. La PR #15 est ouverte sur la branche agrégée DEV-037/038.

## Dépendances et séquencement
- Branche créée depuis le HEAD agrégé DEV-037/038 96293ebdbb4069b5ee717173ecf9d68ae0c71e60.
- PR #13 (DEV-037 + DEV-038) doit être intégrée à main avant retarget/merge de DEV-039.
- Aucun merge ni changement de main sans GO humain distinct.
