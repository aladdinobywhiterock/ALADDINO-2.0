"""Ollama local model adapter."""

from __future__ import annotations

import json
import threading
import time
from decimal import Decimal
from typing import Any

from .base import (
    AdapterCancelledError,
    AdapterUnavailableError,
    HttpTransport,
    ModelAdapter,
    ModelCapability,
    ModelRequest,
    ModelResponse,
)
from .endpoint_validator import validate_endpoint_and_resolve
from .http_transport import default_http_json_transport


class OllamaAdapter(ModelAdapter):
    """Unified adapter for local Ollama REST endpoints (/api/tags and /api/chat)."""

    provider_name = "ollama"

    def __init__(self, transport: HttpTransport | None = None) -> None:
        self._custom_transport = transport is not None
        self._transport = transport or (
            lambda m, u, b, h, t, **kw: default_http_json_transport(m, u, b, h, t, **kw)
        )

    def probe_capabilities(self, config: dict[str, Any]) -> ModelCapability:
        endpoint = str(config.get("endpoint") or "http://127.0.0.1:11434").rstrip("/")
        model_name = str(config["model_name"])
        model_id = str(config["id"])
        timeout = min(int(config.get("probe_timeout_seconds", config.get("timeout_seconds", 2))), 2)

        ok, reason, ips = validate_endpoint_and_resolve(endpoint, allow_loopback=True, resolve_dns=True)
        if not ok:
            return ModelCapability(
                model_id=model_id,
                provider=self.provider_name,
                model_name=model_name,
                available=False,
                capabilities=tuple(config.get("capabilities", ())),
                supports_cancellation=False,
                detail=f"Endpoint refusé ({reason})",
            )

        try:
            if self._custom_transport:
                tags_resp = self._transport("GET", f"{endpoint}/api/tags", None, {}, timeout)
            else:
                tags_resp = self._transport("GET", f"{endpoint}/api/tags", None, {}, timeout, pinned_ips=ips)
        except Exception as exc:
            return ModelCapability(
                model_id=model_id,
                provider=self.provider_name,
                model_name=model_name,
                available=False,
                capabilities=tuple(config.get("capabilities", ())),
                supports_cancellation=False,
                detail=str(exc),
            )

        names = {
            str(item.get("name", ""))
            for item in tags_resp.get("models", [])
            if isinstance(item, dict)
        }
        found = model_name in names
        return ModelCapability(
            model_id=model_id,
            provider=self.provider_name,
            model_name=model_name,
            available=found,
            capabilities=tuple(config.get("capabilities", ())),
            supports_cancellation=False,
            detail="available" if found else f"Modèle absent d'Ollama: {model_name}",
        )

    def invoke(
        self,
        request: ModelRequest,
        config: dict[str, Any],
        cancel_event: threading.Event | None = None,
    ) -> ModelResponse:
        if cancel_event is not None and cancel_event.is_set():
            raise AdapterCancelledError(f"Requête annulée avant envoi: {request.request_id}")

        endpoint = str(config.get("endpoint") or "http://127.0.0.1:11434").rstrip("/")
        ok, reason, ips = validate_endpoint_and_resolve(endpoint, allow_loopback=True, resolve_dns=True)
        if not ok:
            raise AdapterUnavailableError(f"Endpoint refusé ({reason})")
        model_name = str(config["model_name"])
        timeout = int(request.timeout_seconds or config.get("timeout_seconds", 30))

        messages: list[dict[str, str]] = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.append({"role": "user", "content": request.prompt})

        body: dict[str, Any] = {
            "model": model_name,
            "messages": messages,
            "stream": False,
        }
        if request.structured_schema is not None:
            # Ollama >= 0.5 accepts a JSON schema object in 'format' for enforced output.
            # Older versions accept 'json' only.  We pass the schema directly.
            body["format"] = request.structured_schema

        t0 = time.perf_counter()
        if self._custom_transport:
            raw = self._transport("POST", f"{endpoint}/api/chat", body, {}, timeout)
        else:
            raw = self._transport("POST", f"{endpoint}/api/chat", body, {}, timeout, pinned_ips=ips, cancel_event=cancel_event)
        if cancel_event is not None and cancel_event.is_set():
            raise AdapterCancelledError(f"Requête annulée: {request.request_id}")

        latency_ms = int((time.perf_counter() - t0) * 1000)
        message_obj = raw.get("message") if isinstance(raw.get("message"), dict) else {}
        text = str(message_obj.get("content") or raw.get("response") or "")
        if not text and raw.get("error"):
            raise AdapterUnavailableError(str(raw["error"]))

        structured: dict[str, Any] | None = None
        if request.structured_schema is not None and text.strip():
            try:
                parsed = json.loads(text)
                if isinstance(parsed, dict):
                    structured = parsed
            except json.JSONDecodeError:
                structured = None

        return ModelResponse(
            request_id=request.request_id,
            provider=self.provider_name,
            model_id=request.model_id,
            model_name=model_name,
            text=text,
            structured_data=structured,
            prompt_tokens=raw.get("prompt_eval_count"),
            completion_tokens=raw.get("eval_count"),
            latency_ms=latency_ms,
            cost_usd=Decimal("0"),
        )
