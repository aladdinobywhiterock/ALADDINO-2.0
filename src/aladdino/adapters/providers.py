"""DeepSeek Harness, Antigravity, and generic remote API model adapters."""

from __future__ import annotations

import json
import os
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
from .security_guard import resolve_secret_from_env


class DeepSeekHarnessAdapter(ModelAdapter):
    """Adapter for DeepSeek Harness only when an explicit documented endpoint is configured."""

    provider_name = "deepseek_harness"

    def __init__(self, transport: HttpTransport | None = None) -> None:
        self._custom_transport = transport is not None
        self._transport = transport or (
            lambda m, u, b, h, t, **kw: default_http_json_transport(m, u, b, h, t, **kw)
        )

    def _resolve_endpoint(self, config: dict[str, Any]) -> str | None:
        if config.get("endpoint"):
            return str(config["endpoint"]).rstrip("/")
        env_var = config.get("endpoint_env_var")
        if env_var:
            val = os.environ.get(str(env_var), "").strip()
            return val.rstrip("/") if val else None
        return None

    def probe_capabilities(self, config: dict[str, Any]) -> ModelCapability:
        model_id = str(config["id"])
        model_name = str(config["model_name"])
        endpoint = self._resolve_endpoint(config)
        if not endpoint:
            return ModelCapability(
                model_id=model_id,
                provider=self.provider_name,
                model_name=model_name,
                available=False,
                capabilities=tuple(config.get("capabilities", ())),
                supports_cancellation=False,
                detail="Endpoint DeepSeek Harness non configuré",
            )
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
                self._transport(
                    "GET",
                    f"{endpoint}/health",
                    None,
                    {},
                    min(int(config.get("probe_timeout_seconds", config.get("timeout_seconds", 2))), 2),
                )
            else:
                self._transport(
                    "GET",
                    f"{endpoint}/health",
                    None,
                    {},
                    min(int(config.get("probe_timeout_seconds", config.get("timeout_seconds", 2))), 2),
                    pinned_ips=ips,
                )
            return ModelCapability(
                model_id=model_id,
                provider=self.provider_name,
                model_name=model_name,
                available=True,
                capabilities=tuple(config.get("capabilities", ())),
                supports_cancellation=False,
                detail="available",
            )
        except Exception as exc:
            return ModelCapability(
                model_id=model_id,
                provider=self.provider_name,
                model_name=model_name,
                available=False,
                capabilities=tuple(config.get("capabilities", ())),
                detail=str(exc),
            )

    def invoke(
        self,
        request: ModelRequest,
        config: dict[str, Any],
        cancel_event: threading.Event | None = None,
    ) -> ModelResponse:
        if cancel_event is not None and cancel_event.is_set():
            raise AdapterCancelledError(f"Requête annulée: {request.request_id}")
        endpoint = self._resolve_endpoint(config)
        if not endpoint:
            raise AdapterUnavailableError(
                "DeepSeek Harness indisponible: aucun endpoint documenté configuré"
            )
        ok, reason, ips = validate_endpoint_and_resolve(endpoint, allow_loopback=True, resolve_dns=True)
        if not ok:
            raise AdapterUnavailableError(f"Endpoint refusé ({reason})")
        token = resolve_secret_from_env(config, required=False)
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        timeout = int(request.timeout_seconds or config.get("timeout_seconds", 30))

        payload: dict[str, Any] = {
            "request_id": request.request_id,
            "model": config["model_name"],
            "prompt": request.prompt,
            "system_prompt": request.system_prompt,
        }
        if request.structured_schema is not None:
            payload["structured_schema"] = request.structured_schema

        t0 = time.perf_counter()
        if self._custom_transport:
            raw = self._transport(
                "POST",
                f"{endpoint}/v1/tasks/invoke",
                payload,
                headers,
                timeout,
            )
        else:
            raw = self._transport(
                "POST",
                f"{endpoint}/v1/tasks/invoke",
                payload,
                headers,
                timeout,
                pinned_ips=ips,
                cancel_event=cancel_event,
            )
        latency_ms = int((time.perf_counter() - t0) * 1000)
        usage = raw.get("usage") if isinstance(raw.get("usage"), dict) else {}
        return ModelResponse(
            request_id=request.request_id,
            provider=self.provider_name,
            model_id=request.model_id,
            model_name=str(config["model_name"]),
            text=str(raw.get("text") or raw.get("output") or ""),
            structured_data=raw.get("structured_data")
            if isinstance(raw.get("structured_data"), dict)
            else None,
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
            latency_ms=latency_ms,
            cost_usd=Decimal("0"),
        )


class AntigravityAdapter(ModelAdapter):
    """Adapter for Antigravity IDE interactive/bridge mode (no undocumented API assumed)."""

    provider_name = "antigravity"

    def __init__(self, bridge_handler: Any = None) -> None:
        self._bridge_handler = bridge_handler

    def probe_capabilities(self, config: dict[str, Any]) -> ModelCapability:
        return ModelCapability(
            model_id=str(config["id"]),
            provider=self.provider_name,
            model_name=str(config["model_name"]),
            available=self._bridge_handler is not None,
            capabilities=tuple(config.get("capabilities", ())),
            supports_cancellation=False,
            detail="bridge_configured"
            if self._bridge_handler is not None
            else "Session interactive IDE (aucune API HTTP automatique documentée)",
        )

    def invoke(
        self,
        request: ModelRequest,
        config: dict[str, Any],
        cancel_event: threading.Event | None = None,
    ) -> ModelResponse:
        if cancel_event is not None and cancel_event.is_set():
            raise AdapterCancelledError(f"Requête annulée: {request.request_id}")
        if self._bridge_handler is None:
            raise AdapterUnavailableError(
                "Antigravity fonctionne en session IDE interactive sans pont automatisé configuré"
            )
        t0 = time.perf_counter()
        result = self._bridge_handler(request, config)
        latency_ms = int((time.perf_counter() - t0) * 1000)
        return ModelResponse(
            request_id=request.request_id,
            provider=self.provider_name,
            model_id=request.model_id,
            model_name=str(config["model_name"]),
            text=str(result.get("text", "")),
            structured_data=result.get("structured_data"),
            latency_ms=latency_ms,
            cost_usd=Decimal("0"),
        )


class RemoteApiAdapter(ModelAdapter):
    """Generic OpenAI-compatible remote API adapter using environment-only secret references."""

    provider_name = "remote_api"

    def __init__(self, transport: HttpTransport | None = None) -> None:
        self._custom_transport = transport

    def probe_capabilities(self, config: dict[str, Any]) -> ModelCapability:
        model_id = str(config["id"])
        model_name = str(config["model_name"])
        endpoint = str(config.get("endpoint") or "").strip()
        if endpoint:
            _allow_lb = bool(config.get("allow_loopback", False))
            ok, reason, _ = validate_endpoint_and_resolve(endpoint, allow_loopback=_allow_lb, resolve_dns=True)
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
            secret = resolve_secret_from_env(config, required=True)
            available = bool(secret and endpoint)
            detail = "configured" if available else "endpoint manquant"
        except Exception as exc:
            available = False
            detail = str(exc)
        return ModelCapability(
            model_id=model_id,
            provider=self.provider_name,
            model_name=model_name,
            available=available,
            capabilities=tuple(config.get("capabilities", ())),
            supports_cancellation=False,
            detail=detail,
        )

    def invoke(
        self,
        request: ModelRequest,
        config: dict[str, Any],
        cancel_event: threading.Event | None = None,
    ) -> ModelResponse:
        if cancel_event is not None and cancel_event.is_set():
            raise AdapterCancelledError(f"Requête annulée: {request.request_id}")

        secret = resolve_secret_from_env(config, required=True)
        endpoint = str(config.get("endpoint") or "").strip()
        if not endpoint:
            raise AdapterUnavailableError("Endpoint distant manquant")
        _allow_lb = bool(config.get("allow_loopback", False))
        ok, reason, ips = validate_endpoint_and_resolve(endpoint, allow_loopback=_allow_lb, resolve_dns=True)
        if not ok:
            raise AdapterUnavailableError(f"Endpoint refusé ({reason})")


        messages: list[dict[str, str]] = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.append({"role": "user", "content": request.prompt})

        body: dict[str, Any] = {
            "model": config["model_name"],
            "messages": messages,
        }
        if request.structured_schema is not None:
            body["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "aladdino_response",
                    "schema": request.structured_schema,
                },
            }
        headers = {"Authorization": f"Bearer {secret}"}
        timeout = int(request.timeout_seconds or config.get("timeout_seconds", 30))

        t0 = time.perf_counter()
        if self._custom_transport is not None:
            raw = self._custom_transport("POST", endpoint, body, headers, timeout)
        else:
            raw = default_http_json_transport(
                "POST",
                endpoint,
                body,
                headers,
                timeout,
                extra_secrets=(secret or ""),
                pinned_ips=ips,
                cancel_event=cancel_event,
            )
        if cancel_event is not None and cancel_event.is_set():
            raise AdapterCancelledError(f"Requête annulée: {request.request_id}")
        latency_ms = int((time.perf_counter() - t0) * 1000)

        choices = raw.get("choices") or []
        content = ""
        if choices and isinstance(choices[0], dict):
            msg = choices[0].get("message") or {}
            content = str(msg.get("content") or "")

        usage = raw.get("usage") if isinstance(raw.get("usage"), dict) else {}
        p_tok = usage.get("prompt_tokens")
        c_tok = usage.get("completion_tokens")
        rate = Decimal(str(config.get("cost_per_1k_tokens_usd", "0")))
        total_tok = (p_tok or 0) + (c_tok or 0)
        cost = (Decimal(total_tok) / Decimal("1000")) * rate

        structured = None
        if request.structured_schema is not None and content.strip():
            try:
                parsed = json.loads(content)
                if isinstance(parsed, dict):
                    structured = parsed
            except json.JSONDecodeError:
                structured = None

        return ModelResponse(
            request_id=request.request_id,
            provider=self.provider_name,
            model_id=request.model_id,
            model_name=str(config["model_name"]),
            text=content,
            structured_data=structured,
            prompt_tokens=p_tok,
            completion_tokens=c_tok,
            latency_ms=latency_ms,
            cost_usd=cost,
        )
