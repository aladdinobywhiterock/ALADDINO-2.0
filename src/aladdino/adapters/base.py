"""Common adapter interfaces, normalized request/response models, and errors."""

from __future__ import annotations

import threading
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any, Callable

from aladdino.domain.models import new_id


class AdapterError(RuntimeError):
    """Base error for model adapters."""


class AdapterUnavailableError(AdapterError):
    """Raised when a provider or model is unreachable or disabled."""


class AdapterTimeoutError(AdapterError):
    """Raised when a model invocation exceeds its timeout."""


class AdapterCancelledError(AdapterError):
    """Raised when an in-flight model request is cancelled."""


@dataclass(frozen=True)
class ModelCapability:
    model_id: str
    provider: str
    model_name: str
    available: bool
    capabilities: tuple[str, ...] = ()
    supports_cancellation: bool = False
    supports_structured_output: bool = True
    detail: str = ""


@dataclass(frozen=True)
class ModelRequest:
    model_id: str
    prompt: str
    system_prompt: str = ""
    structured_schema: dict[str, Any] | None = None
    timeout_seconds: int = 30
    request_id: str = field(default_factory=lambda: new_id("REQ"))
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ModelResponse:
    request_id: str
    provider: str
    model_id: str
    model_name: str
    text: str
    structured_data: dict[str, Any] | None = None
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    latency_ms: int = 0
    cost_usd: Decimal = Decimal("0")
    raw_status: str = "OK"


HttpTransport = Callable[[str, str, dict[str, Any] | None, dict[str, str], int], dict[str, Any]]


class ModelAdapter(ABC):
    """Abstract provider adapter interface decoupling the orchestration engine from LLM vendors."""

    provider_name: str

    @abstractmethod
    def probe_capabilities(self, config: dict[str, Any]) -> ModelCapability:
        """Detect availability and supported capabilities without heavy inference."""

    @abstractmethod
    def invoke(
        self,
        request: ModelRequest,
        config: dict[str, Any],
        cancel_event: threading.Event | None = None,
    ) -> ModelResponse:
        """Send a structured request and return a normalized ModelResponse."""

    def cancel(self, request_id: str, cancel_event: threading.Event | None) -> bool:
        """Request cancellation if supported by the adapter."""
        if cancel_event is not None:
            cancel_event.set()
            return True
        return False
