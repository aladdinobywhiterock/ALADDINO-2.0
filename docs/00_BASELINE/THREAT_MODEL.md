# Modèle de menace initial — brouillon Phase 0

- Statut : DRAFT / NON APPROUVÉ
- Portée : risques architecturaux à analyser ; aucun test d'intrusion ou test local n'a été exécuté.

## Actifs à protéger
- Identités de nœuds, comptes de service et permissions.
- Données d'entrée, snapshots analystes et artefacts.
- Opinions indépendantes, challenges, synthèses et journaux.
- Manifests, hashes, tickets et décisions de GO humain.
- Dépôts, branches canoniques, staging et pipelines CI.
- Secrets et données financières/personnelles éventuellement traitées.

## Adversaires / défaillances à considérer
- Prompt injection dans tickets, fichiers, issues, commentaires ou données externes.
- Agent compromis ou modèle qui produit un contenu malveillant/inexact.
- Falsification de rôle, identité ou destinataire.
- Contamination entre analystes ou divulgation prématurée d'opinions.
- Rejeu, duplication, perte d'ACK, altération ou substitution d'artefact.
- Dépendance ou fournisseur externe compromis/indisponible.
- Mauvaise configuration réseau, permissions excessives ou secret exposé.
- Erreur de calcul, données périmées, biais de sélection ou fausse attribution on-chain.
- Action financière ou publication déclenchée sans approbation humaine.

## Contrôles exigés par la proposition
- Refus par défaut, moindre privilège et séparation des rôles.
- Aucun shell libre issu d'un message LLM ; opérations typées en allowlist.
- Validation de schémas côté serveur et identité liée au runtime authentifié.
- Inbox/outbox durable, idempotence, ACK après persistance et journalisation.
- Snapshots immuables avec ACL testées ; production aveugle.
- Hash d'artefacts après canonicalisation, validation MIME/taille et quarantaine.
- GO humain hors bande, à usage unique et lié au manifeste exact.
- Revue indépendante, tests négatifs, STOP et rollback.

## État de validation
Aucun contrôle ci-dessus n'est déclaré implémenté ou testé sur les machines. MAIN-AUDIT doit compléter le modèle, vérifier les frontières de confiance réelles et documenter les risques résiduels avant tout passage de phase.
