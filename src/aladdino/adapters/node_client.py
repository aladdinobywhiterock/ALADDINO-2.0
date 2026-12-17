"""DEV-034 — Client HTTP vers un noeud ALADDINO (avec X-Node-Token)."""
from __future__ import annotations

import json
import urllib.error
import urllib.request


class NodeClientError(Exception):
    pass


class NodeClient:
    def __init__(self, base_url: str, token: str | None = None, timeout: float = 5.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout

    def _req(self, method: str, path: str, payload: dict | None = None) -> tuple[int, object]:
        url = self.base_url + path
        headers: dict[str, str] = {}
        data: bytes | None = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(payload).encode("utf-8")
        if self.token:
            headers["X-Node-Token"] = self.token
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            body = e.read()
            try:
                body = json.loads(body)
            except Exception:
                pass
            return e.code, body
        except urllib.error.URLError as e:
            raise NodeClientError(f"connexion impossible: {e}") from e

    def create_task(self, payload: dict) -> dict:
        if "title" not in payload:
            payload = dict(payload)
            payload["title"] = "ticket " + str(payload.get("operation_id", "task"))
        s, body = self._req("POST", "/api/tasks", payload)
        if s not in (200, 201, 202):
            raise NodeClientError(f"create_task KO: status={s} body={body}")
        if not isinstance(body, dict):
            return {"raw": body}
        return body

    def get_task(self, task_id: str) -> dict:
        s, body = self._req("GET", f"/api/tasks/{task_id}")
        if s == 200 and isinstance(body, dict):
            return body
        # Fallback : liste + filtre
        s, body = self._req("GET", "/api/tasks")
        if s == 200:
            tasks = body.get("tasks") if isinstance(body, dict) else body
            if isinstance(tasks, list):
                for t in tasks:
                    if isinstance(t, dict) and (t.get("task_id") == task_id or t.get("id") == task_id):
                        return t
        raise NodeClientError(f"get_task KO: task_id={task_id} status={s}")

    def run_task(self, task_id: str) -> dict:
        s, body = self._req("POST", f"/api/tasks/{task_id}/run", payload={})
        if s not in (200, 201, 202):
            raise NodeClientError(f"run_task KO: status={s} body={body}")
        return body if isinstance(body, dict) else {"raw": body}

    def list_tasks(self) -> list[dict]:
        s, body = self._req("GET", "/api/tasks")
        if s != 200:
            raise NodeClientError(f"list_tasks KO: {s}")
        if isinstance(body, dict):
            tasks = body.get("tasks")
            if isinstance(tasks, list):
                return tasks
        if isinstance(body, list):
            return body
        return []