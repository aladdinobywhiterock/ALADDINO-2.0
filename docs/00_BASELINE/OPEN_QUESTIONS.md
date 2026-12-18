# OPEN_QUESTIONS — Phase 0

 > Questions à trancher par HUMAIN. État au 2026-12-18.

| # | Question | Statut | Note |
|---|---|---|---|
| Q-01 | Licence du depot | ouverte | a verifier par HUMAIN |
| Q-02 | Protection de branche `main` | ouverte | a verifier par HUMAIN |
| Q-03 | Topologie et nombre de nœuds (1 / 2 / 3 / autre) ? | DÉCIDÉE — option A | Un hôte avec séparation logique. B/C réévaluées uniquement si une infrastructure multi-hôtes existe et est inventoriée. Voir DEC-0012. |
| Q-04 | Ou vit le Board ? | ouverte | isolation aveugle runtime OK (DEV-020) |
| Q-05 | Fournisseur de secrets et cycle de vie | DÉCIDÉE — option A | Variables d'environnement, mécanisme actuel. Réévaluation en cas de multi-hôtes ou de secrets persistés. Aucun secret réel demandé. Voir DEC-0013. |
| Q-06 | Fournisseurs RPC / API / Bubblemaps | ouverte | bloque Phase 5 reseau |
| Q-07 | Calibration : methode + issues | partiellement adressee | `calibration.py` Brier/log loss (DEV-018) ; choix methodologique a trancher |
| Q-08 | Qui peut emettre un GO, par quel canal | ouverte | implementation GO OK (DEV-024/025) ; gouvernance humaine a trancher |
| Q-09 | RPO / RTO / disponibilite | ouverte | pas de backup/restore teste |
| Q-10 | Retention opinions / syntheses / snapshots | ouverte | pas de purge |
| Q-11 | Seuil 0.60 : provisoire ou calibre | provisoire | applique tel quel (DEV-018) |
| Q-12 | Signature cryptographique du GO | ouverte | non implementee |


## Dossier de décision PHASE0-003

Les options, critères de choix, contrats de sécurité et informations attendues de HUMAIN pour Q-03/Q-05 sont détaillés dans docs/DEV/PHASE0-003-Q03-Q05.md. Q-03 et Q-05 sont décidées le 2026-12-18 ; les autres questions restent ouvertes.
