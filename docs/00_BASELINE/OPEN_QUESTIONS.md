# OPEN_QUESTIONS — Phase 0

 > Questions à trancher par HUMAIN. État au 2026-12-18.

| # | Question | Statut | Note |
|---|---|---|---|
| Q-01 | Licence du depot | ouverte | a verifier par HUMAIN |
| Q-02 | Protection de branche `main` | ouverte | a verifier par HUMAIN |
| Q-03 | Topologie et nombre de nœuds (1 / 2 / 3 / autre) ? | DÉCIDÉE — option A | Un hôte avec séparation logique. B/C réévaluées uniquement si une infrastructure multi-hôtes existe et est inventoriée. Voir DEC-0012. |
| Q-04 | Ou vit le Board ? | ouverte | isolation aveugle runtime OK (DEV-020) |
| Q-05 | Fournisseur de secrets et cycle de vie | DÉCIDÉE — option A | Variables d'environnement, mécanisme actuel. Réévaluation en cas de multi-hôtes ou de secrets persistés. Aucun secret réel demandé. Voir DEC-0013. |
| Q-06 | Fournisseurs RPC / API / Bubblemaps | DÉCIDÉE — voir DEC-0022 | Sources OFFLINE ONLY en Phase 0 (DEC-0017). ToS/licences/quotas reportés avant toute ingestion réseau réelle ; décision HUMAIN distincte requise à ce moment. Aucun appel réseau réel autorisé. |
| Q-07 | Calibration : methode + issues | partiellement adressee | `calibration.py` Brier/log loss (DEV-018) ; choix methodologique a trancher |
| Q-08 | Qui peut emettre un GO, par quel canal | ouverte | implementation GO OK (DEV-024/025) ; gouvernance humaine a trancher |
| Q-09 | RPO / RTO / disponibilite | ouverte | pas de backup/restore teste |
| Q-10 | Retention opinions / syntheses / snapshots | ouverte | pas de purge |
| Q-11 | Seuil 0.60 : provisoire ou calibre | provisoire | applique tel quel (DEV-018) |
| Q-12 | Signature cryptographique du GO | ouverte | non implementee |


## Dossier de décision PHASE0-003

Les options, critères de choix, contrats de sécurité et informations attendues de HUMAIN pour Q-03/Q-05 sont détaillés dans docs/DEV/PHASE0-003-Q03-Q05.md. Q-03 et Q-05 sont décidées le 2026-12-18 ; les autres questions restent ouvertes.


## Décisions humaines complémentaires — 2026-12-18

- Q-03 et Q-05 restent closes par DEC-0012 et DEC-0013 ; la décision de périmètre mono-hôte est précisée par DEC-0014 sans prétendre vérifier la topologie.
- L'attribution canonique/legacy/hors périmètre et l'absence de staging attribué sont consignées en DEC-0015. Les constats de chemins et de présence de `.git` restent à vérifier par MAIN-AUDIT.
- La séparation TEMP/TMP est décidée pour l'avenir (DEC-0016), mais aucun changement local n'est autorisé ; la redirection observée reste à reproduire.
- Les sources externes restent OFFLINE ONLY en Phase 0 (DEC-0017) ; Q-06 a été fermée par DEC-0022 (vérification contractuelle reportée à une phase ultérieure, décision HUMAIN distincte requise).
- Les workloads synthétiques figés seulement sont autorisés (DEC-0018).
- Le threat model est approuvé par HUMAIN comme référence pour Phase 0 (DEC-0019, 8 risques résiduels acceptés) ; la revue MAIN-AUDIT n'est pas signée.
- Phase 1 reste bloquée jusqu'à clôture formelle de Phase 0 (DEC-0020). LINK/transport connecté reste sans GO (DEC-0021).

## Fermeture Q-06 — 2026-12-18

- Q-06 est fermée par DEC-0022 : sources Polymarket, RPC/on-chain Polygon et Bubblemaps restent OFFLINE ONLY en Phase 0. La vérification ToS/licences/quotas et toute ingestion réseau réelle sont reportées à une phase ultérieure, avec décision HUMAIN distincte. Aucun appel réseau réel autorisé.
