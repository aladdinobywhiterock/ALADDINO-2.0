# ACCEPTANCE_CRITERIA — Phase 0

> État documentaire réconcilié le 2026-12-29 sur la base de la signature MAIN-Audit rapportée, de la décision HUMAIN de transition Phase 0 → Phase 1 et du contrôle GitHub de la PR #50. La clôture administrative de Phase 0 n'implique pas que chaque réserve technique soit résolue.

## État des critères de sortie

| # | Critère | État au 2026-12-29 | Preuve / réserve |
|---|---|---|---|
| 1 | Documentation de Phase 0 réconciliée | [ ] partiel | La réconciliation est proposée sur une branche issue du HEAD actuel de `main` ; intégration encore en attente de revue/CI/fusion humaine. Le commit de PR #50 (`37a175c`) n'est pas sur `main`. |
| 2 | Inventaire local reproduit indépendamment | [ ] non satisfait | La reproduction signée couvre les tests ciblés et les workloads synthétiques ; elle ne prouve pas à elle seule la reproduction complète de l'inventaire local, des autres nœuds ou de tous les constats d'environnement. |
| 3 | Permissions, zones et réseau qualifiés | [ ] non satisfait | Q-02 reste OPEN. Le constat API du 2026-12-28 indique 0 approbation requise et `required_review_thread_resolution=false` sur `Protection main - DEV`. Aucun changement de ruleset n'a été effectué. LINK reste OFF sans GO connecté distinct. |
| 4 | Divergences résolues | [ ] partiel | La signature MAIN-Audit est consignée ; les divergences locales non couvertes par les tests ciblés, notamment les éléments encore UNKNOWN/INSUFFICIENT_DATA, ne sont pas déclarées résolues sans preuve dédiée. |
| 5 | Matrice fournisseurs / DeepSeekHarness contre-vérifiée | [ ] non satisfait | Aucun rapport indépendant de contre-vérification fournisseur n'est inclus dans les preuves examinées pour cette réconciliation. |
| 6 | WL-001 à WL-003 mesurés sur fixtures synthétiques offline | [x] vérifié | MAIN-Audit rapporte reproduction le 2026-12-29 : WL-001 0,086 ms ; WL-002 0,197 ms ; WL-003 23,395 ms ; Monte Carlo reproductible, seed 42, 5 000 simulations. `source_freshness=NOT_MEASURABLE`. Ces valeurs ne sont pas des mesures de données réelles ou de fraîcheur source. |
| 7 | WL-004 à WL-005 explicitement non mesurables | [x] acté | `NOT_MEASURED` sous le protocole DEC-0018 ; aucune donnée réelle ni appel modèle n'est autorisé par cette validation. |
| 8 | Rapport MAIN-Audit signé | [x] signé selon le rapport reçu | Signature MAIN-Audit consignée le 2026-12-29 ; le commit de référence `37a175c` est sur la branche de PR #50, non intégré à `main`. |
| 9 | Threat model et risques résiduels | [x] approuvé comme référence | DEC-0019 conserve l'acceptation HUMAIN des 8 risques résiduels ; la revue MAIN-Audit du 2026-12-29 est rapportée comme consignée. Ne pas interpréter cette approbation comme une autorisation réseau. |
| 10 | Décision de sortie / transition approuvée | [x] décision HUMAIN | HUMAIN a déclaré la clôture Phase 0 et la transition Phase 0 → Phase 1 le 2026-12-29. Cette décision accepte le passage de phase avec les réserves techniques explicitement maintenues aux critères 2, 3, 4 et 5. |

**Bilan de conformité technique : 5/10 satisfaits, 2/10 partiels, 3/10 non satisfaits.** La clôture administrative et l'ouverture de Phase 1 sont une décision HUMAIN distincte ; elles ne transforment pas les critères partiels/non satisfaits en critères techniquement vérifiés.

## Portée de la transition Phase 0 → Phase 1

Autorisé : spécification, conception, documentation, développement local non connecté et tests sur fixtures synthétiques/offline, sous branches dédiées et PR.

Non autorisé sans GO HUMAIN distinct et explicite : LINK ou tout transport connecté, appels réseau réels, connecteurs externes, sockets/ports, certificats réels, secrets réels, transactions, données de production, déploiement ou modification de règles GitHub.

## Q-02 — état séparé de la clôture administrative

**Q-02 reste OPEN.** Le dernier constat API consigné (2026-12-28) décrit le ruleset `Protection main - DEV` actif, mais incomplet : 0 approbation requise, résolution des conversations désactivée (`required_review_thread_resolution=false`). L'ancien ruleset `MAIN` (30158423) conserve `include=[]`. La signature MAIN-Audit ne modifie pas ces paramètres. Les rulesets sont inchangés dans cette réconciliation.

## Distinction des preuves workloads

- **Vérifié par MAIN-Audit selon le rapport signé :** exécution des tests ciblés et du runner sur fixtures synthétiques offline le 2026-12-29.
- **Rapporté :** suite complète 501 tests passés en 79,62 s ; MAIN-LEAD n'a pas reproduit cette suite sur le HEAD actuel de `main`.
- **Non mesuré :** fraîcheur de source, données réelles, WL-004 et WL-005.
- **Aucune inférence autorisée :** ne pas présenter les latences fixtures comme performances de production, ni la signature MAIN-Audit comme levée de Q-02 ou GO LINK.

## Références historiques

Les statuts et bilans antérieurs au 2026-12-29 sont conservés dans les commits historiques. Pour l'état courant, utiliser le tableau ci-dessus et `PROJECT_STATE.md`.
