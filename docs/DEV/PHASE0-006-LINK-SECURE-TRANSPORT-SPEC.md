# PHASE0-006 — Spécification du transport sécurisé ALADDINO LINK

**Statut :** SPECIFICATION PROPOSED — documentation uniquement  
**Base :** Q-03 = A (un hôte, séparation logique) ; Q-05 = A (variables d'environnement).  
**Portée :** conception et tests locaux simulés. Aucun transport connecté, port ouvert, certificat réel ou secret réel n'est créé.

## 1. Objectif et limites
Définir un contrat vérifiable pour le transport local entre composants/nœuds logiques ALADDINO, sans présenter le système comme distribué. Chaque composant conserve une identité logique distincte, même si tous s'exécutent sur le même hôte.

Le transport ne confère aucune autorité métier : une identité authentifiée ne peut traiter que les messages typés, rôles, zones et actions explicitement autorisés. Aucun message ne contient de commande shell ou de code à exécuter.

## 2. Architecture cible mono-hôte
- Un seul hôte physique ; séparation par processus/service et identifiants logiques distincts.
- Toute écoute future est limitée à 127.0.0.1 / ::1 ; aucun bind LAN/WAN.
- Aucun fallback HTTP clair.
- Le transport est isolé derrière un adaptateur ; domaine, orchestration et stockage ne dépendent pas de TLS ni des sockets.
- Les communications inter-processus restent désactivées tant que les conditions de la section 9 ne sont pas satisfaites.

## 3. Identité et authentification TLS
Chaque pair présente un certificat client X.509 émis par une autorité explicitement approuvée pour l'environnement local.

Contrôles obligatoires :
1. TLS 1.2 minimum, TLS 1.3 préféré ; suites faibles désactivées.
2. Authentification mutuelle obligatoire des deux côtés (CERT_REQUIRED), sans mode anonyme ni downgrade.
3. Vérification de chaîne, validité temporelle, usages client/server et SAN attendu.
4. Liaison déterministe du node_id applicatif à une identité de certificat (SAN URI convenu) ; le node_id annoncé par HELLO ne remplace jamais l'identité TLS.
5. Comparaison de certificate_fingerprint avec l'empreinte réellement présentée. Empreinte absente, expirée, révoquée ou différente : refus.
6. La révocation doit être vérifiable localement avant activation ; sinon transport désactivé.
7. Aucun fallback X-Node-Token comme substitut à mTLS sur ce transport.

La création, le stockage, la rotation et la révocation des certificats/CA restent à spécifier et approuver séparément. Cette phase ne génère ni ne stocke de clé privée.

## 4. Configuration et secrets (Q-05 = A)
- Configuration non sensible par configuration validée ou variables d'environnement.
- Matériel privé injecté par l'opérateur au démarrage ; aucune valeur dans le dépôt, fichier .env versionné, arguments de processus, prompts, exceptions ou journaux.
- Noms indicatifs sans valeur par défaut : ALADDINO_LINK_TLS_CERT_FILE, ALADDINO_LINK_TLS_KEY_FILE, ALADDINO_LINK_TLS_CA_FILE.
- Chemins absolus, droits minimaux, validation avant démarrage.
- Échec fermé si paramètre requis absent, fichiers invalides ou certificat incompatible avec la clé.
- Erreurs expurgées ; aucun secret retourné au pair.
- Aucun secret réel demandé ou commité.

## 5. HELLO / CAPABILITIES
Après TLS, échange d'un HELLO versionné et déclaratif : protocol, protocol_version, node_id, instance_id, role, capabilities (identifiants uniquement), supported_message_types, issued_at, expires_at, nonce.

Règles : node_id/rôle comparés au registre et à l'identité du certificat ; nonce à usage unique et fenêtre temporelle courte ; HELLO expiré, rejoué, inconnu ou incohérent rejeté et audité. Les capacités annoncées sont informatives et n'élargissent jamais l'ACL. Version/champ/tailles invalides : rejet. HELLO ne déclenche aucune action métier.

## 6. Enveloppe et autorisation
Réutiliser les contrats existants protocol/envelope.py, message_types.py, canonical.py et idempotency.py ; ne pas créer un format concurrent.

Avant traitement : valider taille, encodage, schéma et version ; vérifier identité TLS et état du nœud ; vérifier expéditeur, destinataire, rôle, type et zone via ACL ; vérifier horodatages/expiration ; recalculer hash canonique et idempotence ; accepter uniquement les types explicitement autorisés ; auditer sans stocker de contenu sensible.

Authentification réussie n'implique pas autorisation. Refus par défaut. Les messages ne peuvent demander RUN_SHELL, MERGE_CANONICAL, modification de politique ou contournement du GO HUMAIN.

## 7. ACK, retry, idempotence et DLQ
- ACK positif seulement après acceptation durable dans le stockage d'idempotence.
- Même clé + même hash : résultat/ACK existant, sans seconde exécution.
- Même clé + hash différent : conflit, refus et audit.
- Retry uniquement pour erreurs transitoires identifiées.
- Backoff exponentiel borné avec jitter, nombre maximal d'essais, durée totale maximale et respect de expires_at.
- Aucun retry pour refus ACL, erreur de schéma, certificat invalide, expiration ou conflit d'idempotence.
- Après épuisement : DLQ locale persistante, protégée par permissions du compte de service ; métadonnées et codes seulement, pas de secret ni payload sensible en clair.
- Toute remise en file exige une opération typée autorisée et une trace d'audit.

Les valeurs numériques (taille max, délais, essais, jitter, rétention DLQ) doivent être fixées par tests locaux et revue avant implémentation.

## 8. Journalisation et audit
Événements : connexion acceptée/refusée, échec TLS, identité inconnue, HELLO invalide/rejoué, message refusé, conflit idempotence, retry, DLQ, révocation et arrêt. Champs permis : timestamp UTC, correlation/message ID, node_id connu, type d'événement, code résultat, tentative et hash. Exclure clés privées, tokens, secrets, en-têtes sensibles et payloads complets.

## 9. Conditions préalables à toute implémentation connectée
- [ ] Revue MAIN-AUDIT du modèle de menace et des certificats.
- [ ] Approbation de l'autorité locale de certification, émission, stockage, rotation et révocation.
- [ ] Liaison vérifiable SAN ↔ node_id ↔ registre et tests de révocation.
- [ ] Paramètres taille, timeout, retry, DLQ et rétention fixés.
- [ ] Tests négatifs : certificat absent/invalide/expiré/révoqué, mauvais SAN, downgrade, HELLO rejoué, rôle interdit, message expiré, hash incohérent, replay et DLQ.
- [ ] Preuve qu'aucune écoute non-loopback n'est possible.
- [ ] GO HUMAIN distinct avant ouverture de socket, activation du transport, création de certificats réels ou déploiement.

## 10. Découpage d'implémentation proposé
1. Contrats purs : schémas HELLO/CAPABILITIES, validation stricte et codes de refus ; tests sans socket.
2. TLS context factory : contextes depuis chemins injectés ; tests avec certificats éphémères de test uniquement.
3. Transport loopback de test isolé, sans lancement automatique.
4. Raccordement registre/ACL et tests négatifs.
5. Retry borné, ACK durable, DLQ et tests de reprise.
6. Revue sécurité et GO distinct avant toute activation hors tests.

## 11. État
Cette spécification ne constitue pas une autorisation d'implémenter ou d'activer un transport connecté. Elle décrit le contrat proposé à relire. Les menaces non couvertes dans THREAT_MODEL.md restent ouvertes jusqu'à preuve par tests et revue indépendante.
