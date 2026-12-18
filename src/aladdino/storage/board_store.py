"""DEV-019 — Stockage SQLite des deliberations et opinions."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Optional

from aladdino.domain.board import (
    Challenge,
    DisagreementBreakdown,
    Opinion,
    Synthesis,
)


_SCHEMA = """
CREATE TABLE IF NOT EXISTS deliberations (
    deliberation_id TEXT PRIMARY KEY,
    subject TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS opinions (
    opinion_id TEXT PRIMARY KEY,
    deliberation_id TEXT NOT NULL,
    analyst_id TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (deliberation_id) REFERENCES deliberations(deliberation_id)
);
CREATE TABLE IF NOT EXISTS challenges (
    challenge_id TEXT PRIMARY KEY,
    opinion_id TEXT NOT NULL,
    deliberation_id TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS syntheses (
    synthesis_id TEXT PRIMARY KEY,
    deliberation_id TEXT NOT NULL,
    status TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


class BoardStore:
    def __init__(self, db_path: str | Path) -> None:
        self._path = Path(db_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self._path), check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def get_deliberation_status(self, deliberation_id: str) -> str | None:
        row = self._conn.execute(
            "SELECT status FROM deliberations WHERE deliberation_id = ?",
            (deliberation_id,),
        ).fetchone()
        return row[0] if row else None

    def update_deliberation_status(self, deliberation_id: str, status: str) -> bool:
        cur = self._conn.execute(
            "UPDATE deliberations SET status = ? WHERE deliberation_id = ?",
            (status, deliberation_id),
        )
        self._conn.commit()
        return cur.rowcount > 0

    def close(self) -> None:
        self._conn.close()

    def ensure_deliberation(self, deliberation_id: str, subject: str, created_at: str) -> None:
        self._conn.execute(
            "INSERT OR IGNORE INTO deliberations (deliberation_id, subject, status, created_at) "
            "VALUES (?, ?, 'OPEN', ?)",
            (deliberation_id, subject, created_at),
        )
        self._conn.commit()

    def add_opinion(self, opinion: Opinion) -> None:
        self.ensure_deliberation(
            opinion.deliberation_id, opinion.subject, opinion.created_at
        )
        self._conn.execute(
            "INSERT OR REPLACE INTO opinions "
            "(opinion_id, deliberation_id, analyst_id, payload_json, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                opinion.opinion_id,
                opinion.deliberation_id,
                opinion.analyst_id,
                json.dumps(opinion.to_dict(), ensure_ascii=False, sort_keys=True),
                opinion.created_at,
            ),
        )
        self._conn.commit()

    def list_opinions(self, deliberation_id: str) -> list[Opinion]:
        rows = self._conn.execute(
            "SELECT payload_json FROM opinions WHERE deliberation_id = ? "
            "ORDER BY created_at ASC, opinion_id ASC",
            (deliberation_id,),
        ).fetchall()
        return [_opinion_from_dict(json.loads(r[0])) for r in rows]

    def add_challenge(
        self, challenge: Challenge, deliberation_id: str, created_at: str
    ) -> None:
        self._conn.execute(
            "INSERT OR REPLACE INTO challenges "
            "(challenge_id, opinion_id, deliberation_id, payload_json, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                challenge.challenge_id,
                challenge.opinion_id,
                deliberation_id,
                json.dumps(
                    {
                        "challenge_id": challenge.challenge_id,
                        "opinion_id": challenge.opinion_id,
                        "attack_family": challenge.attack_family,
                        "severity": challenge.severity.value,
                        "justification": challenge.justification,
                        "evidence": list(challenge.evidence),
                        "status": challenge.status,
                        "reviewer": challenge.reviewer,
                        "resolution": challenge.resolution,
                    },
                    ensure_ascii=False,
                    sort_keys=True,
                ),
                created_at,
            ),
        )
        self._conn.commit()

    def list_challenges(self, deliberation_id: str) -> list[Challenge]:
        from aladdino.domain.board import ChallengeSeverity

        rows = self._conn.execute(
            "SELECT payload_json FROM challenges WHERE deliberation_id = ? "
            "ORDER BY created_at ASC",
            (deliberation_id,),
        ).fetchall()
        out: list[Challenge] = []
        for (payload_json,) in rows:
            d = json.loads(payload_json)
            out.append(
                Challenge(
                    challenge_id=d["challenge_id"],
                    opinion_id=d["opinion_id"],
                    attack_family=d["attack_family"],
                    severity=ChallengeSeverity(d["severity"]),
                    justification=d["justification"],
                    evidence=tuple(d.get("evidence", ())),
                    status=d.get("status", "OPEN"),
                    reviewer=d.get("reviewer"),
                    resolution=d.get("resolution"),
                )
            )
        return out

    def save_synthesis(self, synthesis: Synthesis, created_at: str) -> None:
        payload = {
            "synthesis_id": synthesis.synthesis_id,
            "deliberation_id": synthesis.deliberation_id,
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
            "source_opinion_ids": list(synthesis.source_opinion_ids),
            "not_concluded": list(synthesis.not_concluded),
        }
        self._conn.execute(
            "INSERT OR REPLACE INTO syntheses "
            "(synthesis_id, deliberation_id, status, payload_json, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                synthesis.synthesis_id,
                synthesis.deliberation_id,
                synthesis.status.value,
                json.dumps(payload, ensure_ascii=False, sort_keys=True),
                created_at,
            ),
        )
        self._conn.commit()

    def list_syntheses(self, deliberation_id: str) -> list[dict]:
        rows = self._conn.execute(
            "SELECT payload_json FROM syntheses WHERE deliberation_id = ? "
            "ORDER BY created_at ASC",
            (deliberation_id,),
        ).fetchall()
        return [json.loads(r[0]) for r in rows]


def _opinion_from_dict(d: dict) -> Opinion:
    from aladdino.domain.board import (
        Conviction,
        EvidenceStatus,
        Forecast,
        ForecastIssue,
        KeyClaim,
        CounterEvidence,
        InvalidationCondition,
        RiskFactor,
        ChallengeSeverity,
        Opinion,
        Stance,
    )

    forecast = None
    if d.get("forecast"):
        dist = d["forecast"]
        forecast = Forecast(
            issues=tuple(ForecastIssue(label, float(p)) for label, p in dist.items()),
            horizon="",
            resolution_date="",
        )
    claims = tuple(
        KeyClaim(
            claim_id=c["claim_id"],
            text=c["text"],
            source=c["source"],
            evidence_status=EvidenceStatus(c.get("evidence_status", "UNVERIFIED")),
        )
        for c in d.get("key_claims", ())
    )
    return Opinion(
        opinion_id=d["opinion_id"],
        schema_version=d["schema_version"],
        deliberation_id=d["deliberation_id"],
        analyst_id=d["analyst_id"],
        analyst_role=d["analyst_role"],
        subject=d["subject"],
        stance=Stance(d["stance"]),
        conviction=Conviction(d["conviction"]),
        thesis=d["thesis"],
        forecast=forecast,
        key_claims=claims,
        counter_evidence=tuple(
            CounterEvidence(
                text=item["text"], source=item["source"], impact=item.get("impact", ""),
                evidence_status=EvidenceStatus(item.get("evidence_status", "UNVERIFIED")),
            )
            for item in d.get("counter_evidence", ())
        ),
        invalidation_conditions=tuple(
            InvalidationCondition(
                description=item["description"], threshold=item.get("threshold"),
                deadline=item.get("deadline"),
            )
            for item in d.get("invalidation_conditions", ())
        ),
        risk_factors=tuple(
            RiskFactor(
                name=item["name"], severity=ChallengeSeverity(item["severity"]),
                description=item["description"], mitigation=item.get("mitigation"),
            )
            for item in d.get("risk_factors", ())
        ),
        confidence=d.get("confidence"),
        independence_attestation=d.get("independence_attestation", False),
        created_at=d["created_at"],
        expires_at=d.get("expires_at"),
        supersedes_opinion_id=d.get("supersedes_opinion_id"),
    )