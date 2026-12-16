"""Exemple local minimal d'exécution du moteur d'orchestration ALADDINO 2.0."""

from __future__ import annotations

import tempfile
from decimal import Decimal
from pathlib import Path

from aladdino.domain.models import AgentRole
from aladdino.orchestration.coordinator import MainLeadCoordinator
from aladdino.orchestration.executor import OrchestratorEngine
from aladdino.storage.sqlite_store import SqliteStore


def main() -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "aladdino_demo.db"
        store = SqliteStore(db_path)
        coord = MainLeadCoordinator(store)
        engine = OrchestratorEngine(store, coordinator=coord)

        coord.register_agent(
            agent_id="agent-1m-local",
            name="Producteur 1M Local",
            role=AgentRole.HAND_1M,
            responsibilities="Production de code et d'analyses",
            capabilities=("code", "analysis"),
            model_id="qwen2.5-coder:7b",
            is_local=True,
            cost_per_1k_tokens=Decimal("0"),
            avg_latency_ms=80,
        )
        coord.register_agent(
            agent_id="agent-2m-review",
            name="Réviseur 2M",
            role=AgentRole.HAND_2M,
            responsibilities="Revue croisée indépendante",
            capabilities=("review", "analysis"),
            model_id="deepseek-harness-local",
            is_local=True,
            cost_per_1k_tokens=Decimal("0"),
            avg_latency_ms=120,
        )

        engine.register_operation(
            "produce_artifact",
            lambda task, agent: {"artifact": f"produced_by_{agent.agent_id}", "title": task.title},
        )
        engine.register_operation(
            "review_artifact",
            lambda task, agent: {"verdict": "APPROVED", "reviewer": agent.agent_id},
        )

        t1 = coord.create_task(
            title="Produire module exemple",
            description="Lot initial de production",
            operation_id="produce_artifact",
            priority=90,
            required_capabilities=("code",),
            preferred_role=AgentRole.HAND_1M,
        )
        t2 = coord.create_task(
            title="Relire module exemple",
            description="Revue croisée obligatoire",
            operation_id="review_artifact",
            priority=80,
            required_capabilities=("review",),
            preferred_role=AgentRole.HAND_2M,
            producer_agent_id="agent-1m-local",
            depends_on=(t1.task_id,),
        )

        done_1 = engine.run_next()
        done_2 = engine.run_next()
        print("T1:", done_1.task_id, done_1.status.value, done_1.result)
        print("T2:", done_2.task_id, done_2.status.value, done_2.result)
        print("Messages enregistrés:", len(store.list_messages()))
        store.close()


if __name__ == "__main__":
    main()
