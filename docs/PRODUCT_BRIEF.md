# ALADDINO 2.0 — Brief produit (version de travail)

| Champ | Valeur |
|---|---|
| Version | 0.1 — 2026-12-30 |
| Statut | **BROUILLON — À VALIDER PAR LE PROPRIÉTAIRE** |
| Source fondatrice | `ROADMAP_ALADDINO_2.0.md` (proposition non approuvée) |
| Référence technique | `docs/DEV/ARCHITECTURE.md` |
| Autorité de décision | HUMAIN |

> Ce brief consolide les éléments existants du dépôt. Il ne transforme pas les propositions de la roadmap en décisions approuvées et n'autorise ni production, ni transport connecté, ni transactions, ni déploiement.

## 1. Vision et problème à résoudre

ALADDINO 2.0 vise à fournir un environnement contrôlé d'orchestration d'analyses assistées par plusieurs IA, avec traçabilité et contrôle humain. Le problème produit visé est de coordonner des analyses indépendantes, comparer leurs conclusions et désaccords, conserver les preuves et les décisions, puis encadrer les opérations permises sans donner aux modèles une autorité autonome.

Cette formulation est issue de la vision de la roadmap fournie dans le dépôt. Elle reste à confirmer explicitement par le propriétaire.

## 2. Utilisateurs et rôles

| Profil | Rôle envisagé | Statut |
|---|---|---|
| Propriétaire / opérateur humain | Définit le périmètre, autorise les actions sensibles et tranche les décisions | Autorité confirmée dans les règles du projet |
| MAIN-LEAD | Coordonne les tâches, agents et délibérations | Rôle défini dans le projet |
| ORCHESTRATOR | Exécute uniquement des opérations typées et autorisées | Rôle défini dans le projet |
| Analystes IA (1M, 2M et autres) | Produisent des avis indépendants et/ou les examinent | Rôles définis ; composition cible à confirmer |
| Développeur / mainteneur | Installe, configure, teste et maintient l'application | Profil utilisateur final à confirmer |

**À confirmer :** utilisateurs externes éventuels, nombre d'opérateurs, niveaux d'accès et séparation entre opérateur, administrateur et lecteur.

## 3. Parcours produit envisagé

1. L'opérateur consulte l'état du système et configure les agents et adaptateurs autorisés.
2. Il crée ou importe une tâche d'analyse avec ses données et contraintes.
3. MAIN-LEAD vérifie les préconditions et répartit les travaux entre analystes admissibles.
4. Les analystes produisent des opinions structurées ; les résultats sont agrégés, challengés et conservés avec les désaccords.
5. L'opérateur consulte les conclusions, incertitudes, sources, risques et traces d'audit.
6. Toute action sensible ou diffusion externe attend une approbation humaine explicite.

Ces parcours sont une synthèse de la proposition fondatrice et de l'architecture existante, pas une validation des fonctionnalités finales.

## 4. Capacités fonctionnelles candidates

Priorités proposées pour structurer le produit, à valider :

| Priorité | Capacité | État observé dans le dépôt |
|---|---|---|
| P0 | Gestion des tâches, états, dépendances et reprise | Socle d'orchestration et invariants développés |
| P0 | Registre persistant, messages corrélés et journal d'audit | Composants SQLite et audit développés |
| P0 | Gestion des agents et adaptateurs IA | Interfaces et adaptateurs présents ; fournisseurs/accès réels à configurer et valider |
| P1 | Board d'opinions indépendantes, agrégation, challenges et reproduction | Modules de Board développés ; indépendance réelle et qualité analytique à valider |
| P1 | Moteurs quantitatifs, analyse de risque et backtests | Moteurs et tests synthétiques présents ; données réelles non autorisées par défaut |
| P1 | Interface web locale et API | Interface et API présentes ; parcours utilisateur complet à valider |
| P2 | Ingestion de sources externes (Polymarket, RPC/on-chain, autres) | Connecteurs réels différés ; aucune connexion externe autorisée actuellement |
| P2 | Transport inter-nœuds ALADDINO LINK | Contrats et briques offline ; transport connecté non autorisé |
| P2 | Déploiement multi-hôtes / infrastructure distribuée | Proposition différée ; architecture actuelle mono-hôte logique |

Les priorités P0/P1/P2 ci-dessus sont une proposition de cadrage, pas une décision de livraison contractuelle.

## 5. Plateformes et architecture

- **État technique établi :** socle Python, architecture modulaire locale, stockage SQLite WAL et API/serveur local ; interface web statique.
- **Cible de développement actuelle :** mono-hôte avec séparation logique, conformément à DEC-0012.
- **Environnement utilisateur final :** Windows est le poste principal déclaré dans DEC-0014, mais la matrice OS/navigateurs supportés et les exigences d'installation restent à confirmer.
- **Mobile / application native / SaaS :** non décidés ; ne pas les considérer comme inclus.
- **Multi-hôtes et transport réseau :** propositions différées, soumises à une décision et autorisation distinctes.

## 6. Intégrations et données

| Intégration | Intention | État / restriction |
|---|---|---|
| Ollama / modèles locaux | Adaptation de modèles locaux | Interface prévue ; modèles et versions à confirmer |
| DeepSeek Harness / Antigravity | Agents et environnements de travail IA | Présents dans le processus projet ; intégration produit opérationnelle à confirmer |
| API de modèles distants | Adaptateurs fournisseurs | Proposition via interfaces ; fournisseurs, contrats et secrets à décider |
| Polymarket | Données de marchés / probabilités | Source envisagée ; aucun appel réseau réel autorisé |
| Polygon RPC / données on-chain | Données blockchain | Source envisagée ; aucun appel réseau réel autorisé |
| Bubblemaps | Analyse complémentaire on-chain | Source envisagée ; aucun appel réseau réel autorisé |
| GitHub | Code, issues, PR et CI du projet | Utilisé pour le développement du dépôt ; rôle dans le produit final à confirmer |

## 7. Exigences non fonctionnelles et garde-fous

- Sécurité par défaut : aucune exécution de commande libre issue d'un modèle ou d'un contenu externe.
- Autorisations : opérations typées, allowlist, séparation des rôles et approbation humaine des actions sensibles.
- Traçabilité : tâches, messages, décisions, opinions, artefacts et événements d'audit persistés.
- Confidentialité : pas de secret dans le code, les prompts ou les journaux ; mécanisme de configuration par variables d'environnement retenu pour le stade actuel (DEC-0013).
- Fiabilité : transitions d'état contrôlées, idempotence, reprise, timeouts et retries bornés.
- Qualité : tests automatisés, validation stricte des entrées, conservation des désaccords et qualification explicite des limites.
- Mode actuel : développement et tests offline ; pas de transport connecté, de transaction financière ou de déploiement sans GO humain distinct.

## 8. Modèle de livraison et d'exploitation

- Développement par branches dédiées et Pull Requests ; aucune écriture directe sur `main`.
- Tests et contrôles CI requis avant fusion.
- Déploiement, accès réseau réel, secrets de production, sources externes et actions financières sont hors autorisation actuelle.
- Les rapports d'agents restent des faits rapportés tant qu'ils ne sont pas vérifiés indépendamment.

## 9. Hypothèses et décisions à confirmer

1. Confirmer que la vision « plateforme locale d'analyse, de risque et de délibération multi-IA » correspond bien au produit voulu.
2. Confirmer les utilisateurs cibles et les rôles qui utiliseront réellement l'interface.
3. Valider les parcours prioritaires et les capacités incluses dans la première version exploitable.
4. Valider les priorités P0/P1/P2 et les critères de réussite produit.
5. Définir les fournisseurs IA autorisés, leurs modalités d'accès et le budget éventuel.
6. Confirmer les sources de données et les conditions d'utilisation avant toute connexion réelle.
7. Confirmer les plateformes supportées, le mode d'installation et les exigences de sauvegarde.
8. Définir les objectifs mesurables : temps de traitement, nombre d'analystes, disponibilité, volumes, latence, qualité/calibration et conservation.
9. Définir les exigences de confidentialité, rétention, chiffrement et contrôle d'accès au-delà des garde-fous déjà consignés.

## 10. Validation propriétaire

Ce document est prêt pour revue, mais **n'est pas approuvé**. AUDIT-001 ne pourra être clôturée qu'après confirmation ou correction explicite des éléments de la section 9 et acceptation du périmètre produit. Aucune hypothèse de ce document ne doit être utilisée pour autoriser une intégration ou une action interdite.

