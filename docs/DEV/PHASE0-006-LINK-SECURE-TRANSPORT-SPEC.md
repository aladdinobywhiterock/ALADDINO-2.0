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


## 12. Contrat technique détaillé — propositions à figer avant les tests

Cette section complète les sections 3 à 10. Les valeurs ci-dessous constituent le profil de référence **PROPOSED** pour les contrats et tests simulés ; elles ne valent ni approbation MAIN-AUDIT ni GO d'activation. Toute modification devra être versionnée et justifiée.

### 12.1 Identité canonique SAN URI

- URI exacte : `spiffe://aladdino.local/node/{node_id}/instance/{instance_id}`.
- `node_id` et `instance_id` : 1 à 64 caractères ASCII parmi `[a-z0-9][a-z0-9._-]{0,63}`; minuscules obligatoires, pas d'espace, slash, encodage percent, segment vide, point seul ou double point.
- Les deux segments sont obligatoires et sensibles à la casse (la grammaire impose déjà les minuscules).
- Le certificat porte exactement un SAN URI ALADDINO pour cette identité. Les URI supplémentaires de ce namespace, les doublons et les URI mal formées sont rejetés.
- `instance_id` identifie une instance d'exécution enregistrée, pas un processus redémarré. Un redémarrage conserve l'identifiant si l'instance logique est la même ; une nouvelle instance reçoit un nouvel identifiant et un certificat/registre correspondant.
- Le `node_id` et l'`instance_id` HELLO doivent correspondre à la fois au SAN et au registre. Les valeurs du HELLO ne déterminent jamais l'identité.
- Python `ssl.match_hostname` n'est pas utilisé pour le SAN URI. Les contextes utilisent `CERT_REQUIRED` et validation de chaîne, avec `check_hostname=False`; après handshake, une fonction dédiée extrait et compare strictement le SAN URI, le fingerprint, l'EKU, les dates et le registre avant toute lecture de message applicatif. Aucune donnée applicative n'est traitée avant cette vérification.

### 12.2 Vérification de l'identité serveur par le client

Le client reçoit le `expected_node_id` et `expected_instance_id` depuis une configuration locale validée ou un enregistrement de registre préalablement approuvé ; jamais depuis le serveur ni depuis le HELLO reçu. Après validation de chaîne, le client vérifie le SAN URI exact, l'état actif du registre et l'empreinte autorisée pour le serveur attendu. Toute absence ou divergence ferme la connexion. Le serveur applique symétriquement ces contrôles au certificat client.

### 12.3 Révocation — registre local fail-closed

Mécanisme de référence proposé : registre SQLite local autoritatif, pas de CRL ni OCSP dans cette tranche mono-hôte. Les champs de révocation sont lus depuis la même base que le registre avant chaque message et au moins toutes les 30 secondes sur une connexion persistante. Toute erreur de lecture, base indisponible, état inconnu ou révocation constatée ferme la connexion ; aucune mise en cache positive au-delà de 30 secondes.

- Champs : `revoked_at` UTC, `revocation_reason_code` enum sans texte libre sensible, `revocation_revision` entier monotone.
- Une transaction de révocation incrémente `revocation_revision`; le processus conserve la dernière révision observée et refuse toute régression (anti-rollback).
- À chaque démarrage, le processus charge la révision persistée ; absence de métadonnée de révision ou corruption du registre = LINK désactivé.
- Le registre local est l'autorité de décision ; aucune source externe n'est supposée. Si une future réplication/importation est introduite, elle exigera un artefact signé, un numéro de génération monotone et une règle explicite de fraîcheur avant toute activation.
- Revalidation du certificat, du registre et de la révocation toutes les 30 secondes ; durée maximale d'une connexion : 10 minutes, puis reconnexion et handshake complet. Une révocation déclenche une fermeture au prochain contrôle, au plus tard dans les 30 secondes.

### 12.4 Fingerprint et rotation

- Algorithme : SHA-256 sur le DER exact du certificat X.509 ; représentation canonique hexadécimale minuscule de 64 caractères, sans séparateur.
- Le registre stocke `fingerprint_current` obligatoire et `fingerprint_next` nullable, ainsi que `fingerprint_next_not_before` et `fingerprint_overlap_until` UTC.
- Pendant la fenêtre de rotation, current et next sont acceptés uniquement pour le même node/instance/SAN, si les dates de transition sont cohérentes. Après promotion atomique, next devient current et l'ancienne empreinte est rejetée.
- Fenêtre de chevauchement proposée : 24 heures maximum. Pas de pinning facultatif : le pinning du registre est obligatoire.
- Une empreinte inconnue, hors fenêtre, révoquée ou mal formée est refusée.

### 12.5 Modèle de registre et migration

Le `NodeRegistryStore` existant porte actuellement `node_id`, `instance_id`, `roles_json`, `token_hash`, `certificate_fingerprint`, `created_at`, `expires_at`, `revoked_at`, `revoked_reason`. Il ne porte pas encore l'ensemble des métadonnées LINK. La migration proposée est additive et versionnée ; aucun champ existant n'est supprimé ni réinterprété.

Champs à ajouter :
- `san_uri TEXT` (unique, non-null pour un nœud LINK activé) ;
- `fingerprint_current TEXT`, `fingerprint_next TEXT`, `fingerprint_next_not_before TEXT`, `fingerprint_overlap_until TEXT` ;
- `certificate_serial TEXT`, `certificate_issuer_sha256 TEXT`, `certificate_not_before TEXT`, `certificate_not_after TEXT`, `certificate_eku TEXT` ;
- `revocation_revision INTEGER NOT NULL DEFAULT 0`, `revocation_reason_code TEXT` ;
- `link_enabled INTEGER NOT NULL DEFAULT 0` (tous les enregistrements historiques restent désactivés après migration).
Une table séparée `link_hello_nonces` stocke `nonce_hash PRIMARY KEY`, `node_id`, `instance_id`, `seen_at`, `expires_at`. Une table de métadonnées stocke la révision monotone du registre. Migration transactionnelle, sauvegarde préalable, tests upgrade/downgrade et compatibilité avec les anciens tokens à spécifier avant codage. Aucun enregistrement existant n'est automatiquement activé pour LINK.

### 12.6 Mapping ACL message_type → (Action, Zone)

L'autorisation est évaluée pour **chaque message**, après authentification, sur le rôle effectif enregistré ; le rôle annoncé par HELLO ne confère aucun droit. Le type inconnu, non mappé ou interdit est refusé. Les contrôles existants `check_access(role, action, zone)` sont réutilisés ; les actions LINK dédiées ci-dessous devront être ajoutées à l'enum et à la matrice avant implémentation.

| MessageType | Action | Zone |
|---|---|---|
| `TASK` | `EXECUTE_ALLOWLISTED` | `CANONICAL` |
| `DELIBERATION` | `READ_OPINIONS` | `ANALYTIC` |
| `OPINION` | `WRITE_OPINION` | `STAGING_BOARD` |
| `CHALLENGE` | `WRITE_CHALLENGE` | `ANALYTIC` |
| `FACT_CHECK` | `WRITE_FACT_CHECK` | `ANALYTIC` |
| `RISK_REVIEW` | `WRITE_RISK_REVIEW` | `ANALYTIC` |
| `SYNTHESIS` | `SYNTHESIZE` | `ANALYTIC` |
| `AUDIT_REPORT` | `WRITE_AUDIT` | `AUDIT_LOG` |
| `VALIDATION_REPORT` | `WRITE_AUDIT` | `AUDIT_LOG` |
| `HUMAN_APPROVAL_REF` | `CONSUME_GO` | `CANONICAL` |
| `ACK`, `STATUS`, `ERROR`, `HEARTBEAT`, `GOODBYE` | `LINK_CONTROL` | `AUDIT_LOG` |
| `CAPABILITIES` | `LINK_CONTROL` | `AUDIT_LOG` |
| `CANCEL` | `LINK_CANCEL` | `STAGING_BOARD` |
| `ARTIFACT_OFFER` | `LINK_ARTIFACT_WRITE` | `ARTIFACT_STORE` |\n| `ARTIFACT_GET` | `LINK_ARTIFACT_READ` | `ARTIFACT_STORE` |\n| `ARTIFACT_ACK` | `LINK_CONTROL` | `AUDIT_LOG` |

Les lignes utilisant `LINK_CONTROL`, `LINK_CANCEL`, `LINK_ARTIFACT_READ` et `LINK_ARTIFACT_WRITE` sont des actions dédiées **à créer** ; aucun droit n'est accordé implicitement par leur définition. Le mapping TASK et HUMAN_APPROVAL_REF reste soumis à validation MAIN-AUDIT/HUMAIN : un message ne peut jamais provoquer un GO, une écriture canonique ou une opération non allowlistée. `HELLO` est exclusivement un message de handshake, hors enveloppe métier et hors ACL métier. Les types non listés, dont `POLICY_VIOLATION` et `CALIBRATION`, sont refusés jusqu'à mapping explicite. Pour les types à action dépendant du sens (lecture/écriture), le mapping est déterminé par le type et le sens directionnel validé ; jamais par une valeur libre du payload.

### 12.7 Paramètres de référence testables

| Paramètre | Valeur proposée |
|---|---:|
| HELLO max | 8 KiB |
| CAPABILITIES max | 16 KiB |
| Enveloppe max | 1 MiB |
| Timeout handshake TLS | 5 s |
| Timeout lecture initiale | 5 s |
| Timeout lecture inter-octets | 10 s |
| Connexions simultanées max | 8 |
| Skew horloge accepté | ±30 s |
| TTL nonce HELLO | 120 s |
| Durée max connexion | 600 s |
| Revalidation registre/révocation | 30 s |
| Retry max | 5 tentatives |
| Backoff initial / plafond | 1 s / 30 s |
| Jitter | uniforme 0–25 % du délai |
| Rétention DLQ | 7 jours |
| Taille DLQ max | 10 000 entrées |

Ces valeurs sont des constantes de contrat proposées, injectables dans les tests. Leur changement exige mise à jour de la spec et des tests de frontière.

### 12.8 Anti-replay HELLO

Nonce cryptographiquement aléatoire de 256 bits, encodé base64url sans padding ; unicité globale par paire `(node_id, instance_id)` au sein du registre local, avec contrainte unique sur le hash SHA-256 du nonce. Enregistrement atomique avant acceptation du HELLO, TTL 120 secondes, horodatage `issued_at` contrôlé avec skew ±30 secondes et `expires_at` ≤ 120 secondes après émission. Les nonces expirés sont purgés ; les empreintes des nonces récents sont persistées et survivent au redémarrage. Si la table ou le registre est indisponible, HELLO refusé. Le rejeu après redémarrage est donc rejeté tant que l'entrée est dans son TTL.

### 12.9 ACK, erreurs, DLQ et opérations de rejeu

Schéma DLQ minimal : `entry_id`, `message_id`, `idempotency_key`, `canonical_hash`, `node_id`, `message_type`, `created_at`, `attempt_count`, `last_error_code`, `next_attempt_at`, `status`. Aucun payload, token, certificat privé, exception brute ou texte distant n'est conservé. `last_error_code` est un enum local fermé ; toute erreur inconnue devient `INTERNAL_REDACTED`.

Codes retryables : `TEMPORARY_UNAVAILABLE`, `TIMEOUT`, `STORAGE_BUSY`. Codes terminaux : `AUTH_FAILED`, `ACL_DENIED`, `SCHEMA_INVALID`, `EXPIRED`, `IDEMPOTENCY_CONFLICT`, `CERTIFICATE_INVALID`, `REVOKED`, `POLICY_DENIED`. Le rejeu DLQ requiert une opération explicite `REPLAY_DLQ_ENTRY` autorisée par ACL et auditée ; il réutilise obligatoirement la clé d'idempotence et le hash d'origine. Même clé/même hash retourne le résultat durable existant sans seconde exécution ; même clé/hash différent est terminalement refusé. Aucune remise en file ne contourne l'idempotence ni le GO HUMAIN.

### 12.10 Certificats de test et coexistence HTTP

Choix proposé : dépendance de test `cryptography` épinglée dans le groupe de dépendances de développement, uniquement pour générer des certificats X.509 éphémères sous `tmp_path`. Les clés sont créées à la volée, jamais écrites dans le dépôt, jamais partagées entre tests, supprimées avec le répertoire temporaire. Pas d'appel à une CA réelle ni de secret réel. Si la politique de dépendances refuse `cryptography`, arrêter et soumettre une décision dédiée avant de substituer openssl CLI.

LINK est un transport distinct et ne remplace pas l'API HTTP locale `/api/*`. Aucun downgrade LINK→HTTP n'est permis. `X-Node-Token` reste propre au middleware HTTP existant et est toujours rejeté sur LINK, même si fourni en en-tête ou dans HELLO ; test négatif obligatoire. Aucun fallback du handshake mTLS vers token ou HTTP.

### 12.11 Audit et matrice des tests négatifs

- Hash journalisé : SHA-256 hex minuscule de l'enveloppe canonique ; jamais le payload ni le nonce en clair. Le hash n'est pas un mécanisme d'authentification.
- Erreurs : codes enum fermés et textes internes expurgés ; aucune exception brute, donnée de certificat privée, token ou payload dans les journaux.
- Tests négatifs obligatoires : révocation/registre indisponible, révision rollback, certificat expiré, EKU incorrect, SAN URI absent/mismatch/doublonné, fingerprint mismatch et rotation hors fenêtre, CA inconnue, TLS 1.1/suite faible, HELLO surdimensionné, nonce rejoué après redémarrage, skew excessif, ACK perdu puis retry idempotent, redaction DLQ, bind non-loopback refusé, tentative `X-Node-Token` sur LINK refusée, ACL refusée à chaque type/direction, serveur présentant un node_id inattendu.
- Les conditions de la section 9 doivent chacune pointer vers au moins un test nommé ; aucune condition n'est considérée satisfaite par une déclaration documentaire seule.

### 12.12 État de décision

Tous les choix de cette section restent **PROPOSED** jusqu'à revue MAIN-AUDIT et décision HUMAIN sur les éléments qui modifient la politique de sécurité (identité, révocation, mapping des actions, rotation et dépendances). Ils permettent de préparer les cas de test sur papier, pas de lancer l'étape TLS, de migrer le registre, d'ouvrir un socket ou d'activer LINK. La première tranche de code éventuellement autorisable reste limitée aux contrats purs HELLO/CAPABILITIES après validation explicite de cette spécification.


### 12.12 Horodatages canoniques des contrats

Tous les champs temporels des contrats HELLO et CAPABILITIES, notamment `issued_at` et `expires_at`, utilisent exclusivement le format UTC `YYYY-MM-DDTHH:MM:SSZ` (secondes entières, suffixe `Z`, aucun offset alternatif ni fraction de seconde). Les formes `+00:00`, offsets non nuls, séparateur espace, fractions et timestamps sans fuseau sont rejetés à l'entrée. Les contrats conservent et restituent exactement cette représentation dans `to_dict()`. Cette règle garantit qu'un même instant possède une représentation JSON unique avant toute canonicalisation, empreinte ou signature. Elle ne constitue pas à elle seule une signature ni une preuve d'authenticité.
