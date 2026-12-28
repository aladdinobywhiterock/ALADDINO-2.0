# PHASE0-001 — Fixtures synthetiques WL-001 a WL-005

Statut : fixtures WL-001..WL-003 versionnees ; mesures locales non executees par MAIN-LEAD.
Base : WORKLOADS_PROTOCOL.md approuve le 2026-12-18 (DEC-0018).

## Fixtures figees

`tests/fixtures_workloads.json` porte le statut `FROZEN_SYNTHETIC` :
- WL-001 : 10 marches synthetiques, identifiants et metadonnees fictifs.
- WL-002 : 10 transferts synthetiques Polygon, adresses et transactions fictives.
- WL-003 : 252 rendements generes par la formule deterministe du fixture.

Le SHA-256 est calcule sur le payload canonique reellement utilise. Le hash WL-003 inclut les rendements generes, pas uniquement leur specification.

## Runner local

Depuis la racine du depot :

    python scripts/measure_workloads.py

Cette commande affiche un apercu CSV sans ecrire dans le depot. Apres verification humaine que l'environnement est hors reseau et qu'aucune donnee de production n'est accessible :

    python scripts/measure_workloads.py --append

L'option `--append` ajoute trois lignes (une par workload mesurable) a `docs/00_BASELINE/METRICS_BASELINE.csv`. Le script refuse un en-tete CSV inattendu. Les metriques transverses du protocole (run ID, timestamps UTC, duree, hash, taille du payload, erreurs, ressources) sont serialisees dans la colonne `value` afin de preserver le format historique du CSV.

## Couverture quantitative WL-003

Le workload WL-003 exerce maintenant les moteurs livres par DEV-023 et DEV-043 :
- VaR/CVaR historique.
- VaR/CVaR parametrique (hypothese normale).
- VaR/CVaR Monte Carlo avec 5 000 simulations et seed fixe 42.
- Stress tests additifs a -5 % et +5 %.
- Drawdown maximal et backtest walk-forward.

La reproductibilite Monte Carlo est controlee en recalculant le resultat avec la meme seed. Ces sorties sont des mesures de calcul sur donnees synthetiques ; elles ne constituent ni une prevision ni une validation financiere.

## Limites

| Workload | Etat | Limites |
|---|---|---|
| WL-001 | Mesurable localement | fraicheur source non mesurable sur fixture synthetique |
| WL-002 | Mesurable localement | fraicheur source non mesurable sur fixture synthetique |
| WL-003 | Mesurable localement | RAM/VRAM et tokens non instrumentes |
| WL-004 | NOT_MEASURABLE | necessite un modele ; aucun endpoint modele autorise par DEC-0018 |
| WL-005 | NOT_MEASURABLE | necessite un modele ; aucun endpoint modele autorise par DEC-0018 |

Aucune mesure de performance n'est publiee ici. Les valeurs reelles n'existent qu'apres execution locale. MAIN-LEAD n'a pas acces au poste local et ne peut pas verifier l'absence de sockets sortants ; cette verification reste a la charge de l'operateur humain avant `--append`.

## Validation

Les tests dedies verifient le parsing des fixtures, le determinisme WL-003, les methodes quantitatives, le format CSV, les hashes et la reproductibilite. Leur execution doit etre confirmee par la CI de la PR ; aucune reussite n'est presume.
