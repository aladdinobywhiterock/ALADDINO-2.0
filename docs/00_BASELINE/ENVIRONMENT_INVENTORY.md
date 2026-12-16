# Inventaire des environnements — ALADDINO 2.0

- Statut : INCOMPLETE — informations locales non accessibles depuis l'audit GitHub.
- Date : 2026-12-16
- Règle : ne pas inventer les machines, OS, modèles, versions, interfaces ou permissions.

## Informations confirmées dans les échanges

- Les actions sur les PC doivent être exécutées par les agents locaux DeepSeekHarness et Antigravity.
- ChatGPT intervient comme MAIN-LEAD / coordinateur et auditeur, sans prétendre disposer d'un accès direct aux sessions locales.
- La topologie (PC-A, PC-B, éventuel PC-C), les OS, les comptes et les ressources ne sont pas confirmés.

## Inventaire à recueillir sur chaque nœud

| Champ | PC-A | PC-B | PC-C |
|---|---|---|---|
| Présence / rôle prévu | À confirmer | À confirmer | À confirmer |
| OS / version / architecture | À relever | À relever | À relever |
| CPU / RAM / GPU / VRAM / disque | À relever | À relever | À relever |
| Compte de service et privilèges | À relever sans secret | À relever sans secret | À relever sans secret |
| Python / runtimes / versions | À relever | À relever | À relever |
| Modèles / fournisseur / version | À relever | À relever | À relever |
| Mode d'accès modèle (API, local, UI) | À relever | À relever | À relever |
| DeepSeekHarness / Antigravity versions | À relever | À relever | À relever |
| Réseau / DNS / VPN / proxy | À relever, sans exposer secrets | À relever | À relever |
| Répertoires staging et canonique | À relever, chemins seulement | À relever | À relever |
| Git / version / remotes / branches | À relever | À relever | À relever |
| Tests d'isolation autorisés | À définir | À définir | À définir |

## Règles de collecte

- Ne transmettre aucun token, clé privée, mot de passe, cookie, secret d'environnement ou contenu confidentiel.
- Les sorties doivent masquer les noms d'utilisateur personnels si non nécessaires.
- Ne pas installer de paquet, activer de service, ouvrir de port, modifier le pare-feu ou créer de secret pendant l'inventaire.
- Privilégier les commandes de lecture seule et les captures de versions.
- Les commandes doivent être choisies et validées par l'humain / l'agent local selon l'OS réel ; ce document n'autorise pas une exécution shell libre.

## Critère de complétion

Chaque nœud réellement retenu possède une fiche renseignée avec source de preuve, date, agent collecteur et éléments inconnus explicitement marqués.
