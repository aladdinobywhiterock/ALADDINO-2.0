"""DEV-019 — Stockage SQLite des deliberations et opinions."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Optional

from aladdino.domain.board import (
    Challenge,
    FactCheck,
    RiskReview,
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
CREATE TABLE IF NOT EXISTS fact_checks (
    fact_check_id TEXT PRIMARY KEY,
    deliberation_id TEXT NOT NULL,
    claim_id TEXT NOT NULL,
    status TEXT NOT NULL,
    primary_source TEXT NOT NULL,
    accessed_at TEXT NOT NULL,
    evidence_ref TEXT NOT NULL,
    limits TEXT NOT NULL DEFAULT '',
    reviewer TEXT,
    confidence REAL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (deliberation_id) REFERENCES deliberations(deliberation_id)
);
CREATE INDEX IF NOT EXISTS idx_fact_checks_deliberation
    ON fact_checks(deliberation_id, accessed_at, fact_check_id);
CREATE TABLE IF NOT EXISTS risk_reviews (
    risk_review_id TEXT PRIMARY KEY,
    deliberation_id TEXT NOT NULL,
    opinion_id TEXT NOT NULL,
    severity TEXT NOT NULL,
    rule TEXT NOT NULL,
    proposed_action TEXT NOT NULL DEFAULT '',
    resolution TEXT,
    payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (deliberation_id) REFERENCES deliberations(deliberation_id)
);
CREATE INDEX IF NOT EXISTS idx_risk_reviews_deliberation
    ON risk_reviews(deliberation_id, created_at, risk_review_id);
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

    def add_fact_check(self, deliberation_id: str, record: FactCheck) -> None:
        """Append a formal fact-check record; duplicate IDs are rejected."""
        from aladdino.domain.board import EvidenceStatus

        if not all(isinstance(value, str) and value.strip() for value in (
            deliberation_id, record.fact_check_id, record.claim_id,
            record.primary_source, record.accessed_at, record.evidence_ref,
        )):
            raise ValueError("FactCheck identifiers, source and timestamps are required")
        if record.confidence is not None and (
            isinstance(record.confidence, bool)
            or not isinstance(record.confidence, (int, float))
            or not 0.0 <= record.confidence <= 1.0
        ):
            raise ValueError("FactCheck.confidence must be numeric and in [0,1]")
        with self._conn:
            self._conn.execute(
                """INSERT INTO fact_checks
                (fact_check_id, deliberation_id, claim_id, status, primary_source,
                 accessed_at, evidence_ref, limits, reviewer, confidence, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (record.fact_check_id, deliberation_id, record.claim_id,
                 EvidenceStatus(record.status).value, record.primary_source,
                 record.accessed_at, record.evidence_ref, record.limits,
                 record.reviewer, record.confidence, record.accessed_at),
            )

    def list_fact_checks(self, deliberation_id: str) -> list[FactCheck]:
        from aladdino.domain.board import EvidenceStatus
        rows = self._conn.execute(
            """SELECT fact_check_id, claim_id, status, primary_source, accessed_at,
                      evidence_ref, limits, reviewer, confidence
               FROM fact_checks WHERE deliberation_id = ?
               ORDER BY accessed_at ASC, fact_check_id ASC""",
            (deliberation_id,),
        ).fetchall()
        return [FactCheck(
            fact_check_id=r[0], claim_id=r[1], status=EvidenceStatus(r[2]),
            primary_source=r[3], accessed_at=r[4], evidence_ref=r[5],
            limits=r[6], reviewer=r[7], confidence=r[8],
        ) for r in rows]

    def add_risk_review(self, deliberation_id: str, record: RiskReview, created_at: str) -> None:
        """Append a formal risk review; records are immutable and IDs unique."""
        from aladdino.domain.board import ChallengeSeverity
        if not all(isinstance(value, str) and value.strip() for value in (
            deliberation_id, record.risk_review_id, record.opinion_id, record.rule, created_at,
        )):
            raise ValueError("RiskReview identifiers, rule and timestamp are required")
        payload = {
            "factors": [{
                "name": f.name, "severity": f.severity.value,
                "description": f.description, "mitigation": f.mitigation,
            } for f in record.factors],
            "evidence": list(record.evidence),
        }
        with self._conn:
            self._conn.execute(
                """INSERT INTO risk_reviews
                (risk_review_id, deliberation_id, opinion_id, severity, rule,
                 proposed_action, resolution, payload_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (record.risk_review_id, deliberation_id, record.opinion_id,
                 ChallengeSeverity(record.severity).value, record.rule,
                 record.proposed_action, record.resolution,
                 json.dumps(payload, ensure_ascii=False, sort_keys=True), created_at),
            )

    def list_risk_reviews(self, deliberation_id: str) -> list[RiskReview]:
        from aladdino.domain.board import ChallengeSeverity, RiskFactor
        rows = self._conn.execute(
            """SELECT risk_review_id, opinion_id, severity, rule, proposed_action,
                      resolution, payload_json
               FROM risk_reviews WHERE deliberation_id = ?
               ORDER BY created_at ASC, risk_review_id ASC""",
            (deliberation_id,),
        ).fetchall()
        out = []
        for r in rows:
            payload = json.loads(r[6])
            out.append(RiskReview(
                risk_review_id=r[0], opinion_id=r[1],
                severity=ChallengeSeverity(r[2]), rule=r[3],
                proposed_action=r[4], resolution=r[5],
                factors=tuple(RiskFactor(
                    name=f["name"], severity=ChallengeSeverity(f["severity"]),
                    description=f["description"], mitigation=f.get("mitigation"),
                ) for f in payload.get("factors", ())),
                evidence=tuple(payload.get("evidence", ())),
            ))
        return out

    def review_record_counts(self, deliberation_id: str) -> dict[str, int]:
        fact_count = self._conn.execute(
            "SELECT COUNT(*) FROM fact_checks WHERE deliberation_id = ?",
            (deliberation_id,),
        ).fetchone()[0]
        risk_count = self._conn.execute(
            "SELECT COUNT(*) FROM risk_reviews WHERE deliberation_id = ?",
            (deliberation_id,),
        ).fetchone()[0]
        return {"fact_checks": int(fact_count), "risk_reviews": int(risk_count)}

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