"""DEV-059 — intégration du kill switch au démarrage des exécutions."""
from decimal import Decimal
import pytest
from aladdino.domain.models import AgentRole, TaskStatus
from aladdino.governance.kill_switch import StopScope
from aladdino.orchestration.coordinator import MainLeadCoordinator
from aladdino.orchestration.executor import OrchestratorEngine
from aladdino.storage.sqlite_store import SqliteStore

def stack(tmp_path):
    store = SqliteStore(tmp_path / "orchestrator.db")
    coordinator = MainLeadCoordinator(store)
    return store, coordinator, OrchestratorEngine(store, coordinator=coordinator)

def agent(coordinator, agent_id, role, cost="0"):
    return coordinator.register_agent(agent_id=agent_id, name=agent_id, role=role,
        responsibilities="test", capabilities=("work",), cost_per_1k_tokens=Decimal(cost))

def test_global_stop_blocks_before_reservation_or_handler(tmp_path):
    store, coord, engine = stack(tmp_path)
    try:
        agent(coord, "worker", AgentRole.HAND_1M)
        called = []
        engine.register_operation("work", lambda task, worker: called.append(True) or {"ok": True})
        task = coord.create_task(title="blocked", description="global", operation_id="work",
            required_capabilities=("work",), task_id="T-GLOBAL")
        engine.kill_switch.engage(StopScope.GLOBAL, actor="HUMAIN", reason="incident")
        with pytest.raises(PermissionError, match="Kill switch actif"):
            engine.execute_task(task.task_id)
        assert called == []
        assert store.get_task(task.task_id).status == TaskStatus.TODO
        assert store.get_agent("worker").status.value == "AVAILABLE"
        assert store.list_audit_events(limit=1)[0]["event_type"] == "TASK_BLOCKED_BY_KILL_SWITCH"
    finally:
        engine.close()
        store.close()

def test_task_stop_blocks_only_target_task(tmp_path):
    store, coord, engine = stack(tmp_path)
    try:
        agent(coord, "worker", AgentRole.HAND_1M)
        engine.register_operation("work", lambda task, worker: {"task": task.task_id})
        stopped = coord.create_task(title="stopped", description="task stop", operation_id="work",
            required_capabilities=("work",), task_id="T-STOPPED")
        allowed = coord.create_task(title="allowed", description="other", operation_id="work",
            required_capabilities=("work",), task_id="T-ALLOWED")
        engine.kill_switch.engage(StopScope.TASK, target=stopped.task_id, actor="HUMAIN", reason="hold")
        with pytest.raises(PermissionError):
            engine.execute_task(stopped.task_id)
        assert engine.execute_task(allowed.task_id).status == TaskStatus.DONE
    finally:
        engine.close()
        store.close()

def test_role_stop_excludes_stopped_role_from_automatic_routing(tmp_path):
    store, coord, engine = stack(tmp_path)
    try:
        agent(coord, "cheap-1m", AgentRole.HAND_1M, "0")
        agent(coord, "review-2m", AgentRole.HAND_2M, "1")
        engine.register_operation("work", lambda task, worker: {"agent": worker.agent_id})
        task = coord.create_task(title="route around stop", description="routing", operation_id="work",
            required_capabilities=("work",), task_id="T-ROUTE")
        engine.kill_switch.engage(StopScope.ROLE, target=AgentRole.HAND_1M.value,
            actor="HUMAIN", reason="role paused")
        result = engine.execute_task(task.task_id)
        assert result.status == TaskStatus.DONE
        assert result.result == {"agent": "review-2m"}
    finally:
        engine.close()
        store.close()

def test_preferred_role_stop_blocks_without_retrying_another_role(tmp_path):
    store, coord, engine = stack(tmp_path)
    try:
        agent(coord, "worker-1m", AgentRole.HAND_1M)
        agent(coord, "worker-2m", AgentRole.HAND_2M)
        engine.register_operation("work", lambda task, worker: {"agent": worker.agent_id})
        task = coord.create_task(title="preferred role stopped", description="role", operation_id="work",
            required_capabilities=("work",), preferred_role=AgentRole.HAND_1M, task_id="T-PREFERRED")
        engine.kill_switch.engage(StopScope.ROLE, target=AgentRole.HAND_1M.value,
            actor="HUMAIN", reason="role paused")
        with pytest.raises(PermissionError):
            engine.execute_task(task.task_id)
        assert store.get_task(task.task_id).status == TaskStatus.TODO
        assert store.get_agent("worker-1m").status.value == "AVAILABLE"
        assert store.get_agent("worker-2m").status.value == "AVAILABLE"
    finally:
        engine.close()
        store.close()

def test_assigned_agent_role_stop_blocks_before_reservation(tmp_path):
    store, coord, engine = stack(tmp_path)
    try:
        agent(coord, "assigned-1m", AgentRole.HAND_1M)
        engine.register_operation("work", lambda task, worker: {"ok": True})
        task = coord.create_task(title="assigned role stopped", description="role", operation_id="work",
            required_capabilities=("work",), task_id="T-ASSIGNED")
        coord.assign_task(task.task_id, agent_id="assigned-1m")
        engine.kill_switch.engage(StopScope.ROLE, target=AgentRole.HAND_1M.value,
            actor="HUMAIN", reason="role paused")
        with pytest.raises(PermissionError):
            engine.execute_task(task.task_id)
        assert store.get_task(task.task_id).status == TaskStatus.TODO
        assert store.get_agent("assigned-1m").status.value == "AVAILABLE"
    finally:
        engine.close()
        store.close()
