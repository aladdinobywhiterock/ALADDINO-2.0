# PHASE-DEV-036 — Routage effectif des tickets selon owner 1M/2M

**Statut :** BRIEF READY / TODO  
**Branche :** `ai/PHASE-DEV-036-role-routing`  
**Base :** `main` @ `b81d7ef0ed683630ed8d99d580df1af7b2187610`

## 1. Constat vérifié

DEV-034 a introduit :
- `Ticket.owner`, limité à `1M` ou `2M` ;
- `TicketDispatcher` pour créer, suivre et vérifier les tâches ;
- `NodeClient` pour appeler l'API locale.

Mais `TicketDispatcher.dispatch()` construit actuellement le payload avec `"preferred_role": None`. Le champ owner du ticket est donc perdu au dispatch. Le serveur assigne alors selon le comportement générique de disponibilité, et non selon l'owner demandé.

## 2. Objectif

Faire du champ `Ticket.owner` une contrainte de routage effective, validée et appliquée côté serveur, tout en maintenant la séparation des rôles et les contrôles d'identité existants.

## 3. Périmètre

1. Tracer le chemin de création de tâche, validation du payload, sélection d'agent et persistance de l'assignation dans `server.py`, `coordinator.py`, `executor.py`.
2. Faire transmettre l'owner depuis `TicketDispatcher.dispatch()` sous le nom de champ déjà prévu par l'API (`preferred_role`) ou proposer un contrat explicite documenté si le modèle actuel ne le permet pas.
3. Vérifier côté serveur que la valeur est un rôle autorisé et qu'elle correspond à un agent enregistré éligible. Ne pas accepter un identifiant d'agent arbitraire fourni par le client.
4. Si aucun agent du rôle demandé n'est disponible, retourner un état/erreur explicite (ex. ROLE_UNAVAILABLE) ; ne jamais basculer silencieusement vers l'autre rôle ou vers le premier agent libre.
5. Persister et exposer le rôle et l'identifiant de l'agent réellement assigné, sans exposer de secret.
6. Préserver les appels existants qui ne spécifient pas de rôle, sauf si une politique de sécurité exige explicitement un changement ; documenter cette compatibilité.

## 4. Hors périmètre

- Création ou configuration réelle de nœuds distants.
- mTLS, certificats, réseau inter-nœuds et décisions de topologie (Q-03).
- HELLO/CAPABILITIES, retry/backoff/DLQ.
- UI Operations/Audit et UI Red Team / Fact-Checker / Risk Officer (lot séparé).
- Merge, déploiement, modification de main ou ouverture de ports.

## 5. Critères d'acceptation

- [ ] Un ticket owner=1M est assigné à un agent du rôle 1M et jamais à 2M.
- [ ] Un ticket owner=2M est assigné à un agent du rôle 2M et jamais à 1M.
- [ ] Rôle absent/inactif/occupé : refus ou attente explicite, sans fallback silencieux.
- [ ] Un client ne peut pas usurper un rôle non autorisé ou forcer un agent par ID.
- [ ] Plusieurs agents du même rôle : règle de sélection déterministe, documentée et testée.
- [ ] Séparation producteur/reviewer maintenue ; aucun agent ne valide son propre travail.
- [ ] L'assignation effective (agent + rôle) est consultable dans l'état de tâche/exécution et les résultats dispatcher.
- [ ] Tests négatifs : valeur de rôle invalide, agent absent, agent occupé, concurrence, mismatch owner/role, payload malformé.
- [ ] Tests de non-régression du dispatch legacy sans owner explicite et de l'API existante.
- [ ] Aucun token/secret dans le payload, les journaux ou les fichiers versionnés.
- [ ] Suite complète `python -m pytest -q tests` exécutée ; rapport exact, sans reprendre le compte historique 404.
- [ ] Diff relu ; `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md` synchronisés.

## 6. Plan de tests minimal

- Tests unitaires de `TicketDispatcher` : owner 1M/2M transmis et sérialisé.
- Tests API/intégration : sélection de l'agent selon rôle côté serveur.
- Cas rôle absent, rôle occupé, rôle invalide et agent ID forgé.
- Cas concurrence : deux tickets simultanés du même rôle ne réservent pas le même agent.
- Cas multi-agent : sélection stable et non biaisée selon règle documentée.
- Régression : ticket sans owner explicite conserve le comportement de compatibilité convenu.
- Vérifier que les statuts TODO/IN_PROGRESS/BLOCKED/ERROR restent cohérents après échec de routage.

## 7. Consignes d'implémentation

- Respecter les transactions/réservations atomiques déjà présentes ; ne pas faire un simple `list_agents()` puis assignation non atomique.
- Réutiliser les rôles du domaine (`AgentRole`) et les invariants de l'orchestrateur ; éviter une seconde table de rôles.
- Le serveur est l'autorité : le payload client exprime une préférence/contrainte, il ne prouve pas l'identité.
- Ne pas modifier le workflow CI ni affaiblir les contrôles.
- Ne pas introduire de dépendance externe sans justification.
- Ne pas changer le défaut d'isolation thread/process.
- Si le code actuel ne permet pas de distinguer « indisponible » de « absent », ajouter une erreur métier stable et testée.

## 8. Livrables attendus

- Code ciblé dans `ticket_dispatcher.py` et le point serveur/coordinator approprié.
- `tests/test_dev036_role_routing.py`.
- Mise à jour de la présente fiche avec résultats réels.
- Mise à jour du registre, de l'état projet et du journal de transmission.
- Commit(s) sur la branche dédiée ; pas de merge.

## 9. Rapport final DSH

Fournir uniquement :
- commit(s) et fichiers touchés ;
- comportement de routage effectivement implémenté ;
- résultats des tests ciblés et de la suite complète ;
- limites et cas non couverts ;
- confirmation working tree propre ;
- confirmation qu'aucune fusion/main/déploiement n'a été effectué.
