# PHASE-DEV-034 — Phase 9 : tickets structures + dispatch MAIN-LEAD -> 1M/2M

## Contenu

- `src/aladdino/adapters/tickets.py` :
  - `TicketKind` ferme (CODE, DIFF_JSON, DOCUMENT, AUDIT, TEST, BENCHMARK, SCHEMA, PROMPT, RESEARCH).
  - `Ticket` : ticket_id, kind, objective, scope, input_hashes, expected_outputs, constraints, acceptance_criteria, risk, deadline, dependencies, owner (1M ou 2M), find_replace_pairs.
  - Regles de validation : DIFF_JSON exige `find_replace_pairs` (dict avec `find` non vide str et `replace` str — pas de diff unifie) ; CODE exige `acceptance_criteria` ; owner limite a 1M/2M ; risk dans LOW/MEDIUM/HIGH/CRITICAL.
- `src/aladdino/adapters/node_client.py` :
  - `NodeClient(base_url, token=None, timeout=5.0)` : `create_task(payload)` (auto-ajoute un `title` si absent), `get_task(task_id)`, `run_task(task_id)` (POST avec body `{}`), `list_tasks()`.
  - Injecte `X-Node-Token` si `token` non vide (compat DEV-031).
- `src/aladdino/adapters/ticket_dispatcher.py` :
  - `TicketDispatcher(client)` : `dispatch(ticket)` cree une tache via `echo_analysis` avec le ticket dans le payload ; `poll` retourne le statut courant + self_report ; `wait_for_result(timeout)` appelle `run_task` puis poll jusqu'a un etat terminal (DONE/COMPLETED/ERROR/FAILED/BLOCKED) ; `verify(task_id, ticket_id)` distingue SELF_REPORT (producteur) de MAIN_LEAD_VERIFIED.
- `tests/test_dev034_adapters_tickets.py` : 16 tests.

## Regles

- Un ticket ne peut etre assigne qu'a 1M ou 2M (jamais ORCHESTRATOR, MAIN-LEAD, ANALYST).
- `DIFF_JSON` refuse toute forme de diff unifie : uniquement des paires `find`/`replace` exactes.
- `CODE` exige au moins un critere d'acceptation.
- `verify()` separe explicitement la verification MAIN-LEAD de la declaration producteur.
- Aucun canal direct 1M <-> 2M : MAIN-LEAD dispatche via le serveur (les deux parlent a la meme API).

## Limites

- Le serveur ne route pas encore automatiquement vers un agent 1M vs 2M selon `owner` : la task est creee avec `preferred_role=None` et assignee au premier agent disponible (`echo_analysis`). Un vrai routage par role reste a faire.
- Pas de generation de `DIFF_JSON` par 1M ni d'application de `find_replace_pairs` par 2M.
- Pas de test adversarial (ticket malforme, owner falsifie, etc.) au-dela de la validation du dataclass.
- Pas de stockage durable des tickets en dehors du payload de la task.

## Validation

- ``python -m pytest -q tests`` -> **404 passed**.
