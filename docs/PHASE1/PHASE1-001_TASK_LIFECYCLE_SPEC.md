# PHASE1-001 — Contrat sémantique du cycle de vie des tâches

**Statut :** spécification proposée, offline only  
**Date :** 2026-12-29  
**Autorité :** HUMAIN  
**Références :** `docs/DEV/ENGINE_INTERFACES.md`, `docs/DEV/EXECUTOR_ISOLATION.md`, `TASKS.md`, `AGENTS.md`

## 1. Objectif et limites

Définir un contrat vérifiable et indépendant des fournisseurs pour créer, qualifier, attribuer, approuver, exécuter, auditer et terminer une tâche ALADDINO.

Ce document est une spécification sémantique. Il ne modifie aucun comportement runtime et n'autorise aucun accès réseau, transport LINK, socket/port, secret ou certificat réel, transaction, écriture sur le poste local ou déploiement. Les essais futurs de cette tranche doivent utiliser des fixtures et doubles offline.

La roadmap produit demeure PROPOSITION tant que AUDIT-001 n'est pas approuvée. Cette spécification ne vaut pas approbation du brief produit.

## 2. Vocabulaire normatif

- **HUMAIN** : autorité qui prend les décisions et délivre les GO explicites.
- **MAIN-LEAD** : coordonne, prépare les tâches et contrôle leur état ; ne s'attribue pas une autorité d'approbation.
- **ORCHESTRATOR** : exécute uniquement une opération typée, enregistrée dans une allowlist, après satisfaction des préconditions et autorisations.
- **Producteur** : agent qui propose un résultat ou un artefact.
- **Vérificateur** : agent distinct qui contrôle les critères ; il ne doit pas être confondu avec le producteur lorsque la séparation est exigée.
- **GO** : autorisation humaine explicite, liée à une action, une cible, une portée, une durée et des conditions. Une approbation de tâche générique n'est pas un GO réseau ou financier.

Les termes MUST/DOIT et MUST NOT/NE DOIT PAS expriment des invariants cibles. Ils ne prétendent pas que le code actuel les applique déjà tous.

## 3. Modèle minimal d'une tâche

Une tâche doit être représentable par les champs conceptuels suivants :

| Champ | Sémantique |
|---|---|
| `task_id` | Identifiant stable et unique. |
| `kind` | Type fermé déterminant le schéma d'entrée et l'opération autorisée. |
| `status` | État du cycle de vie, jamais une preuve d'approbation à lui seul. |
| `created_by` | Acteur à l'origine de la proposition ; valeur traçable, non auto-authentifiante. |
| `assigned_agent_id` | Agent sélectionné par le coordinateur, non fourni librement par un payload non fiable. |
| `dependencies` | Identifiants de tâches préalables ; cycles interdits. |
| `acceptance_criteria` | Conditions observables, testables et propres à la tâche. |
| `requires_human_approval` | Exigence calculée côté serveur selon le type et la politique ; le client ne peut pas la désactiver. |
| `approval_id` | Référence vers une décision humaine persistée, lorsqu'elle est requise. |
| `operation_id` | Opération typée et allowlistée ; aucune commande arbitraire. |
| `attempt` | Numéro d'essai monotone pour distinguer retries et exécutions. |
| `correlation_id` | Corrélation des messages, exécutions et événements d'audit. |

Les champs ci-dessus décrivent un contrat logique ; ils ne constituent pas une demande de migration de schéma.

## 4. États et transitions

États actuellement documentés dans `ENGINE_INTERFACES.md` : `TODO`, `IN_PROGRESS`, `BLOCKED`, `DONE`.

Transitions permises à conserver et tester :

- `TODO → IN_PROGRESS` ou `TODO → BLOCKED`
- `IN_PROGRESS → DONE`, `IN_PROGRESS → BLOCKED` ou retour explicite `IN_PROGRESS → TODO` si l'exécution est annulée avant tout effet durable
- `BLOCKED → TODO` après résolution documentée du blocage, ou `BLOCKED → IN_PROGRESS` si les préconditions sont rétablies et la reprise autorisée
- `DONE` est terminal ; aucune réouverture silencieuse. Une correction doit créer une nouvelle tâche liée.

Invariants :
1. Une tâche ne passe à `DONE` que si les critères d'acceptation sont vérifiés et les preuves attachées.
2. Une tâche avec dépendances ne démarre pas tant que toutes ne sont pas `DONE`.
3. Un cycle de dépendances est rejeté avant persistance.
4. Toute transition refusée laisse l'état et l'audit cohérents.
5. `BLOCKED` exige une raison structurée et une condition de déblocage observable.

## 5. Approbation humaine

1. L'exigence d'approbation est imposée côté serveur par type d'opération et politique ; le client ne peut que demander un niveau plus strict.
2. Une approbation est liée à un `task_id`, un `operation_id`, un résumé immuable de l'entrée, une portée et un identifiant de décision.
3. Une décision doit être authentifiée par un mécanisme approuvé ; un champ client `decided_by` n'est pas une identité vérifiée.
4. Une approbation ne peut être consommée qu'une fois et ne s'applique pas à une entrée modifiée.
5. Les décisions concurrentes sont atomiques : une seule transition depuis `PENDING` peut réussir.
6. Refus, expiration, révocation ou modification de portée bloquent l'exécution.
7. L'approbation d'une tâche ne confère jamais de permission implicite pour réseau, LINK, secret, transaction, déploiement ou modification canonique.

**Écart connu à arbitrer :** l'authentification forte de l'identité de l'approbateur et la signature cryptographique du GO sont encore des questions ouvertes (Q-08, Q-12). Aucun mécanisme cryptographique nouveau n'est présumé livré par ce document.

## 6. Attribution et séparation des rôles

- L'agent est sélectionné à partir de son statut, de son rôle et de ses capacités déclarées ; la sélection est revalidée au moment de l'exécution.
- Les tâches exigeant une revue indépendante doivent interdire l'identité producteur = vérificateur.
- L'indisponibilité d'un agent ne déclenche ni fallback de rôle implicite ni boucle de retry infinie.
- L'identité et les capacités annoncées par un agent sont des données non fiables tant qu'elles ne sont pas validées par le registre et la politique.
- MAIN-LEAD coordonne ; il ne transforme pas une sortie de modèle en instruction exécutable.

## 7. Exécution typée et sécurité

- Chaque tâche référence un `operation_id` d'une allowlist fermée.
- Aucune commande shell, script, SQL ou code reçu d'un prompt, fichier, issue, modèle ou agent n'est exécuté directement.
- Les entrées sont validées contre un schéma fermé ; champs inconnus ou types ambigus sont rejetés.
- Les secrets ne figurent ni dans les prompts, ni dans les événements d'audit, ni dans les erreurs, ni dans les artefacts versionnés.
- Les opérations ayant des effets externes restent désactivées en Phase 1 offline tant qu'un GO HUMAIN distinct n'en définit pas précisément la portée.
- Le mode process existant reste opt-in et ne constitue pas un sandbox OS ; aucun isolement de sécurité supplémentaire n'est supposé.

## 8. Idempotence, retries et reprise

- Chaque tentative porte un identifiant stable et un numéro monotone.
- Un retry ne doit pas dupliquer un effet durable ; les opérations mutantes doivent fournir une clé d'idempotence et une frontière transactionnelle.
- Les retries sont bornés par nombre, délai et budget total ; aucune boucle infinie.
- Après redémarrage, une tâche interrompue est réconciliée à partir des enregistrements persistés et de l'audit, jamais relancée aveuglément.
- La perte de lease ou de réservation invalide le droit d'écrire ; le worker obsolète doit échouer fermé.
- Toute reprise d'une tâche ayant pu produire un effet externe nécessite une vérification d'état avant nouvelle tentative. En Phase 1 actuelle, ces effets externes sont hors périmètre.

## 9. Audit et preuves

Chaque transition ou décision importante doit produire un événement append-only corrélé contenant au minimum : identifiant d'événement, tâche, acteur déclaré et identité vérifiée si disponible, action, état avant/après, horodatage UTC, `correlation_id`, `attempt`, résultat et motif de refus/échec.

Les événements ne doivent pas contenir de secrets ni de payloads sensibles complets. Une référence vers un artefact expurgé est préférable à sa duplication dans le journal.

Un statut `DONE` sans critères, preuve et provenance est invalide.

## 10. Matrice minimale de tests offline

| ID | Cas | Résultat attendu |
|---|---|---|
| T01 | Transition interdite | Rejet, état inchangé, événement de refus. |
| T02 | Dépendance non terminée | Exécution refusée. |
| T03 | Cycle de dépendance | Création refusée avant persistance. |
| T04 | Client tente de désactiver l'approbation | Politique serveur maintenue. |
| T05 | Approbation liée à une entrée modifiée | Approbation invalidée. |
| T06 | Deux décisions concurrentes | Une seule décision atomique réussit. |
| T07 | Producteur identique au vérificateur | Attribution refusée lorsque séparation requise. |
| T08 | Opération absente de l'allowlist | Aucun handler exécuté. |
| T09 | Retry après résultat déjà persisté | Aucun effet dupliqué. |
| T10 | Lease perdue par un worker | Écriture refusée par fencing. |
| T11 | Reprise après interruption | État réconcilié sans exécution aveugle. |
| T12 | Erreur contenant une valeur secrète de fixture | Valeur expurgée des logs et artefacts. |
| T13 | Tâche connectée sans GO spécifique | Refus fermé, aucun accès réseau/socket. |
| T14 | Tentative de réouverture de DONE | Refus ; nouvelle tâche liée requise. |

Ces tests sont une cible de validation, pas des tests exécutés dans cette PR.

## 11. Décisions et écarts à traiter avant implémentation

| Sujet | État | Action requise |
|---|---|---|
| Q-02 protection de `main` | OPEN | HUMAIN arbitre le bypass `RepositoryRole/always` et clôture formellement. |
| Q-08 identité/canal du GO | OPEN | HUMAIN définit autorité et canal ; implémentation ensuite. |
| Q-09 RPO/RTO | OPEN | HUMAIN fixe les objectifs avant plan de sauvegarde/restauration. |
| Q-10 rétention | OPEN | HUMAIN fixe les durées et catégories. |
| Q-12 signature du GO | OPEN | HUMAIN décide si une signature cryptographique est requise. |
| AUDIT-001 brief produit | BLOCKED | Approbation explicite du brief/roadmap avant engagements produit. |
| LINK / réseau réel | OFF | GO HUMAIN distinct requis ; aucune implémentation connectée incluse. |

## 12. Critères d'acceptation de PHASE1-001

- [x] Contrat logique, rôles, champs et états décrits.
- [x] Transitions, dépendances, approbation, attribution, audit, retries et reprise couverts.
- [x] Invariants de sécurité et interdictions explicites.
- [x] Tests offline définis sans prétendre les avoir exécutés.
- [x] Écarts et décisions HUMAIN identifiés.
- [x] Aucun changement runtime, réseau, secret, déploiement ou modification de `main`.

**Résultat :** spécification PHASE1-001 livrée pour revue. Toute implémentation doit être découpée en tâche atomique distincte et validée contre ce contrat après arbitrage des écarts.
