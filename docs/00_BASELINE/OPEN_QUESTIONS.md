# OPEN_QUESTIONS — Phase 0

> Questions a trancher par HUMAIN. Etat au 2026-12-17.

| # | Question | Statut | Note |
|---|---|---|---|
| Q-01 | Licence du depot | ouverte | a verifier par HUMAIN |
| Q-02 | Protection de branche `main` | ouverte | a verifier par HUMAIN |
| Q-03 | Topologie et nombre de nœuds (1 / 2 / 3 / autre) ? | ouverte — PHASE0-003 | Options A/B/C et questions HUMAIN documentées dans docs/DEV/PHASE0-003-Q03-Q05.md. Aucun rôle PC-A/B/C n'est présumé. |
| Q-04 | Ou vit le Board ? | ouverte | isolation aveugle runtime OK (DEV-020) |
| Q-05 | Fournisseur de secrets et cycle de vie | ouverte — PHASE0-003 | Options variables d'environnement / coffre OS / gestionnaire centralisé ; interface abstraite recommandée, fournisseur concret à approuver. Aucun secret réel demandé. Voir docs/DEV/PHASE0-003-Q03-Q05.md. |
| Q-06 | Fournisseurs RPC / API / Bubblemaps | ouverte | bloque Phase 5 reseau |
| Q-07 | Calibration : methode + issues | partiellement adressee | `calibration.py` Brier/log loss (DEV-018) ; choix methodologique a trancher |
| Q-08 | Qui peut emettre un GO, par quel canal | ouverte | implementation GO OK (DEV-024/025) ; gouvernance humaine a trancher |
| Q-09 | RPO / RTO / disponibilite | ouverte | pas de backup/restore teste |
| Q-10 | Retention opinions / syntheses / snapshots | ouverte | pas de purge |
| Q-11 | Seuil 0.60 : provisoire ou calibre | provisoire | applique tel quel (DEV-018) |
| Q-12 | Signature cryptographique du GO | ouverte | non implementee |


## Dossier de décision PHASE0-003

Les options, critères de choix, contrats de sécurité et informations attendues de HUMAIN pour Q-03/Q-05 sont détaillés dans docs/DEV/PHASE0-003-Q03-Q05.md. Ces questions restent ouvertes jusqu'à approbation explicite ; aucune proposition ne vaut décision.
