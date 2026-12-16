"""Correlated structured message bus backed by SqliteStore."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Callable

from aladdino.domain.models import MessageRecord, MessageStatus, new_id, utc_now_iso
from aladdino.storage.sqlite_store import SqliteStore


class MessageDeliveryError(RuntimeError):
    """Raised when a message fails delivery or times out."""


MessageHandler = Callable[[MessageRecord], None]


class MessageBus:
    """Routes structured correlated messages with durable history and timeout handling."""

    def __init__(self, store: SqliteStore) -> None:
        self.store = store
        self._handlers: dict[str, MessageHandler] = {}

    def register_handler(self, recipient_id: str, handler: MessageHandler) -> None:
        self._handlers[recipient_id] = handler

    def send(
        self,
        *,
        sender_id: str,
        recipient_id: str,
        message_type: str,
        payload: dict[str, Any],
        correlation_id: str | None = None,
        task_id: str | None = None,
        timeout_seconds: int = 30,
    ) -> MessageRecord:
        now = datetime.now(timezone.utc)
        expires = (now + timedelta(seconds=timeout_seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")
        msg = MessageRecord(
            message_id=new_id("MSG"),
            correlation_id=correlation_id or new_id("CORR"),
            task_id=task_id,
            sender_id=sender_id,
            recipient_id=recipient_id,
            message_type=message_type,
            payload=payload,
            status=MessageStatus.SENT,
            timeout_seconds=timeout_seconds,
            created_at=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            expires_at=expires,
        )
        self.store.save_message(msg)

        handler = self._handlers.get(recipient_id)
        if handler is None:
            return msg

        try:
            handler(msg)
        except TimeoutError as exc:
            failed = MessageRecord(
                **{**msg.__dict__, "status": MessageStatus.TIMED_OUT, "error_detail": str(exc)}
            )
            self.store.save_message(failed)
            return failed
        except Exception as exc:
            failed = MessageRecord(
                **{**msg.__dict__, "status": MessageStatus.FAILED, "error_detail": str(exc)}
            )
            self.store.save_message(failed)
            return failed

        delivered = MessageRecord(**{**msg.__dict__, "status": MessageStatus.DELIVERED})
        self.store.save_message(delivered)
        return delivered

    def expire_timed_out_messages(self, now_iso: str | None = None) -> list[MessageRecord]:
        """Mark SENT messages past expires_at as TIMED_OUT."""
        cutoff = now_iso or utc_now_iso()
        expired: list[MessageRecord] = []
        for msg in self.store.list_messages():
            if msg.status == MessageStatus.SENT and msg.expires_at and msg.expires_at <= cutoff:
                updated = MessageRecord(
                    **{
                        **msg.__dict__,
                        "status": MessageStatus.TIMED_OUT,
                        "error_detail": f"Délai d'attente dépassé ({msg.timeout_seconds}s)",
                    }
                )
                self.store.save_message(updated)
                expired.append(updated)
        return expired
