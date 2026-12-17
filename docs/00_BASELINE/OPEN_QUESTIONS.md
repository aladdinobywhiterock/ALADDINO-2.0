# OPEN_QUESTIONS — Phase 0

> Questions a trancher par HUMAIN. Etat au 2026-12-17.

| # | Question | Statut | Note |
|---|---|---|---|
| Q-01 | Licence du depot | ouverte | a verifier par HUMAIN |
| Q-02 | Protection de branche `main` | ouverte | a verifier par HUMAIN |
| Q-03 | Combien de noeuds (1, 2, 3) ? | ouverte | bloque Phase 3 mTLS |
| Q-04 | Ou vit le Board ? | ouverte | isolation aveugle runtime OK (DEV-020) |
| Q-05 | Fournisseur de secrets | ouverte | env vars par defaut aujourd'hui |
| Q-06 | Fournisseurs RPC / API / Bubblemaps | ouverte | bloque Phase 5 reseau |
| Q-07 | Calibration : methode + issues | partiellement adressee | `calibration.py` Brier/log loss (DEV-018) ; choix methodologique a trancher |
| Q-08 | Qui peut emettre un GO, par quel canal | ouverte | implementation GO OK (DEV-024/025) ; gouvernance humaine a trancher |
| Q-09 | RPO / RTO / disponibilite | ouverte | pas de backup/restore teste |
| Q-10 | Retention opinions / syntheses / snapshots | ouverte | pas de purge |
| Q-11 | Seuil 0.60 : provisoire ou calibre | provisoire | applique tel quel (DEV-018) |
| Q-12 | Signature cryptographique du GO | ouverte | non implementee |
