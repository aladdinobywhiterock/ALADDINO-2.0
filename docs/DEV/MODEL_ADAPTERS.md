# Couche d'intégration des modèles IA — ALADDINO 2.0 (PHASE-DEV-003)

## 1. Architecture des adaptateurs (`aladdino.adapters`)

- **`ModelAdapter` (`base.py`) :** interface commune (`probe_capabilities`, `invoke`, `cancel`) retournant un `ModelCapability` ou un `ModelResponse` normalisé (`text`, `structured_data`, `prompt_tokens`, `completion_tokens`, `latency_ms`, `cost_usd` en `Decimal`).
- **Connecteurs implémentés :**
  1. **`OllamaAdapter` (`ollama_adapter.py`) :** interroge `/api/tags` pour la détection de disponibilité et `/api/chat` pour l'inférence locale sans dépendance externe.
  2. **`DeepSeekHarnessAdapter` (`providers.py`) :** ne contacte un endpoint (`endpoint` ou `DEEPSEEK_HARNESS_ENDPOINT`) que s'il est explicitement configuré et documenté ; sinon renvoie proprement `UNAVAILABLE`.
  3. **`AntigravityAdapter` (`providers.py`) :** reflète le mode session IDE interactive (ou un pont explicitement injecté), sans inventer d'API HTTP non documentée.
  4. **`RemoteApiAdapter` (`providers.py`) :** adaptateur compatible OpenAI (`/v1/chat/completions`) pour futures APIs distantes, avec calcul de coût exact en `Decimal`.
- **`ModelRegistry` (`registry.py`) :** charge les configurations JSON sans toucher au cœur du moteur, gère la détection de capacités, l'annulation (`cancel_request`) et le fallback sur modèles alternatifs.

## 2. Contrôles de sécurité (`security_guard.py`)

- Aucun secret en dur dans la configuration (`api_key`, `token`, `secret`, `password` rejetés à l'enregistrement).
- Résolution stricte via `secret_env_var` (`os.environ`).
- Masquage automatique (`redact_secrets`) des tokens `Bearer`, `sk-*`, `gh*_*` et secrets connus dans les messages d'erreur/journaux.
- Rejet des tentatives d'exécution de commande shell libre issues d'une réponse IA (`reject_raw_shell_from_ai`).
- Politique d'autorisation explicite obligatoire pour toute action système (`authorize_system_action`).
