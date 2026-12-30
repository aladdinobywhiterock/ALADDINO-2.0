"""Security guard for model adapters: secret redaction, no raw shell, explicit policy."""

from __future__ import annotations

import os
import re
from typing import Any, Callable, Iterable

SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"Bearer\s+[A-Za-z0-9\-._~+/]+=*", re.IGNORECASE),
    re.compile(r"\bsk-[A-Za-z0-9]{10,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{10,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{10,}\b"),
    re.compile(r"\bsk-proj-[A-Za-z0-9_-]{10,}\b"),
    re.compile(r"\bsk-ant-api03-[A-Za-z0-9_-]{10,}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"),
    # Redact credential values in free-form provider error messages.
    re.compile(r"(?i)\\b(?:credential|client[_ -]?secret|api[_ -]?key|password|token)\\s*[:=]?\\s*([^\\s,;]+)"),
)

RAW_SHELL_MARKERS: tuple[str, ...] = (
    "subprocess.",
    "os.system(",
    "Invoke-Expression",
    "iex ",
    "cmd /c",
    "powershell -e",
    "bash -c",
    "sh -c",
)


class AdapterSecurityError(PermissionError):
    """Raised when an adapter or model response violates security policy."""


def resolve_secret_from_env(
    config: dict[str, Any], *, required: bool = False
) -> str | None:
    """Resolve an API secret exclusively from an environment variable reference."""
    for forbidden_key in ("api_key", "token", "secret", "password"):
        if forbidden_key in config and config[forbidden_key]:
            raise AdapterSecurityError(
                f"Secret en clair interdit dans la configuration ({forbidden_key}); "
                "utiliser secret_env_var."
            )

    env_name = config.get("secret_env_var")
    if not env_name:
        if required:
            raise AdapterSecurityError("secret_env_var requis pour cet adaptateur distant")
        return None

    value = os.environ.get(str(env_name), "").strip()
    if required and not value:
        raise AdapterSecurityError(
            f"Variable d'environnement absente ou vide: {env_name}"
        )
    return value or None


def redact_secrets(text: str, extra_secrets: Iterable[str] = ()) -> str:
    """Mask known token patterns and explicit secret strings before logging or errors."""
    redacted = text
    for secret in extra_secrets:
        if secret and len(secret) >= 4:
            redacted = redacted.replace(secret, "[REDACTED]")
    for pat in SECRET_PATTERNS:
        redacted = pat.sub("[REDACTED]", redacted)
    return redacted


def reject_raw_shell_from_ai(text: str, structured_data: dict[str, Any] | None = None) -> None:
    """Reject any model output attempting to pass an arbitrary shell command for execution."""
    if structured_data and any(
        k in structured_data for k in ("shell_command", "raw_command", "bash", "powershell")
    ):
        raise AdapterSecurityError(
            "Exécution de commande système libre issue d'une réponse IA refusée"
        )
    lowered = text.lower()
    for marker in RAW_SHELL_MARKERS:
        if marker.lower() in lowered and ("execute" in lowered or "run" in lowered or "shell" in lowered):
            raise AdapterSecurityError(
                "Directive shell potentiellement exécutable détectée dans la réponse IA"
            )


PolicyEvaluator = Callable[[str, dict[str, Any]], bool]


def authorize_system_action(
    action_id: str,
    context: dict[str, Any],
    policy: PolicyEvaluator | None = None,
) -> None:
    """Require an explicit authorization policy decision before any system action."""
    if policy is None:
        raise AdapterSecurityError(
            f"Aucune politique d'autorisation explicite fournie pour l'action '{action_id}'"
        )
    if not policy(action_id, context):
        raise AdapterSecurityError(f"Action système refusée par la politique: {action_id}")


_SENSITIVE_FIELD_NAMES = frozenset({
    "api_key", "apikey", "token", "access_token", "refresh_token",
    "client_secret", "secret", "password", "authorization",
})


def redact_sensitive_data(
    value: Any, extra_secrets: Iterable[str] = ()
) -> Any:
    """Recursively redact secret-bearing fields and token strings in structured data.

    The function returns a new structure and never mutates caller-owned values.
    Non-string scalar values are preserved.
    """
    if isinstance(value, dict):
        cleaned: dict[Any, Any] = {}
        for key, item in value.items():
            normalized_key = str(key).strip().lower().replace("-", "_")
            if normalized_key in _SENSITIVE_FIELD_NAMES:
                cleaned[key] = "[REDACTED]" if item not in (None, "") else item
            else:
                cleaned[key] = redact_sensitive_data(item, extra_secrets)
        return cleaned
    if isinstance(value, list):
        return [redact_sensitive_data(item, extra_secrets) for item in value]
    if isinstance(value, tuple):
        return tuple(redact_sensitive_data(item, extra_secrets) for item in value)
    if isinstance(value, str):
        return redact_secrets(value, extra_secrets)
    return value
