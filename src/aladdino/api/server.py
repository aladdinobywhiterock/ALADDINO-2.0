"""Local-only HTTP API server for ALADDINO 2.0 control console (127.0.0.1)."""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sqlite3
import threading
from dataclasses import asdict, is_dataclass
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit

from aladdino.adapters.endpoint_validator import validate_endpoint
from aladdino.adapters.registry import ModelRegistry, create_model_operation_handler
from aladdino.adapters.security_guard import AdapterSecurityError, resolve_secret_from_env
from aladdino.domain.board import ChallengeSeverity, EvidenceStatus, FactCheck, RiskFactor, RiskReview
from aladdino.domain.models import (
    AgentRole,
    AgentStatus,
    ExecutionStatus,
    MessageStatus,
    TaskStatus,
)
from aladdino.orchestration.coordinator import MainLeadCoordinator, NoEligibleAgentError
from aladdino.orchestration.executor import OrchestratorEngine
from aladdino.orchestration.message_bus import MessageBus
from aladdino.orchestration.board_aggregation import aggregate_deliberation
from aladdino.orchestration.board_reproduction import reproduce_deliberation
from aladdino.orchestration.board_runtime import (
    assert_submit_allowed,
    visible_opinions_for,
)
from aladdino.orchestration.audit_journal import AuditJournal
from aladdino.orchestration.chair import build_synthesis
from aladdino.orchestration.operations import (
    op_deploy_pilot,
    op_merge_staging_to_canonical,
    op_rollback_deploy,
)
from aladdino.orchestration.sandbox import Sandbox
from aladdino.protocol.canonical import parse_strict_json
from aladdino.storage.board_store import BoardStore
from aladdino.governance.access_matrix import Action, Zone
from aladdino.governance.kill_switch import KillSwitchError, StopScope
from aladdino.governance.allowlist import validate_args
from aladdino.governance.identity import verify_request
from aladdino.governance.node_registry import NodeRegistryError, NodeRegistryStore
from aladdino.governance.go_approval import GoApproval, GoStore, ManifestCheck
from aladdino.protocol.canonical import canonical_json, sha256_hex
from aladdino.storage.sqlite_store import SqliteStore

log = logging.getLogger("aladdino.api")


_AUDIT_SENSITIVE_KEY = re.compile(
    r"(?:secret|token|password|credential|authorization|api[_-]?key|private[_-]?key)",
    re.IGNORECASE,
)


def _redact_audit_detail(raw: Any) -> Any:
    """Parse untrusted audit JSON and redact sensitive fields before serialization."""
    try:
        value = json.loads(raw) if isinstance(raw, str) else raw
    except (TypeError, ValueError):
        return {"_detail": "Détail indisponible (JSON invalide)"}

    def clean(item: Any) -> Any:
        if isinstance(item, dict):
            return {
                str(key): "[REDACTED]" if _AUDIT_SENSITIVE_KEY.search(str(key)) else clean(val)
                for key, val in item.items()
            }
        if isinstance(item, (list, tuple)):
            return [clean(val) for val in item]
        if isinstance(item, str):
            return re.sub(r"(?i)\bBearer\s+[^\s,;]+", "Bearer [REDACTED]", item)
        if item is None or isinstance(item, (bool, int, float)):
            return item
        return str(item)

    return clean(value)



STATIC_DIR = Path(__file__).resolve().parent.parent / "ui" / "static"
ALLOWED_STATIC_EXT = {".html", ".css", ".js", ".png", ".ico", ".svg", ".woff2", ".txt"}
MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".png": "image/png",
    ".ico": "image/x-icon",
    ".svg": "image/svg+xml",
    ".woff2": "font/woff2",
    ".txt": "text/plain; charset=utf-8",
}
CSP_HEADER = (
    "default-src 'self'; script-src 'self'; style-src 'self'; "
    "connect-src 'self'; img-src 'self' data:; object-src 'none'; "
    "base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
)


def _json_bytes(payload: dict) -> bytes:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")


def _serialize(obj: Any) -> Any:
    if isinstance(obj, Enum):
        return obj.value
    if isinstance(obj, Decimal):
        return str(obj)
    if is_dataclass(obj) and not isinstance(obj, type):
        return {k: _serialize(v) for k, v in asdict(obj).items()}
    if isinstance(obj, (list, tuple)):
        return [_serialize(v) for v in obj]
    if isinstance(obj, dict):
        return {k: _serialize(v) for k, v in obj.items()}
    return obj


class AladdinoControlApp:
    """Application facade connecting storage, coordinator, engine, and model registry."""

    def __init__(self, db_path: str | Path, config_path: str | Path | None = None, isolation: str = "thread") -> None:
        self.db_path = Path(db_path)
        self.db_path = Path(db_path)
        self.store = SqliteStore(db_path)
        self.bus = MessageBus(self.store)
        self.coordinator = MainLeadCoordinator(self.store, bus=self.bus)
        self.engine = OrchestratorEngine(self.store, coordinator=self.coordinator, bus=self.bus, isolation=isolation)
        self.registry = ModelRegistry()
        if config_path and Path(config_path).is_file():
            self.registry.load_from_json_file(config_path)
            for cfg in self.registry.list_configs():
                self.store.upsert_model_config(cfg)
        else:
            for cfg in self.store.list_model_configs():
                self.registry.register_model_config(cfg)

        from aladdino.orchestration.builtin_handlers import (
            echo_analysis_handler,
            model_invoke_handler,
            sensitive_proposal_handler,
        )

        self.engine.register_operation("echo_analysis", echo_analysis_handler)
        self.engine.register_operation("sensitive_proposal", sensitive_proposal_handler)
        if self.engine.isolation == "process":
            self.engine.register_operation("model_invoke", model_invoke_handler)
        else:
            self.engine.register_operation("model_invoke", create_model_operation_handler(self.registry))
        self.engine.recover_interrupted_tasks()

    def _prepare_task_payload(self, operation_id: str, payload: dict) -> dict:
        """DEV-012: en isolation processus, model_invoke a besoin des configs registry dans le payload."""
        if getattr(self.engine, "isolation", "thread") != "process":
            return payload
        if operation_id != "model_invoke":
            return payload
        enriched = dict(payload)
        enriched.setdefault("model_configs", self.registry.list_configs())
        return enriched

    def close(self) -> None:
        self.engine.close()
        self.store.close()

    def dashboard_snapshot(self) -> dict[str, Any]:
        agents = self.store.list_agents()
        tasks = self.store.list_tasks()
        approvals = self.store.list_approvals()
        errors = self.errors_snapshot()
        return {
            "agents_total": len(agents),
            "agents_available": sum(1 for a in agents if a.status == AgentStatus.AVAILABLE),
            "agents_unavailable": sum(1 for a in agents if a.status != AgentStatus.AVAILABLE),
            "tasks_by_status": {
                s.value: sum(1 for t in tasks if t.status == s) for s in TaskStatus
            },
            "approvals_pending": sum(1 for a in approvals if a.status.value == "PENDING"),
            "errors_count": len(errors),
            "has_demo_data": any(t.is_demo for t in tasks) or any(a.is_demo for a in approvals),
            "registered_operations": list(self.engine.registered_operations()),
        }

    def errors_snapshot(self) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        for a in self.store.list_agents():
            if a.status == AgentStatus.ERROR or a.last_error:
                items.append(
                    {
                        "source": "AGENT",
                        "id": a.agent_id,
                        "status": a.status.value,
                        "detail": a.last_error or "Agent en erreur",
                        "timestamp": a.updated_at,
                    }
                )
        for t in self.store.list_tasks():
            if t.last_error:
                items.append(
                    {
                        "source": "TASK",
                        "id": t.task_id,
                        "status": t.status.value,
                        "detail": t.last_error,
                        "timestamp": t.updated_at,
                    }
                )
        for e in self.store.list_executions():
            if e.status in (ExecutionStatus.FAILED, ExecutionStatus.TIMED_OUT):
                items.append(
                    {
                        "source": "EXECUTION",
                        "id": e.execution_id,
                        "status": e.status.value,
                        "detail": e.error_detail or "Échec d'exécution",
                        "timestamp": e.finished_at or e.started_at,
                    }
                )
        for m in self.store.list_messages():
            if m.status in (MessageStatus.FAILED, MessageStatus.TIMED_OUT):
                items.append(
                    {
                        "source": "MESSAGE",
                        "id": m.message_id,
                        "status": m.status.value,
                        "detail": m.error_detail or "Erreur de communication",
                        "timestamp": m.created_at,
                    }
                )
        items.sort(key=lambda x: x["timestamp"], reverse=True)
        return items

    def seed_demo_data(self) -> dict[str, Any]:
        """Populate explicitly labeled demo data (is_demo=True) if not already seeded."""
        self.coordinator.register_agent(
            agent_id="demo-1m-local",
            name="[DEMO] Producteur 1M",
            role=AgentRole.HAND_1M,
            responsibilities="Démonstration production locale",
            capabilities=("analysis", "code"),
            model_id="local-ollama-qwen2.5-coder-7b",
            is_local=True,
            cost_per_1k_tokens=Decimal("0"),
            avg_latency_ms=90,
        )
        self.coordinator.register_agent(
            agent_id="demo-2m-offline",
            name="[DEMO] Réviseur 2M (Hors ligne)",
            role=AgentRole.HAND_2M,
            responsibilities="Démonstration revue croisée",
            capabilities=("review",),
            model_id="local-deepseek-harness",
            is_local=True,
            cost_per_1k_tokens=Decimal("0"),
            avg_latency_ms=140,
        )
        self.coordinator.set_agent_status(
            "demo-2m-offline", AgentStatus.UNAVAILABLE, "[DEMO] Endpoint non configuré"
        )

        if self.store.get_task("DEMO-TASK-001") is None:
            t1 = self.coordinator.create_task(
                task_id="DEMO-TASK-001",
                title="[DEMO] Analyse locale de démonstration",
                description="Tâche de démonstration non réelle",
                operation_id="echo_analysis",
                priority=80,
                required_capabilities=("analysis",),
                is_demo=True,
            )
            self.engine.execute_task(t1.task_id)

        if self.store.get_task("DEMO-TASK-002") is None:
            self.coordinator.create_task(
                task_id="DEMO-TASK-002",
                title="[DEMO] Action sensible nécessitant validation humaine",
                description="Bloquée en attente d'approbation explicite",
                operation_id="sensitive_proposal",
                priority=95,
                required_capabilities=("analysis",),
                requires_human_approval=True,
                is_demo=True,
            )

        self.store.record_audit(
            "DEMO_DATA_SEEDED",
            "UI_USER",
            {"is_demo": True},
        )
        return {"seeded": True, "is_demo": True}


class ControlApiHandler(BaseHTTPRequestHandler):
    """HTTP handler bound to AladdinoControlApp and static UI assets."""

    def __init__(self, *args: Any, app: AladdinoControlApp, **kwargs: Any) -> None:
        self.app = app
        super().__init__(*args, **kwargs)

    def log_message(self, format: str, *args: Any) -> None:
        log.debug(format, *args)

    def _check_host(self) -> bool:
        host = (self.headers.get("Host") or "").split(":")[0].lower()
        if host and host not in ("127.0.0.1", "localhost"):
            self._send_json(403, {"error": "Host header non autorisé"})
            return False
        return True

    def _check_origin(self) -> bool:
        """Reject cross-origin browser POSTs (CSRF defense).

        Browsers always send Origin on cross-origin POST.  If Origin is present
        it must be a loopback origin; if absent, we treat the client as a
        non-browser (urllib/curl) and rely on the Host check + local binding.
        """
        origin = self.headers.get("Origin")
        if origin is None:
            return True
        if origin == "null":
            self._send_json(403, {"error": "Origin 'null' refusé"})
            return False
        parsed = urlsplit(origin)
        if parsed.scheme not in ("http", "https"):
            self._send_json(403, {"error": "Origin scheme non autorisé"})
            return False
        host = (parsed.hostname or "").lower()
        if host not in ("127.0.0.1", "localhost", "::1"):
            self._send_json(403, {"error": "Origin non autorisé"})
            return False
        return True

    def _read_json_body(self) -> dict[str, Any] | None:
        ct = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if ct != "application/json":
            self._send_json(415, {"error": "Content-Type: application/json requis"})
            return None
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(400, {"error": "Content-Length invalide"})
            return None
        if length <= 0 or length > 1_000_000:
            self._send_json(400, {"error": "Taille de requête invalide"})
            return None
        try:
            raw = self.rfile.read(length).decode("utf-8")
            parsed = parse_strict_json(raw)
            if not isinstance(parsed, dict):
                raise ValueError("JSON object attendu")
            return parsed
        except Exception:
            self._send_json(400, {"error": "JSON malformé"})
            return None

    def _send_json(self, code: int, data: Any) -> None:
        body = json.dumps(_serialize(data), ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", CSP_HEADER)
        self.end_headers()
        self.wfile.write(body)

    def _serve_static(self, rel_path: str) -> None:
        clean = "index.html" if rel_path in ("", "/") else rel_path.lstrip("/")
        target = (STATIC_DIR / clean).resolve()
        if not str(target).startswith(str(STATIC_DIR.resolve())) or target.suffix not in ALLOWED_STATIC_EXT:
            self._send_json(404, {"error": "Ressource introuvable"})
            return
        if not target.is_file():
            self._send_json(404, {"error": "Fichier introuvable"})
            return
        content = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", MIME_TYPES[target.suffix])
        self.send_header("Content-Length", str(len(content)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", CSP_HEADER)
        self.end_headers()
        self.wfile.write(content)

    # --- DEV-019 board endpoints ---
    def _board_store(self) -> BoardStore:
        return BoardStore(self.app.db_path.parent / "board.db")

    def _handle_list_deliberations(self) -> None:
        store = self._board_store()
        try:
            rows = store._conn.execute(
                "SELECT deliberation_id, subject, status, created_at FROM deliberations "
                "ORDER BY created_at DESC LIMIT 200"
            ).fetchall()
            self._send_json(200, {"items": [
                {"deliberation_id": r[0], "subject": r[1], "status": r[2], "created_at": r[3]}
                for r in rows
            ]})
        finally:
            store.close()

    def _handle_get_deliberation(self, path: str) -> None:
        parts = path.split("/")
        if len(parts) < 4 or not parts[3]:
            self._send_json(404, {"error": "deliberation inconnue"})
            return
        delib_id = parts[3]
        store = self._board_store()
        try:
            opinions = store.list_opinions(delib_id)
            if not opinions:
                self._send_json(404, {"error": "deliberation inconnue"})
                return
            challenges = store.list_challenges(delib_id)
            fact_checks = store.list_fact_checks(delib_id)
            risk_reviews = store.list_risk_reviews(delib_id)
            synthesis = aggregate_deliberation(delib_id, opinions, challenges)
            self._send_json(200, {
                "deliberation_id": delib_id,
                "opinion_count": len(opinions),
                "challenge_count": len(challenges),
                "opinions": [o.to_dict() for o in opinions],
                "challenges": [
                    {
                        "challenge_id": c.challenge_id,
                        "opinion_id": c.opinion_id,
                        "attack_family": c.attack_family,
                        "severity": c.severity.value,
                        "justification": c.justification,
                        "evidence": list(c.evidence),
                        "status": c.status,
                        "reviewer": c.reviewer,
                        "resolution": c.resolution,
                    }
                    for c in challenges
                ],
                "fact_checks": [{
                    "fact_check_id": item.fact_check_id,
                    "claim_id": item.claim_id,
                    "status": item.status.value,
                    "primary_source": item.primary_source,
                    "accessed_at": item.accessed_at,
                    "evidence_ref": item.evidence_ref,
                    "limits": item.limits,
                    "reviewer": item.reviewer,
                    "confidence": item.confidence,
                } for item in fact_checks],
                "risk_reviews": [{
                    "risk_review_id": item.risk_review_id,
                    "opinion_id": item.opinion_id,
                    "factors": [{
                        "name": factor.name, "severity": factor.severity.value,
                        "description": factor.description, "mitigation": factor.mitigation,
                    } for factor in item.factors],
                    "severity": item.severity.value,
                    "rule": item.rule,
                    "evidence": list(item.evidence),
                    "proposed_action": item.proposed_action,
                    "resolution": item.resolution,
                } for item in risk_reviews],
                "review_traceability": {
                    "red_team": {"records": len(challenges), "source": "challenges"},
                    "fact_checker": {
                        "claims": sum(len(o.key_claims) for o in opinions),
                        "source": "opinion.key_claims",
                        "fact_check_records_persisted": True,
                        "fact_check_records": len(fact_checks),
                    },
                    "risk_officer": {
                        "factors": sum(len(o.risk_factors) for o in opinions),
                        "source": "opinion.risk_factors",
                        "risk_review_records_persisted": True,
                        "risk_review_records": len(risk_reviews),
                    },
                },
                "synthesis": {
                    "synthesis_id": synthesis.synthesis_id,
                    "status": synthesis.status.value,
                    "distribution": synthesis.distribution,
                    "disagreement": {
                        "total": synthesis.disagreement.total,
                        "stance_dispersion": synthesis.disagreement.stance_dispersion,
                        "confidence_dispersion": synthesis.disagreement.confidence_dispersion,
                        "evidence_divergence": synthesis.disagreement.evidence_divergence,
                        "challenge_severity": synthesis.disagreement.challenge_severity,
                        "sample_size": synthesis.disagreement.sample_size,
                        "insufficient_count": synthesis.disagreement.insufficient_count,
                    },
                    "dissent_record": list(synthesis.dissent_record),
                    "not_concluded": list(synthesis.not_concluded),
                },
            })
        finally:
            store.close()

    def _handle_reproduce_deliberation(self, path: str) -> None:
        """DEV-045 — rejoue une délibération archivée et compare les synthèses."""
        parts = path.split("/")
        if len(parts) != 5 or parts[2] != "deliberations" or not parts[3] or parts[4] != "reproduce":
            self._send_json(404, {"error": "route inconnue"})
            return
        delib_id = parts[3]
        store = self._board_store()
        try:
            result = reproduce_deliberation(store, delib_id)
        finally:
            store.close()
        code = 200 if result.status != "NO_DATA" else 404
        self._send_json(code, result.to_dict())

    def _handle_create_fact_check(self, path: str) -> None:
        ok, role, _mode = self._require_node_auth(Action.WRITE_FACT_CHECK, Zone.ANALYTIC)
        if not ok:
            return
        parts = path.split("/")
        if len(parts) != 5 or parts[2] != "deliberations" or not parts[3] or parts[4] != "fact-checks":
            self._send_json(404, {"error": "route inconnue"})
            return
        deliberation_id = parts[3]
        try:
            body = self._read_json_body_strict()
            allowed = {"fact_check_id", "claim_id", "status", "primary_source",
                       "accessed_at", "evidence_ref", "limits", "reviewer", "confidence"}
            if set(body) - allowed:
                raise ValueError("champs inconnus")
            required = ("fact_check_id", "claim_id", "status", "primary_source",
                        "accessed_at", "evidence_ref")
            if any(not isinstance(body.get(k), str) or not body[k].strip() for k in required):
                raise ValueError("champs obligatoires invalides")
            if body.get("reviewer") not in (None, role):
                raise ValueError("reviewer doit correspondre au rôle authentifié")
            confidence = body.get("confidence")
            if confidence is not None and (isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1):
                raise ValueError("confidence doit être comprise entre 0 et 1")
            accessed = datetime.fromisoformat(body["accessed_at"].replace("Z", "+00:00"))
            if accessed.tzinfo is None:
                raise ValueError("accessed_at doit inclure un fuseau horaire")
            record = FactCheck(
                fact_check_id=body["fact_check_id"], claim_id=body["claim_id"],
                status=EvidenceStatus(body["status"]),
                primary_source=body["primary_source"], accessed_at=accessed.astimezone(timezone.utc).isoformat(),
                evidence_ref=body["evidence_ref"], limits=str(body.get("limits") or ""),
                reviewer=role, confidence=confidence,
            )
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})
            return
        store = self._board_store()
        try:
            opinions = store.list_opinions(deliberation_id)
            claims = {claim.claim_id for opinion in opinions for claim in opinion.key_claims}
            if not opinions:
                self._send_json(404, {"error": "deliberation inconnue"})
                return
            if record.claim_id not in claims:
                self._send_json(400, {"error": "claim_id absent de la délibération"})
                return
            try:
                store.add_fact_check(deliberation_id, record)
            except sqlite3.IntegrityError:
                self._send_json(409, {"error": "fact_check_id déjà utilisé"})
                return
        finally:
            store.close()
        self.app.store.record_audit("BOARD_FACT_CHECK_CREATED", role or "LEGACY", {
            "deliberation_id": deliberation_id, "fact_check_id": record.fact_check_id,
            "claim_id": record.claim_id, "status": record.status.value,
        })
        self._send_json(201, {"fact_check": record, "persisted": True})

    def _handle_create_risk_review(self, path: str) -> None:
        ok, role, _mode = self._require_node_auth(Action.WRITE_RISK_REVIEW, Zone.ANALYTIC)
        if not ok:
            return
        parts = path.split("/")
        if len(parts) != 5 or parts[2] != "deliberations" or not parts[3] or parts[4] != "risk-reviews":
            self._send_json(404, {"error": "route inconnue"})
            return
        deliberation_id = parts[3]
        try:
            body = self._read_json_body_strict()
            allowed = {"risk_review_id", "opinion_id", "factors", "severity", "rule",
                       "evidence", "proposed_action", "resolution"}
            if set(body) - allowed:
                raise ValueError("champs inconnus")
            required = ("risk_review_id", "opinion_id", "severity", "rule")
            if any(not isinstance(body.get(k), str) or not body[k].strip() for k in required):
                raise ValueError("champs obligatoires invalides")
            if not isinstance(body.get("factors", []), list) or not isinstance(body.get("evidence", []), list):
                raise ValueError("factors et evidence doivent être des listes")
            factors = []
            for item in body.get("factors", []):
                if not isinstance(item, dict) or set(item) - {"name", "severity", "description", "mitigation"}:
                    raise ValueError("facteur de risque invalide")
                if any(not isinstance(item.get(k), str) or not item[k].strip() for k in ("name", "severity", "description")):
                    raise ValueError("champs de facteur requis")
                factors.append(RiskFactor(
                    name=item["name"], severity=ChallengeSeverity(item["severity"]),
                    description=item["description"], mitigation=item.get("mitigation"),
                ))
            evidence = body.get("evidence", [])
            if any(not isinstance(v, str) or not v.strip() for v in evidence):
                raise ValueError("evidence invalide")
            if body.get("resolution") is not None and not isinstance(body["resolution"], str):
                raise ValueError("resolution invalide")
            record = RiskReview(
                risk_review_id=body["risk_review_id"], opinion_id=body["opinion_id"],
                factors=tuple(factors), severity=ChallengeSeverity(body["severity"]),
                rule=body["rule"], evidence=tuple(evidence),
                proposed_action=str(body.get("proposed_action") or ""),
                resolution=body.get("resolution"),
            )
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})
            return
        store = self._board_store()
        try:
            opinions = store.list_opinions(deliberation_id)
            if not opinions:
                self._send_json(404, {"error": "deliberation inconnue"})
                return
            if record.opinion_id not in {o.opinion_id for o in opinions}:
                self._send_json(400, {"error": "opinion_id absent de la délibération"})
                return
            try:
                store.add_risk_review(deliberation_id, record, datetime.now(timezone.utc).isoformat())
            except sqlite3.IntegrityError:
                self._send_json(409, {"error": "risk_review_id déjà utilisé"})
                return
        finally:
            store.close()
        self.app.store.record_audit("BOARD_RISK_REVIEW_CREATED", role or "LEGACY", {
            "deliberation_id": deliberation_id, "risk_review_id": record.risk_review_id,
            "opinion_id": record.opinion_id, "severity": record.severity.value,
        })
        self._send_json(201, {"risk_review": record, "persisted": True})

    def _handle_create_opinion(self) -> None:
        try:
            body = self._read_json_body_strict()
            _delib_id = body["deliberation_id"]
            _check_store = self._board_store()
            try:
                _status = _check_store.get_deliberation_status(_delib_id)
            finally:
                _check_store.close()
            if _status is not None:
                assert_submit_allowed(_status)
            ok, _role, _mode = self._require_node_auth(Action.WRITE_OPINION, Zone.STAGING_BOARD)
            if not ok:
                return
            from aladdino.domain.board import (
                Conviction, Forecast, ForecastIssue, Opinion, Stance, EvidenceStatus,
                KeyClaim, CounterEvidence, InvalidationCondition, RiskFactor, ChallengeSeverity,
            )
            fc_raw = body.get("forecast")
            forecast = None
            if fc_raw:
                forecast = Forecast(
                    issues=tuple(ForecastIssue(l, float(p)) for l, p in fc_raw.items()),
                    horizon=body.get("horizon", ""),
                    resolution_date=body.get("resolution_date", ""),
                )
            opinion = Opinion(
                opinion_id=body["opinion_id"],
                schema_version=body.get("schema_version", "1.0.0"),
                deliberation_id=body["deliberation_id"],
                analyst_id=body["analyst_id"],
                analyst_role=body.get("analyst_role", "ANALYST"),
                subject=body["subject"],
                stance=Stance(body["stance"]),
                conviction=Conviction(body.get("conviction", "MEDIUM")),
                thesis=body.get("thesis", ""),
                forecast=forecast,
                key_claims=tuple(
                    KeyClaim(
                        claim_id=item["claim_id"], text=item["text"], source=item["source"],
                        evidence_status=EvidenceStatus(item.get("evidence_status", "UNVERIFIED")),
                    )
                    for item in body.get("key_claims", ())
                ),
                counter_evidence=tuple(
                    CounterEvidence(
                        text=item["text"], source=item["source"], impact=item.get("impact", ""),
                        evidence_status=EvidenceStatus(item.get("evidence_status", "UNVERIFIED")),
                    )
                    for item in body.get("counter_evidence", ())
                ),
                invalidation_conditions=tuple(
                    InvalidationCondition(
                        description=item["description"], threshold=item.get("threshold"),
                        deadline=item.get("deadline"),
                    )
                    for item in body.get("invalidation_conditions", ())
                ),
                risk_factors=tuple(
                    RiskFactor(
                        name=item["name"], severity=ChallengeSeverity(item["severity"]),
                        description=item["description"], mitigation=item.get("mitigation"),
                    )
                    for item in body.get("risk_factors", ())
                ),
                confidence=body.get("confidence"),
            )
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})
            return
        store = self._board_store()
        try:
            store.add_opinion(opinion)
        finally:
            store.close()
        self._send_json(201, {"opinion_id": opinion.opinion_id})

    def _read_json_body_strict(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > 1_000_000:
            raise ValueError("corps JSON absent ou trop grand")
        raw = self.rfile.read(length)
        parsed = parse_strict_json(raw.decode("utf-8"))
        if not isinstance(parsed, dict):
            raise ValueError("objet JSON attendu")
        return parsed

    def _handle_aggregate(self) -> None:
        try:
            body = self._read_json_body_strict()
            delib_id = body["deliberation_id"]
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})
            return
        store = self._board_store()
        try:
            opinions = store.list_opinions(delib_id)
            if not opinions:
                self._send_json(404, {"error": "deliberation inconnue"})
                return
            challenges = store.list_challenges(delib_id)
            synthesis = aggregate_deliberation(delib_id, opinions, challenges)
            store.save_synthesis(synthesis, opinions[0].created_at if opinions else "")
        finally:
            store.close()
        self._send_json(200, {
            "synthesis_id": synthesis.synthesis_id,
            "status": synthesis.status.value,
        })
    def _delib_id_from_path(self, path: str, suffix: str) -> str | None:
        base = path[:-len(suffix)] if path.endswith(suffix) else path
        parts = base.split("/")
        if len(parts) >= 4 and parts[3]:
            return parts[3]
        return None

    def _handle_blind_view(self, path: str) -> None:
        # /api/deliberations/<id>/for-analyst/<analyst_id>
        parts = path.split("/")
        if len(parts) != 6 or parts[4] != "for-analyst":
            self._send_json(404, {"error": "route inconnue"})
            return
        delib_id, analyst_id = parts[3], parts[5]
        store = self._board_store()
        try:
            status = store.get_deliberation_status(delib_id)
            if status is None:
                self._send_json(404, {"error": "deliberation inconnue"})
                return
            all_opinions = store.list_opinions(delib_id)
            visible = visible_opinions_for(analyst_id, status, all_opinions)
            self._send_json(200, {
                "deliberation_id": delib_id,
                "phase": status,
                "blind": status in ("OPEN", "COLLECTING"),
                "analyst_id": analyst_id,
                "visible_count": len(visible),
                "opinions": [o.to_dict() for o in visible],
            })
        finally:
            store.close()

    def _handle_close_deliberation(self, path: str) -> None:
        ok, _role, _mode = self._require_node_auth(Action.CLOSE_DELIBERATION, Zone.ANALYTIC)
        if not ok:
            return
        delib_id = self._delib_id_from_path(path, "/close")
        if not delib_id:
            self._send_json(400, {"error": "deliberation_id manquant"})
            return
        store = self._board_store()
        try:
            ok = store.update_deliberation_status(delib_id, "CLOSED")
            if not ok:
                self._send_json(404, {"error": "deliberation inconnue"})
                return
            self._send_json(200, {"deliberation_id": delib_id, "status": "CLOSED"})
        finally:
            store.close()

    def _handle_synthesize(self, path: str) -> None:
        ok, _role, _mode = self._require_node_auth(Action.SYNTHESIZE, Zone.ANALYTIC)
        if not ok:
            return
        delib_id = self._delib_id_from_path(path, "/synthesize")
        if not delib_id:
            self._send_json(400, {"error": "deliberation_id manquant"})
            return
        store = self._board_store()
        try:
            opinions = store.list_opinions(delib_id)
            if not opinions:
                self._send_json(404, {"error": "deliberation inconnue"})
                return
            challenges = store.list_challenges(delib_id)
            synthesis = build_synthesis(delib_id, opinions, challenges)
            store.update_deliberation_status(delib_id, "AGGREGATED")
            store.save_synthesis(synthesis, opinions[0].created_at)
            self._send_json(200, {
                "synthesis_id": synthesis.synthesis_id,
                "status": synthesis.status.value,
                "distribution": synthesis.distribution,
                "disagreement": {
                    "total": synthesis.disagreement.total,
                    "sample_size": synthesis.disagreement.sample_size,
                    "insufficient_count": synthesis.disagreement.insufficient_count,
                },
                "convergent_evidence": list(synthesis.convergent_evidence),
                "divergent_evidence": list(synthesis.divergent_evidence),
                "uncertainties": list(synthesis.uncertainties),
                "open_challenges": list(synthesis.open_challenges),
                "fact_check_summary": synthesis.fact_check_summary,
                "risk_review_summary": synthesis.risk_review_summary,
                "invalidation_conditions": list(synthesis.invalidation_conditions),
                "calibration_note": synthesis.calibration_note,
                "dissent_record": list(synthesis.dissent_record),
                "not_concluded": list(synthesis.not_concluded),
                "source_opinion_ids": list(synthesis.source_opinion_ids),
            })
        finally:
            store.close()
    # --- DEV-025 governance endpoints ---
    def _go_store(self) -> GoStore:
        return GoStore(self.app.db_path.parent / "go.db")

    def _handle_list_go(self) -> None:
        store = self._go_store()
        try:
            rows = store._conn.execute(
                "SELECT go_id, manifest_hash, repo, branch, parent_commit, "
                "action, scope, approver, created_at, expires_at, nonce, consumed_at "
                "FROM go_approvals ORDER BY created_at DESC LIMIT 200"
            ).fetchall()
            self._send_json(200, {"items": [
                {
                    "go_id": r[0], "manifest_hash": r[1], "repo": r[2],
                    "branch": r[3], "parent_commit": r[4], "action": r[5],
                    "scope": r[6], "approver": r[7], "created_at": r[8],
                    "expires_at": r[9], "nonce": r[10], "consumed_at": r[11],
                }
                for r in rows
            ]})
        finally:
            store.close()

    def _handle_get_go(self, path: str) -> None:
        parts = path.split("/")
        if len(parts) < 4 or not parts[3]:
            self._send_json(404, {"error": "go_id manquant"})
            return
        go_id = parts[3]
        store = self._go_store()
        try:
            approval = store.get(go_id)
            if approval is None:
                self._send_json(404, {"error": "GO introuvable"})
                return
            self._send_json(200, {
                "go_id": approval.go_id,
                "manifest_hash": approval.manifest_hash,
                "repo": approval.repo,
                "branch": approval.branch,
                "parent_commit": approval.parent_commit,
                "files": list(approval.files),
                "action": approval.action,
                "scope": approval.scope,
                "approver": approval.approver,
                "created_at": approval.created_at,
                "expires_at": approval.expires_at,
                "nonce": approval.nonce,
                "justification": approval.justification,
                "consumed_at": approval.consumed_at,
            })
        finally:
            store.close()

    def _handle_create_go(self) -> None:
        ok, _role, _mode = self._require_node_auth(Action.CREATE_GO, Zone.CANONICAL)
        if not ok:
            return
        import time as _time
        try:
            body = self._read_json_body_strict()
            manifest = body["manifest"]
            approver = body["approver"]
            expires_at = body["expires_at"]
            nonce = body["nonce"]
            justification = body.get("justification", "GO humain")
            go_id = body.get("go_id") or f"go-{nonce}"
        except KeyError as exc:
            self._send_json(400, {"error": f"champ manquant: {exc}"})
            return
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})
            return

        manifest_hash = "sha256:" + sha256_hex(canonical_json(manifest))
        created_at = _time.strftime("%Y-%m-%dT%H:%M:%SZ", _time.gmtime())

        try:
            approval = GoApproval(
                go_id=go_id,
                manifest_hash=manifest_hash,
                repo=manifest["repo"],
                branch=manifest["branch"],
                parent_commit=manifest["parent_commit"],
                files=tuple(manifest["files"]),
                action=manifest["action"],
                scope=manifest["scope"],
                approver=approver,
                created_at=created_at,
                expires_at=expires_at,
                nonce=nonce,
                justification=justification,
            )
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})
            return

        store = self._go_store()
        try:
            store.create(approval)
        except Exception as exc:
            self._send_json(409, {"error": str(exc)})
            return
        finally:
            store.close()

        self._send_json(201, {
            "go_id": go_id,
            "manifest_hash": manifest_hash,
            "nonce": nonce,
        })

    def _handle_orchestrator_execute(self) -> None:
        try:
            body = self._read_json_body_strict()
            op_id = body["operation_id"]
            args = body.get("args", {})
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})
            return

        _ok_auth, _role_auth, _mode_auth = self._require_node_auth(
            Action.EXECUTE_ALLOWLISTED, Zone.CANONICAL,
        )
        if not _ok_auth:
            return
        ok, reason = validate_args(op_id, args)
        if not ok:
            self._send_json(400, {"error": reason, "code": "ALLOWLIST_REJECTED"})
            return

        OPS_REQUIRING_GO = {
            "merge_staging_to_canonical",
            "deploy_pilot",
            "rollback_deploy",
        }
        go_consumed_nonce = None

        if op_id in OPS_REQUIRING_GO:
            go_id = args.get("go_id")
            manifest_body = body.get("manifest")
            if not go_id or not manifest_body:
                self._send_json(400, {
                    "error": "go_id (args) et manifest (body) requis",
                    "code": "GO_MISSING",
                })
                return
            manifest_hash = "sha256:" + sha256_hex(canonical_json(manifest_body))
            try:
                mc = ManifestCheck(
                    manifest_hash=manifest_hash,
                    repo=manifest_body["repo"],
                    branch=manifest_body["branch"],
                    parent_commit=manifest_body["parent_commit"],
                    files=tuple(manifest_body["files"]),
                    action=manifest_body["action"],
                    scope=manifest_body["scope"],
                )
            except Exception as exc:
                self._send_json(400, {"error": f"manifest invalide: {exc}"})
                return
            store = self._go_store()
            try:
                approval = store.get(go_id)
                if approval is None:
                    self._send_json(403, {"error": "NOT_FOUND", "code": "GO_REJECTED"})
                    return
                ok, reason = store.consume(approval.nonce, mc)
            finally:
                store.close()
            if not ok:
                self._send_json(403, {"error": reason, "code": "GO_REJECTED"})
                return
            go_consumed_nonce = approval.nonce

        if op_id == "echo_analysis":
            self._send_json(200, {
                "operation_id": op_id,
                "status": "EXECUTED",
                "result": args.get("payload", {}),
                "go_consumed_nonce": go_consumed_nonce,
            })
            return

        if op_id in ("merge_staging_to_canonical", "deploy_pilot", "rollback_deploy"):
            sandbox = Sandbox(self.app.db_path.parent / "sandbox")
            audit = AuditJournal(self.app.db_path.parent / "audit.db")
            try:
                if op_id == "merge_staging_to_canonical":
                    result = op_merge_staging_to_canonical(
                        args, sandbox, audit,
                        role=_role_auth, go_id=args.get("go_id"),
                    )
                elif op_id == "deploy_pilot":
                    result = op_deploy_pilot(
                        args, sandbox, audit,
                        role=_role_auth, go_id=args.get("go_id"),
                    )
                else:
                    result = op_rollback_deploy(
                        args, sandbox, audit,
                        role=_role_auth, go_id=args.get("go_id"),
                    )
            finally:
                audit.close()
            if result.ok:
                self._send_json(200, {
                    "operation_id": op_id,
                    "status": result.status,
                    "detail": result.detail,
                    "go_consumed_nonce": go_consumed_nonce,
                })
            else:
                self._send_json(400, {
                    "operation_id": op_id,
                    "status": "REJECTED",
                    "error": result.error,
                    "go_consumed_nonce": go_consumed_nonce,
                })
            return

        self._send_json(202, {
            "operation_id": op_id,
            "status": "ACCEPTED",
            "note": "side effects non executes (hors perimetre DEV-025)",
            "go_consumed_nonce": go_consumed_nonce,
        })
    def _handle_board_seed(self) -> None:
        """Cree une deliberation 'demo-board' avec 3 opinions convergentes."""
        try:
            body = self._read_json_body_strict()
        except Exception:
            body = {}
        delib_id = body.get("deliberation_id") or "demo-board"
        store = self._board_store()
        try:
            store.update_deliberation_status(delib_id, "COLLECTING") if store.get_deliberation_status(delib_id) else None
            from aladdino.domain.board import (
                Conviction, Forecast, ForecastIssue, Opinion, Stance,
            )
            created = []
            specs = [
                ("a1", Stance.LONG, 0.70),
                ("a2", Stance.LONG, 0.72),
                ("a3", Stance.LONG, 0.68),
            ]
            for aid, stance, yes_p in specs:
                op = Opinion(
                    opinion_id=f"op-{delib_id}-{aid}",
                    schema_version="1.0.0",
                    deliberation_id=delib_id,
                    analyst_id=aid,
                    analyst_role="ANALYST",
                    subject="demo-market",
                    stance=stance,
                    conviction=Conviction.MEDIUM,
                    thesis=f"demo thesis {aid}",
                    forecast=Forecast(
                        issues=(
                            ForecastIssue("YES", yes_p),
                            ForecastIssue("NO", round(1.0 - yes_p, 6)),
                        ),
                        horizon="7d",
                        resolution_date="2027-01-01T00:00:00Z",
                    ),
                    confidence=0.6,
                )
                store.add_opinion(op)
                created.append(op.opinion_id)
            self._send_json(200, {
                "deliberation_id": delib_id,
                "opinions_created": created,
                "note": "phase = COLLECTING (aveugle)",
            })
        finally:
            store.close()
    # --- DEV-030 node identity endpoints ---
    def _node_store(self) -> NodeRegistryStore:
        return NodeRegistryStore(self.app.db_path.parent / "nodes.db")

    def _handle_register_node(self) -> None:
        try:
            body = self._read_json_body_strict()
            node_id = body["node_id"]
            roles = tuple(body["roles"])
            instance_id = body.get("instance_id")
            expires_at = body.get("expires_at")
        except KeyError as exc:
            self._send_json(400, {"error": f"champ manquant: {exc}"})
            return
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})
            return
        store = self._node_store()
        try:
            try:
                record, secret = store.register(
                    node_id=node_id, roles=roles,
                    instance_id=instance_id, expires_at=expires_at,
                )
            except NodeRegistryError as exc:
                self._send_json(409, {"error": str(exc)})
                return
        finally:
            store.close()
        self._send_json(201, {
            "node_id": record.node_id,
            "roles": list(record.roles),
            "instance_id": record.instance_id,
            "created_at": record.created_at,
            "expires_at": record.expires_at,
            "token": secret,
            "note": "token affiche UNE seule fois",
        })

    def _handle_list_nodes(self) -> None:
        store = self._node_store()
        try:
            nodes = store.list_nodes()
            self._send_json(200, {"items": [
                {
                    "node_id": n.node_id,
                    "instance_id": n.instance_id,
                    "roles": list(n.roles),
                    "created_at": n.created_at,
                    "expires_at": n.expires_at,
                    "revoked_at": n.revoked_at,
                    "revoked_reason": n.revoked_reason,
                }
                for n in nodes
            ]})
        finally:
            store.close()

    def _handle_get_node(self, path: str) -> None:
        parts = path.split("/")
        if len(parts) < 4 or not parts[3]:
            self._send_json(404, {"error": "node_id manquant"})
            return
        node_id = parts[3]
        store = self._node_store()
        try:
            n = store.get(node_id)
            if n is None:
                self._send_json(404, {"error": "noeud introuvable"})
                return
            self._send_json(200, {
                "node_id": n.node_id,
                "instance_id": n.instance_id,
                "roles": list(n.roles),
                "created_at": n.created_at,
                "expires_at": n.expires_at,
                "revoked_at": n.revoked_at,
                "revoked_reason": n.revoked_reason,
            })
        finally:
            store.close()

    def _handle_revoke_node(self, path: str) -> None:
        parts = path.split("/")
        if len(parts) < 5 or parts[4] != "revoke":
            self._send_json(404, {"error": "route inconnue"})
            return
        node_id = parts[3]
        try:
            body = self._read_json_body_strict()
            reason = body["reason"]
        except KeyError:
            self._send_json(400, {"error": "reason requis"})
            return
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})
            return
        store = self._node_store()
        try:
            try:
                ok = store.revoke(node_id, reason)
            except NodeRegistryError as exc:
                self._send_json(400, {"error": str(exc)})
                return
            if not ok:
                self._send_json(404, {"error": "noeud introuvable ou deja revoque"})
                return
            self._send_json(200, {"node_id": node_id, "revoked": True})
        finally:
            store.close()

    def _handle_verify_token(self) -> None:
        try:
            body = self._read_json_body_strict()
            token = body["token"]
            action = Action(body["action"])
            zone = Zone(body["zone"])
            required_role = body.get("required_role")
        except KeyError as exc:
            self._send_json(400, {"error": f"champ manquant: {exc}"})
            return
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})
            return
        store = self._node_store()
        try:
            decision = verify_request(
                store, token, action=action, zone=zone,
                required_role=required_role,
            )
        finally:
            store.close()
        self._send_json(200 if decision.ok else 403, decision.to_dict())
    # --- DEV-031 node auth middleware ---
    def _require_node_auth(self, action: Action, zone: Zone) -> tuple[bool, str | None, str]:
        """Retourne (authorized, role, mode).

        mode = "LEGACY" si aucun noeud n'est enregistre (compat tests),
        mode = "OK" si le token X-Node-Token est valide,
        sinon envoie 401/403 et retourne (False, None, raison).
        """
        store = self._node_store()
        try:
            if store.count() == 0:
                return True, None, "LEGACY"
            token = self.headers.get("X-Node-Token")
            if not token:
                self._send_json(401, {"error": "X-Node-Token requis", "code": "AUTH_REQUIRED"})
                return False, None, "MISSING"
            decision = verify_request(store, token, action=action, zone=zone)
        finally:
            store.close()
        if not decision.ok:
            self._send_json(403, {
                "error": decision.reason, "code": "AUTH_REJECTED",
            })
            return False, None, decision.reason
        return True, decision.role, "OK"
    def _handle_get_kill_switch(self) -> None:
        ok, _role, _mode = self._require_node_auth(Action.READ_AUDIT, Zone.AUDIT_LOG)
        if not ok:
            return
        switch = self.app.engine.kill_switch
        self._send_json(200, {
            "active_stops": [state.to_dict() for state in switch.active_stops()],
            "journal": switch.journal(limit=100),
        })

    def _handle_kill_switch_transition(self, action: str) -> None:
        ok, _role, _mode = self._require_node_auth(Action.MANAGE_KILL_SWITCH, Zone.CANONICAL)
        if not ok:
            return
        try:
            body = self._read_json_body_strict()
            if body.get("confirm") is not True:
                raise ValueError("Confirmation humaine explicite requise (confirm=true)")
            if body.get("actor") != "HUMAIN":
                raise ValueError("actor doit être HUMAIN")
            scope = StopScope(body["scope"])
            target = body.get("target")
            reason = body["reason"]
            if not isinstance(reason, str) or not reason.strip() or len(reason) > 500:
                raise ValueError("reason doit contenir 1 à 500 caractères")
            if target is not None and (not isinstance(target, str) or len(target) > 128):
                raise ValueError("target invalide")
            transition = self.app.engine.kill_switch.engage if action == "engage" else self.app.engine.kill_switch.release
            state = transition(scope, target=target, actor="HUMAIN", reason=reason)
        except (KeyError, ValueError, KillSwitchError) as exc:
            self._send_json(400, {"error": str(exc), "code": "KILL_SWITCH_INVALID"})
            return
        self.app.store.record_audit(
            "KILL_SWITCH_" + action.upper(),
            "HUMAIN",
            {"scope": scope.value, "target": target, "reason": reason},
            target_id=target or scope.value,
        )
        self._send_json(200, {"state": state.to_dict()})

    def _handle_list_role_retries(self) -> None:
        try:
            items = self.app.store.list_role_retries(limit=100)
        except ValueError as exc:
            self._send_json(400, {"error": str(exc)})
            return
        self._send_json(200, {"items": items, "count": len(items)})

    def _handle_process_role_retries(self) -> None:
        ok, _role, _mode = self._require_node_auth(
            Action.EXECUTE_ALLOWLISTED, Zone.CANONICAL,
        )
        if not ok:
            return
        try:
            body = self._read_json_body_strict()
            if body.get("confirm") is not True:
                raise ValueError("Confirmation explicite requise (confirm=true)")
            limit = int(body.get("limit", 10))
            if not 1 <= limit <= 25:
                raise ValueError("limit doit être compris entre 1 et 25")
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})
            return
        result = self.app.engine.process_role_retries(limit=limit)
        self._send_json(200, result)

    def _handle_list_audit(self) -> None:
        try:
            query = parse_qs(
                urlsplit(self.path).query, keep_blank_values=False, max_num_fields=8
            )
        except ValueError:
            self._send_json(400, {"error": "Paramètres de recherche invalides"})
            return
        if len(query) > 8 or any(len(values) != 1 for values in query.values()):
            self._send_json(400, {"error": "Paramètres de recherche invalides"})
            return

        def bounded_text(name: str) -> str | None:
            value = (query.get(name) or [None])[0]
            if value is None:
                return None
            value = value.strip()
            if not value or len(value) > 128:
                raise ValueError(f"{name} invalide")
            return value

        try:
            limit_raw = (query.get("limit") or ["50"])[0]
            offset_raw = (query.get("offset") or ["0"])[0]
            limit = int(limit_raw)
            offset = int(offset_raw)
            if not 1 <= limit <= 100:
                raise ValueError("limit doit être compris entre 1 et 100")
            if not 0 <= offset <= 10000:
                raise ValueError("offset doit être compris entre 0 et 10000")
            filters = {
                "operation_id": bounded_text("operation_id"),
                "outcome": bounded_text("outcome"),
                "role": bounded_text("role"),
                "target": bounded_text("target"),
                "since": bounded_text("since"),
                "until": bounded_text("until"),
            }
            for name in ("since", "until"):
                value = filters[name]
                if value:
                    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
                    if parsed.tzinfo is None:
                        raise ValueError(f"{name} doit inclure un fuseau horaire")
                    filters[name] = parsed.astimezone(timezone.utc).isoformat()
            if filters["since"] and filters["until"] and filters["since"] > filters["until"]:
                raise ValueError("since doit précéder until")
        except (ValueError, TypeError):
            self._send_json(400, {"error": "Paramètres d'audit invalides"})
            return

        audit = AuditJournal(self.app.db_path.parent / "audit.db")
        try:
            total = audit.count(**filters)
            events = audit.list(limit=limit, offset=offset, **filters)
            for event in events:
                event["detail"] = _redact_audit_detail(event.get("detail"))
            self._send_json(200, {
                "items": events,
                "total": total,
                "limit": limit,
                "offset": offset,
                "has_more": offset + len(events) < total,
            })
        finally:
            audit.close()
    def do_GET(self) -> None:
        if not self._check_host():
            return
        path = urlsplit(self.path).path

        if path == "/api/health":
            self._send_json(200, {"status": "ok"})
        elif path == "/api/dashboard":
            self._send_json(200, self.app.dashboard_snapshot())
        elif path == "/api/agents":
            self._send_json(200, {"agents": self.app.store.list_agents()})
        elif path == "/api/tasks":
            self._send_json(200, {"tasks": self.app.store.list_tasks()})
        elif path == "/api/executions":
            from urllib.parse import parse_qs
            qs = parse_qs(urlsplit(self.path).query)
            task_id = (qs.get("task_id") or [None])[0]
            agent_id = (qs.get("agent_id") or [None])[0]
            limit_raw = (qs.get("limit") or [None])[0]
            limit: int | None = None
            if limit_raw is not None:
                try:
                    limit = max(1, min(int(limit_raw), 500))
                except ValueError:
                    self._send_json(400, {"error": "limit invalide"})
                    return
            rows = self.app.store.list_executions(
                task_id=task_id, agent_id=agent_id, limit=limit
            )
            self._send_json(200, {"executions": rows})
        elif path == "/api/messages":
            self._send_json(
                200,
                {
                    "messages": self.app.store.list_messages(),
                    "audit_events": self.app.store.list_audit_events(limit=100),
                },
            )
        elif path == "/api/models":
            self._send_json(
                200,
                {
                    "configs": self.app.registry.list_configs(),
                    "capabilities": self.app.registry.probe_all(),
                },
            )
        elif path == "/api/errors":
            self._send_json(200, {"errors": self.app.errors_snapshot()})
        elif path == "/api/approvals":
            self._send_json(200, {"approvals": self.app.store.list_approvals()})
        elif path == "/api/deliberations" and self.command == "GET":
            self._handle_list_deliberations()
            return
        elif path.startswith("/api/deliberations/") and path.endswith("") and "/for-analyst/" in path and self.command == "GET":
            self._handle_blind_view(path)
            return
        elif path.startswith("/api/deliberations/") and path.endswith("/reproduce") and self.command == "GET":
            self._handle_reproduce_deliberation(path)
            return
        elif path.startswith("/api/deliberations/") and self.command == "GET":
            self._handle_get_deliberation(path)
            return
        elif path == "/api/kill-switch" and self.command == "GET":
            self._handle_get_kill_switch()
            return
        elif path == "/api/role-retries" and self.command == "GET":
            self._handle_list_role_retries()
            return
        elif path == "/api/audit" and self.command == "GET":
            self._handle_list_audit()
            return
        elif path == "/api/nodes" and self.command == "GET":
            self._handle_list_nodes()
            return
        elif path.startswith("/api/nodes/") and self.command == "GET":
            self._handle_get_node(path)
            return
        elif path == "/api/go" and self.command == "GET":
            self._handle_list_go()
            return
        elif path.startswith("/api/go/") and self.command == "GET":
            self._handle_get_go(path)
            return
        elif not path.startswith("/api/"):
            self._serve_static(path)
        else:
            self._send_json(404, {"error": "Endpoint inconnu"})

    def do_POST(self) -> None:
        if not self._check_host():
            return
        if not self._check_origin():
            return
        path = urlsplit(self.path).path

        if path == "/api/demo/seed":
            self._send_json(200, self.app.seed_demo_data())
            return

        if path == "/api/demo/board/seed":
            self._handle_board_seed()
            return
        if path == "/api/nodes":
            self._handle_register_node()
            return
        if path == "/api/nodes/verify":
            self._handle_verify_token()
            return
        if path.startswith("/api/nodes/") and path.endswith("/revoke"):
            self._handle_revoke_node(path)
            return
        if path == "/api/go":
            self._handle_create_go()
            return
        if path == "/api/kill-switch/engage":
            self._handle_kill_switch_transition("engage")
            return
        if path == "/api/kill-switch/release":
            self._handle_kill_switch_transition("release")
            return
        if path == "/api/role-retries/process":
            self._handle_process_role_retries()
            return
        if path == "/api/orchestrator/execute":
            self._handle_orchestrator_execute()
            return
        if path == "/api/opinions":
            self._handle_create_opinion()
            return
        if path.startswith("/api/deliberations/") and path.endswith("/fact-checks"):
            self._handle_create_fact_check(path)
            return
        if path.startswith("/api/deliberations/") and path.endswith("/risk-reviews"):
            self._handle_create_risk_review(path)
            return
        if path.startswith("/api/deliberations/") and path.endswith("/close"):
            self._handle_close_deliberation(path)
            return
        if path.startswith("/api/deliberations/") and path.endswith("/synthesize"):
            self._handle_synthesize(path)
            return
        if path == "/api/deliberations/aggregate":
            self._handle_aggregate()
            return

        body = self._read_json_body()
        if body is None:
            return

        try:
            if path == "/api/tasks":
                forbidden = [k for k in ("assigned_agent_id", "agent_id", "producer_agent_id") if k in body]
                if forbidden:
                    self._send_json(400, {
                        "error": (
                            "Champs d'identité d'agent refusés côté client ("
                            + ", ".join(forbidden)
                            + ") : le routage est décidé côté serveur."
                        ),
                        "code": "AGENT_ID_REJECTED",
                    })
                    return
                deps = tuple(body.get("depends_on") or ())
                caps = tuple(body.get("required_capabilities") or ())
                pref_role = AgentRole(body["preferred_role"]) if body.get("preferred_role") else None
                op_id = str(body.get("operation_id") or "echo_analysis")
                server_required_approval = op_id not in ("echo_analysis",)
                client_requested_approval = body.get("requires_human_approval") is True
                requires_approval = server_required_approval or client_requested_approval
                created = self.app.coordinator.create_task(
                    title=str(body["title"]),
                    description=str(body.get("description") or ""),
                    operation_id=op_id,
                    priority=int(body.get("priority", 50)),
                    required_capabilities=caps,
                    preferred_role=pref_role,
                    depends_on=deps,
                    payload=self.app._prepare_task_payload(op_id, body.get("payload") or {}),
                    requires_human_approval=requires_approval,
                    is_demo=bool(body.get("is_demo", False)),
                )
                self._send_json(201, {"task": created, "stage": "PROPOSITION"})
                return

            if path.startswith("/api/tasks/") and path.endswith("/run"):
                task_id = path.split("/")[3]
                res = self.app.engine.execute_task(task_id)
                self._send_json(200, {"task": res, "stage": "EXECUTION"})
                return

            if path.startswith("/api/agents/") and path.endswith("/status"):
                agent_id = path.split("/")[3]
                status = AgentStatus(str(body["status"]))
                updated = self.app.coordinator.set_agent_status(
                    agent_id, status, body.get("error_detail")
                )
                self._send_json(200, {"agent": updated})
                return

            if path == "/api/models":
                resolve_secret_from_env(body, required=False)
                endpoint = body.get("endpoint")
                if endpoint:
                    provider = str(body.get("provider", ""))
                    allow_loopback = provider in ("ollama", "deepseek_harness")
                    ok, reason = validate_endpoint(
                        str(endpoint), allow_loopback=allow_loopback, resolve_dns=False
                    )
                    if not ok:
                        self._send_json(400, {"error": f"Endpoint refusé: {reason}"})
                        return
                self.app.registry.register_model_config(body)
                self.app.store.upsert_model_config(body)
                self.app.store.record_audit(
                    "MODEL_CONFIG_UPDATED",
                    "UI_USER",
                    {"model_id": body["id"], "provider": body["provider"], "enabled": body.get("enabled", True)},
                    target_id=str(body["id"]),
                )
                self._send_json(200, {"config": body})
                return

            if path.startswith("/api/approvals/") and path.endswith("/decide"):
                approval_id = path.split("/")[3]
                if body.get("confirm") is not True:
                    self._send_json(
                        400,
                        {"error": "Confirmation humaine explicite requise (confirm=true)"},
                    )
                    return
                approved_raw = body.get("approved")
                if not isinstance(approved_raw, bool):
                    self._send_json(
                        400,
                        {"error": "approved doit être un booléen JSON (true/false), pas une chaîne ni un nombre"},
                    )
                    return
                enforced = os.environ.get("ALADDINO_HUMAN_TOKEN")
                if enforced:
                    got = (self.headers.get("X-Human-Token") or "").strip()
                    if got != enforced:
                        self._send_json(
                            403,
                            {
                                "error": (
                                    "X-Human-Token requis ou incorrect "
                                    "(ALADDINO_HUMAN_TOKEN est actif)."
                                )
                            },
                        )
                        return
                    decided_by_value = (
                        os.environ.get("ALADDINO_HUMAN_NAME") or "HUMAIN_VERIFIED"
                    ).strip() or "HUMAIN_VERIFIED"
                    notice = (
                        "Identité vérifiée via X-Human-Token "
                        "(ALADDINO_HUMAN_TOKEN actif) — decided_by dérivé du serveur."
                    )
                else:
                    decided_by_value = str(body.get("decided_by") or "HUMAIN")
                    notice = (
                        "decided_by n'est pas authentifié — c'est une déclaration client, "
                        "pas une identité vérifiée. Activez ALADDINO_HUMAN_TOKEN pour "
                        "imposer une identité serveur."
                    )
                updated = self.app.coordinator.decide_approval(
                    approval_id,
                    approved=approved_raw,
                    decided_by=decided_by_value,
                    note=str(body.get("note") or ""),
                )
                self._send_json(
                    200,
                    {
                        "approval": updated,
                        "stage": "VALIDATION",
                        "notice": notice,
                        "identity_verified": bool(enforced),
                    },
                )
                return

            self._send_json(404, {"error": "Endpoint POST inconnu"})
        except (KeyError, ValueError) as exc:
            self._send_json(400, {"error": str(exc)})
        except NoEligibleAgentError as exc:
            self._send_json(409, {"error": str(exc), "code": "ROLE_UNAVAILABLE"})
        except (PermissionError, AdapterSecurityError) as exc:
            self._send_json(403, {"error": str(exc)})
        except Exception as exc:
            self._send_json(409, {"error": str(exc)})


def create_http_server(
    app: AladdinoControlApp, host: str = "127.0.0.1", port: int = 8090
) -> ThreadingHTTPServer:
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError("Le serveur UI ALADDINO 2.0 doit écouter uniquement en loopback local.")
    handler = partial(ControlApiHandler, app=app)
    return ThreadingHTTPServer((host, port), handler)


def main() -> None:
    parser = argparse.ArgumentParser(description="ALADDINO 2.0 Local Control Console")
    parser.add_argument("--port", type=int, default=8090)
    parser.add_argument("--db", default="data/aladdino.db")
    parser.add_argument("--config", default="config/aladdino.example.json")
    args = parser.parse_args()

    app = AladdinoControlApp(args.db, config_path=args.config)
    server = create_http_server(app, host="127.0.0.1", port=args.port)
    print(f"ALADDINO 2.0 UI disponible sur http://127.0.0.1:{server.server_port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        app.close()


if __name__ == "__main__":
    main()
