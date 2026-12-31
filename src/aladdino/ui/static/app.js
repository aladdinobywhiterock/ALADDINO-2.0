(() => {
  let activeScreen = "dashboard";
  let timerId = null;

  function el(tag, attrs = {}, text = "") {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === "class") node.className = v;
      else node.setAttribute(k, v);
    }
    if (text !== "") node.textContent = text;
    return node;
  }

  function showToast(msg) {
    const toast = document.getElementById("status-toast");
    toast.textContent = msg;
    toast.classList.remove("hidden");
    setTimeout(() => toast.classList.add("hidden"), 3500);
  }

  async function api(path, options = {}) {
    const res = await fetch(path, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
    return data;
  }

  function statusBadge(status) {
    const cls = ["DONE", "AVAILABLE", "APPROVED", "SUCCEEDED", "DELIVERED"].includes(status)
      ? "ok"
      : ["BLOCKED", "ERROR", "FAILED", "TIMED_OUT", "REJECTED", "UNAVAILABLE"].includes(status)
      ? "err"
      : "warn";
    return el("span", { class: `badge ${cls}` }, status);
  }

  async function refreshAll() {
    try {
      const [dash, agents, tasks, execs, msgs, models, errors, approvals] = await Promise.all([
        api("/api/dashboard"),
        api("/api/agents"),
        api("/api/tasks"),
        api("/api/executions"),
        api("/api/messages"),
        api("/api/models"),
        api("/api/errors"),
        api("/api/approvals"),
      ]);

      document.getElementById("demo-banner").classList.toggle("hidden", !dash.has_demo_data);
      renderDashboard(dash);
      renderAgents(agents.agents || []);
      renderTasks(tasks.tasks || []);
      renderExecutions(execs.executions || []);
      renderMessages(msgs.messages || [], msgs.audit_events || []);
      renderModels(models.configs || [], models.capabilities || []);
      renderErrors(errors.errors || []);
      renderApprovals(approvals.approvals || []);
    } catch (err) {
      showToast(`Erreur: ${err.message}`);
    }
  }

  function renderDashboard(d) {
    const box = document.getElementById("dashboard-cards");
    box.innerHTML = "";
    const metrics = [
      ["Agents disponibles", `${d.agents_available} / ${d.agents_total}`],
      ["Tâches TODO", d.tasks_by_status.TODO ?? 0],
      ["Tâches BLOCKED", d.tasks_by_status.BLOCKED ?? 0],
      ["Tâches DONE", d.tasks_by_status.DONE ?? 0],
      ["Validations en attente", d.approvals_pending],
      ["Erreurs actives", d.errors_count],
    ];
    for (const [label, val] of metrics) {
      const card = el("div", { class: "card" });
      card.appendChild(el("div", { class: "subtitle" }, label));
      card.appendChild(el("h3", {}, String(val)));
      box.appendChild(card);
    }
  }

  function renderAgents(list) {
    const box = document.getElementById("agents-list");
    box.innerHTML = "";
    if (!list.length) {
      box.appendChild(el("p", { class: "notice" }, "Aucun agent enregistré."));
      return;
    }
    const table = el("table");
    table.innerHTML = "<thead><tr><th>ID</th><th>Rôle</th><th>Modèle</th><th>État</th><th>Capacités</th><th>Action</th></tr></thead>";
    const tbody = el("tbody");
    for (const a of list) {
      const tr = el("tr");
      tr.appendChild(el("td", {}, `${a.name} (${a.agent_id})`));
      tr.appendChild(el("td", {}, a.role));
      tr.appendChild(el("td", {}, a.model_id || "-"));
      const tdSt = el("td");
      tdSt.appendChild(statusBadge(a.status));
      tr.appendChild(tdSt);
      tr.appendChild(el("td", {}, (a.capabilities || []).join(", ")));
      const tdAct = el("td");
      const nextStatus = a.status === "AVAILABLE" ? "UNAVAILABLE" : "AVAILABLE";
      const btn = el("button", { class: "btn secondary" }, `Basculer ${nextStatus}`);
      btn.onclick = async () => {
        await api(`/api/agents/${a.agent_id}/status`, {
          method: "POST",
          body: JSON.stringify({ status: nextStatus }),
        });
        showToast(`Agent ${a.agent_id} -> ${nextStatus}`);
        refreshAll();
      };
      tdAct.appendChild(btn);
      tr.appendChild(tdAct);
      tbody.appendChild(tr);
    }
    table.appendChild(tbody);
    box.appendChild(table);
  }

  function renderTasks(list) {
    const box = document.getElementById("tasks-list");
    box.innerHTML = "";
    if (!list.length) {
      box.appendChild(el("p", { class: "notice" }, "Aucune tâche."));
      return;
    }
    const table = el("table");
    table.innerHTML = "<thead><tr><th>Tâche</th><th>Phase</th><th>Statut</th><th>Priorité</th><th>Assignée à</th><th>Action</th></tr></thead>";
    const tbody = el("tbody");
    for (const t of list) {
      const tr = el("tr");
      const tdTitle = el("td");
      tdTitle.textContent = `${t.title} (${t.task_id}) `;
      if (t.is_demo) tdTitle.appendChild(el("span", { class: "badge demo" }, "DEMO"));
      tr.appendChild(tdTitle);
      const stage = t.status === "DONE" ? "EXÉCUTION TERMINÉE" : t.requires_human_approval ? "PROPOSITION (VALIDATION REQUISE)" : "PROPOSITION";
      tr.appendChild(el("td", {}, stage));
      const tdSt = el("td");
      tdSt.appendChild(statusBadge(t.status));
      tr.appendChild(tdSt);
      tr.appendChild(el("td", {}, String(t.priority)));
      tr.appendChild(el("td", {}, t.assigned_agent_id || "-"));
      const tdAct = el("td");
      if (t.status === "TODO") {
        const btn = el("button", { class: "btn primary" }, "Exécuter");
        btn.onclick = async () => {
          try {
            await api(`/api/tasks/${t.task_id}/run`, { method: "POST", body: "{}" });
            showToast(`Tâche ${t.task_id} exécutée`);
            refreshAll();
          } catch (e) {
            showToast(`Blocage: ${e.message}`);
          }
        };
        tdAct.appendChild(btn);
      }
      tr.appendChild(tdAct);
      tbody.appendChild(tr);
    }
    table.appendChild(tbody);
    box.appendChild(table);
  }

  function renderExecutions(list) {
    const box = document.getElementById("executions-list");
    box.innerHTML = "";
    if (!list.length) {
      box.appendChild(el("p", { class: "notice" }, "Aucune exécution enregistrée."));
      return;
    }
    const table = el("table");
    table.innerHTML = "<thead><tr><th>ID</th><th>Tâche</th><th>Agent</th><th>Tentative</th><th>Statut</th><th>Durée (ms)</th><th>Erreur</th></tr></thead>";
    const tbody = el("tbody");
    for (const e of list) {
      const tr = el("tr");
      tr.appendChild(el("td", {}, e.execution_id));
      tr.appendChild(el("td", {}, e.task_id));
      tr.appendChild(el("td", {}, e.agent_id));
      tr.appendChild(el("td", {}, String(e.attempt_number)));
      const tdSt = el("td");
      tdSt.appendChild(statusBadge(e.status));
      tr.appendChild(tdSt);
      tr.appendChild(el("td", {}, String(e.duration_ms ?? "-")));
      tr.appendChild(el("td", {}, e.error_detail || "-"));
      tbody.appendChild(tr);
    }
    table.appendChild(tbody);
    box.appendChild(table);
  }

  function renderMessages(messages, auditEvents) {
    const box = document.getElementById("messages-list");
    box.innerHTML = "";
    box.appendChild(el("h3", {}, "Messages corrélés"));
    const mTable = el("table");
    mTable.innerHTML = "<thead><tr><th>Corrélation</th><th>De &rarr; Vers</th><th>Type</th><th>Statut</th><th>Date</th></tr></thead>";
    const mBody = el("tbody");
    for (const m of messages) {
      const tr = el("tr");
      tr.appendChild(el("td", {}, m.correlation_id));
      tr.appendChild(el("td", {}, `${m.sender_id} -> ${m.recipient_id}`));
      tr.appendChild(el("td", {}, m.message_type));
      const tdSt = el("td");
      tdSt.appendChild(statusBadge(m.status));
      tr.appendChild(tdSt);
      tr.appendChild(el("td", {}, m.created_at));
      mBody.appendChild(tr);
    }
    mTable.appendChild(mBody);
    box.appendChild(mTable);

    box.appendChild(el("h3", {}, "Journal des décisions et actions (audit)"));
    const aTable = el("table");
    aTable.innerHTML = "<thead><tr><th>Type</th><th>Acteur</th><th>Cible</th><th>Détail</th><th>Date</th></tr></thead>";
    const aBody = el("tbody");
    for (const ev of auditEvents) {
      const tr = el("tr");
      tr.appendChild(el("td", {}, ev.event_type));
      tr.appendChild(el("td", {}, ev.actor));
      tr.appendChild(el("td", {}, ev.target_id || "-"));
      tr.appendChild(el("td", {}, JSON.stringify(ev.detail)));
      tr.appendChild(el("td", {}, ev.created_at));
      aBody.appendChild(tr);
    }
    aTable.appendChild(aBody);
    box.appendChild(aTable);
  }

  function renderModels(configs, capabilities) {
    const box = document.getElementById("models-list");
    box.innerHTML = "";
    const capMap = Object.fromEntries(capabilities.map((c) => [c.model_id, c]));
    const table = el("table");
    table.innerHTML = "<thead><tr><th>ID</th><th>Fournisseur</th><th>Modèle</th><th>Disponibilité</th><th>Variable secret</th></tr></thead>";
    const tbody = el("tbody");
    for (const c of configs) {
      const cap = capMap[c.id];
      const tr = el("tr");
      tr.appendChild(el("td", {}, c.id));
      tr.appendChild(el("td", {}, c.provider));
      tr.appendChild(el("td", {}, c.model_name));
      const tdAv = el("td");
      tdAv.appendChild(statusBadge(cap && cap.available ? "AVAILABLE" : "UNAVAILABLE"));
      if (cap && cap.detail) tdAv.appendChild(el("div", { class: "subtitle" }, cap.detail));
      tr.appendChild(tdAv);
      tr.appendChild(el("td", {}, c.secret_env_var || "-"));
      tbody.appendChild(tr);
    }
    table.appendChild(tbody);
    box.appendChild(table);
  }

  function renderErrors(errors) {
    const box = document.getElementById("errors-list");
    box.innerHTML = "";
    if (!errors.length) {
      box.appendChild(el("p", { class: "notice" }, "Aucune erreur active."));
      return;
    }
    const table = el("table");
    table.innerHTML = "<thead><tr><th>Source</th><th>ID</th><th>Statut</th><th>Détail</th><th>Horodatage</th></tr></thead>";
    const tbody = el("tbody");
    for (const e of errors) {
      const tr = el("tr");
      tr.appendChild(el("td", {}, e.source));
      tr.appendChild(el("td", {}, e.id));
      const tdSt = el("td");
      tdSt.appendChild(statusBadge(e.status));
      tr.appendChild(tdSt);
      tr.appendChild(el("td", {}, e.detail));
      tr.appendChild(el("td", {}, e.timestamp));
      tbody.appendChild(tr);
    }
    table.appendChild(tbody);
    box.appendChild(table);
  }

  function renderApprovals(list) {
    const box = document.getElementById("approvals-list");
    box.innerHTML = "";
    if (!list.length) {
      box.appendChild(el("p", { class: "notice" }, "Aucune validation humaine en attente."));
      return;
    }
    for (const a of list) {
      const card = el("div", { class: "card" });
      const head = el("div");
      head.appendChild(el("strong", {}, `${a.summary} (${a.approval_id}) `));
      head.appendChild(statusBadge(a.status));
      if (a.is_demo) head.appendChild(el("span", { class: "badge demo" }, " DEMO"));
      card.appendChild(head);
      card.appendChild(el("p", { class: "subtitle" }, `Action: ${a.action_type} | Tâche: ${a.task_id || "-"}`));
      if (a.status === "PENDING") {
        const btnApprove = el("button", { class: "btn primary" }, "Approuver (confirmation requise)");
        btnApprove.onclick = async () => {
          if (!window.confirm(`Confirmer l'approbation humaine pour ${a.approval_id} ?`)) return;
          await api(`/api/approvals/${a.approval_id}/decide`, {
            method: "POST",
            body: JSON.stringify({ approved: true, confirm: true, decided_by: "HUMAIN", note: "Validé via UI" }),
          });
          showToast(`Validation ${a.approval_id} approuvée`);
          refreshAll();
        };
        const btnReject = el("button", { class: "btn danger" }, "Refuser");
        btnReject.onclick = async () => {
          if (!window.confirm(`Confirmer le refus pour ${a.approval_id} ?`)) return;
          await api(`/api/approvals/${a.approval_id}/decide`, {
            method: "POST",
            body: JSON.stringify({ approved: false, confirm: true, decided_by: "HUMAIN", note: "Refusé via UI" }),
          });
          showToast(`Validation ${a.approval_id} refusée`);
          refreshAll();
        };
        card.appendChild(btnApprove);
        card.appendChild(document.createTextNode(" "));
        card.appendChild(btnReject);
      } else {
        card.appendChild(el("div", { class: "subtitle" }, `Décidé par ${a.decided_by || "-"} (${a.decided_at || "-"})`));
      }
      box.appendChild(card);
    }
  }

  document.querySelectorAll("#nav-tabs .tab").forEach((btn) => {
    btn.onclick = () => {
      activeScreen = btn.dataset.screen;
      document.querySelectorAll("#nav-tabs .tab").forEach((b) => b.classList.toggle("active", b === btn));
      document.querySelectorAll("main .screen").forEach((s) => s.classList.toggle("active", s.id === `screen-${activeScreen}`));
    };
  });

  document.getElementById("btn-refresh").onclick = refreshAll;
  document.getElementById("btn-seed-demo").onclick = async () => {
    await api("/api/demo/seed", { method: "POST", body: "{}" });
    showToast("Données de démonstration chargées");
    refreshAll();
  };

  document.getElementById("task-form").onsubmit = async (ev) => {
    ev.preventDefault();
    const title = document.getElementById("task-title").value.trim();
    const requiresApproval = document.getElementById("task-requires-approval").checked;
    if (requiresApproval && !window.confirm("Cette tâche exige une validation humaine avant exécution. Créer la proposition ?")) return;
    await api("/api/tasks", {
      method: "POST",
      body: JSON.stringify({
        title,
        description: document.getElementById("task-desc").value.trim(),
        operation_id: document.getElementById("task-op").value,
        priority: Number(document.getElementById("task-priority").value || 50),
        required_capabilities: document.getElementById("task-caps").value.split(",").map((s) => s.trim()).filter(Boolean),
        requires_human_approval: requiresApproval,
      }),
    });
    showToast("Proposition de tâche créée");
    ev.target.reset();
    refreshAll();
  };

  document.getElementById("model-form").onsubmit = async (ev) => {
    ev.preventDefault();
    await api("/api/models", {
      method: "POST",
      body: JSON.stringify({
        id: document.getElementById("model-id").value.trim(),
        provider: document.getElementById("model-provider").value,
        model_name: document.getElementById("model-name").value.trim(),
        endpoint: document.getElementById("model-endpoint").value.trim() || null,
        secret_env_var: document.getElementById("model-secret-env").value.trim() || null,
        enabled: document.getElementById("model-enabled").checked,
        capabilities: ["analysis"],
      }),
    });
    showToast("Modèle enregistré sans secret");
    ev.target.reset();
    refreshAll();
  };

  function setupAutoRefresh() {
    if (timerId) clearInterval(timerId);
    if (document.getElementById("auto-refresh").checked) {
      timerId = setInterval(refreshAll, 5000);
    }
  }
  document.getElementById("auto-refresh").onchange = setupAutoRefresh;

  refreshAll();
  setupAutoRefresh();
})();

/* --- DEV-026: Board + GO tabs --- */
(function () {
  function api(url, opts) {
    return fetch(url, opts).then(function (r) {
      return r.text().then(function (txt) {
        var body;
        try { body = JSON.parse(txt); } catch (e) { body = txt; }
        return { ok: r.ok, status: r.status, body: body };
      });
    });
  }
  function show(id, obj) {
    var el = document.getElementById(id);
    if (!el) return;
    el.textContent = (typeof obj === "string") ? obj : JSON.stringify(obj, null, 2);
  }
  function val(id) {
    var el = document.getElementById(id);
    return el ? el.value.trim() : "";
  }
  function bindOne(id, handler) {
    var el = document.getElementById(id);
    if (el) el.addEventListener("click", handler);
  }
  function bind() {
    bindOne("board-refresh", function () {
      var id = val("board-delib-id");
      if (!id) return show("board-output", "deliberation_id requis");
      api("/api/deliberations/" + encodeURIComponent(id)).then(function (r) { show("board-output", r); });
    });
    bindOne("board-blind", function () {
      var id = val("board-delib-id");
      var aid = val("board-analyst-id");
      if (!id || !aid) return show("board-output", "deliberation_id + analyst_id requis");
      api("/api/deliberations/" + encodeURIComponent(id) + "/for-analyst/" + encodeURIComponent(aid))
        .then(function (r) { show("board-output", r); });
    });
    bindOne("board-close", function () {
      var id = val("board-delib-id");
      if (!id) return show("board-output", "deliberation_id requis");
      api("/api/deliberations/" + encodeURIComponent(id) + "/close", { method: "POST" })
        .then(function (r) { show("board-output", r); });
    });
    bindOne("board-synthesize", function () {
      var id = val("board-delib-id");
      if (!id) return show("board-output", "deliberation_id requis");
      api("/api/deliberations/" + encodeURIComponent(id) + "/synthesize", { method: "POST" })
        .then(function (r) { show("board-output", r); });
    });
    bindOne("go-refresh", function () {
      api("/api/go").then(function (r) { show("go-output", r); });
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bind);
  } else {
    bind();
  }
})();
/* --- DEV-027: opinion + GO creation forms --- */
(function () {
  function get(id) {
    var el = document.getElementById(id);
    return el ? el.value : "";
  }
  function postJSON(url, body) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    }).then(function (r) {
      return r.text().then(function (t) {
        var parsed; try { parsed = JSON.parse(t); } catch (e) { parsed = t; }
        return { status: r.status, body: parsed };
      });
    });
  }
  function show(id, obj) {
    var el = document.getElementById(id);
    if (el) el.textContent = JSON.stringify(obj, null, 2);
  }
  function bind() {
    var opBtn = document.getElementById("op-create");
    if (opBtn) opBtn.addEventListener("click", function () {
      var delib = (document.getElementById("board-delib-id") || {}).value || "demo-board";
      var analyst = get("op-analyst").trim() || "a1";
      var stance = get("op-stance");
      var prob = parseFloat(get("op-yes-prob"));
      if (!(prob >= 0 && prob <= 1)) return show("board-output", "P(YES) doit etre dans [0,1]");
      var payload = {
        opinion_id: "op-" + delib + "-" + analyst + "-" + Date.now(),
        schema_version: "1.0.0",
        deliberation_id: delib.trim(),
        analyst_id: analyst,
        analyst_role: "ANALYST",
        subject: "demo-market",
        stance: stance,
        conviction: "MEDIUM",
        thesis: "saisie UI",
        confidence: 0.6
      };
      if (stance !== "INSUFFICIENT_DATA") {
        payload.forecast = { YES: prob, NO: Math.round((1 - prob) * 1e6) / 1e6 };
        payload.horizon = "7d";
        payload.resolution_date = "2027-01-01T00:00:00Z";
      }
      postJSON("/api/opinions", payload).then(function (r) { show("board-output", r); });
    });
    var seedBtn = document.getElementById("board-seed");
    if (seedBtn) seedBtn.addEventListener("click", function () {
      var delib = (document.getElementById("board-delib-id") || {}).value || "demo-board";
      postJSON("/api/demo/board/seed", { deliberation_id: delib.trim() })
        .then(function (r) { show("board-output", r); });
    });
    var goBtn = document.getElementById("go-create");
    if (goBtn) goBtn.addEventListener("click", function () {
      var nonce = get("go-nonce").trim() || ("n-" + Date.now());
      var expiresAt = new Date(Date.now() + 3600 * 1000).toISOString();
      var files = get("go-files").split(",").map(function (s) { return s.trim(); }).filter(Boolean);
      var manifest = {
        repo: get("go-repo").trim(),
        branch: get("go-branch").trim(),
        parent_commit: get("go-parent").trim(),
        files: files,
        action: get("go-action").trim(),
        scope: get("go-scope").trim()
      };
      var payload = {
        manifest: manifest,
        approver: get("go-approver").trim() || "HUMAIN",
        expires_at: expiresAt,
        nonce: nonce,
        justification: "cree depuis UI"
      };
      postJSON("/api/go", payload).then(function (r) { show("go-output", r); });
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bind);
  } else {
    bind();
  }
})();
/* --- DEV-032: X-Node-Token + onglet Noeuds --- */
(function () {
  function getToken() {
    var el = document.getElementById("node-token");
    if (el) return (el.value || "").trim();
    try { return (localStorage.getItem("aladdino_node_token") || "").trim(); }
    catch (e) { return ""; }
  }
  function saveToken() {
    var el = document.getElementById("node-token");
    if (!el) return;
    try { localStorage.setItem("aladdino_node_token", el.value || ""); } catch (e) {}
  }
  // Patch global fetch : ajoute X-Node-Token si present
  if (!window.__aladdinoTokenPatched) {
    window.__aladdinoTokenPatched = true;
    var origFetch = window.fetch;
    window.fetch = function (url, opts) {
      opts = opts || {};
      var token = getToken();
      if (token) {
        opts.headers = opts.headers || {};
        if (!opts.headers["X-Node-Token"]) {
          opts.headers["X-Node-Token"] = token;
        }
      }
      return origFetch(url, opts);
    };
  }
  function show(id, obj) {
    var el = document.getElementById(id);
    if (el) el.textContent = (typeof obj === "string") ? obj : JSON.stringify(obj, null, 2);
  }
  function postJSON(url, body) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    }).then(function (r) {
      return r.text().then(function (t) {
        var parsed; try { parsed = JSON.parse(t); } catch (e) { parsed = t; }
        return { status: r.status, body: parsed };
      });
    });
  }
  function bindOne(id, handler) {
    var el = document.getElementById(id);
    if (el) el.addEventListener("click", handler);
  }
  function bind() {
    // restaure le token depuis localStorage
    var tokenEl = document.getElementById("node-token");
    if (tokenEl && !tokenEl.value) {
      try { tokenEl.value = localStorage.getItem("aladdino_node_token") || ""; } catch (e) {}
    }
    bindOne("node-token-clear", function () {
      var t = document.getElementById("node-token");
      if (t) t.value = "";
      try { localStorage.removeItem("aladdino_node_token"); } catch (e) {}
    });
    bindOne("node-register", function () {
      var id = (document.getElementById("node-id") || {}).value || "";
      var rolesRaw = (document.getElementById("node-roles") || {}).value || "";
      var roles = rolesRaw.split(",").map(function (s) { return s.trim(); }).filter(Boolean);
      postJSON("/api/nodes", { node_id: id.trim(), roles: roles }).then(function (r) {
        show("nodes-output", r);
        // auto-fill token si 201
        if (r.status === 201 && r.body && r.body.token) {
          var t = document.getElementById("node-token");
          if (t) { t.value = r.body.token; saveToken(); }
        }
      });
    });
    bindOne("node-list", function () {
      fetch("/api/nodes").then(function (r) { return r.text(); }).then(function (t) {
        try { show("nodes-output", JSON.parse(t)); } catch (e) { show("nodes-output", t); }
      });
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bind);
  } else {
    bind();
  }
})();

/* --- DEV-037: Operations and audit console --- */
(function () {
  "use strict";
  var auditOffset = 0;
  var auditLimit = 50;
  var auditTotal = 0;
  var auditBusy = false;

  function node(tag, className, value) {
    var item = document.createElement(tag);
    if (className) item.className = className;
    if (value !== undefined && value !== null) item.textContent = String(value);
    return item;
  }

  function cell(row, value) {
    row.appendChild(node("td", "", value === undefined || value === null || value === "" ? "—" : value));
  }

  async function getJSON(url) {
    var response = await fetch(url, { headers: { "Accept": "application/json" } });
    var payload = await response.json();
    if (!response.ok) throw new Error(payload.error || ("HTTP " + response.status));
    return payload;
  }

  function showState(id, message, isError) {
    var target = document.getElementById(id);
    target.textContent = message;
    target.classList.toggle("audit-error", !!isError);
  }

  function renderMetric(label, value) {
    var card = node("div", "card");
    card.appendChild(node("div", "subtitle", label));
    card.appendChild(node("h3", "", value));
    return card;
  }

  function renderSimpleList(id, headings, rows, emptyMessage) {
    var box = document.getElementById(id);
    box.replaceChildren();
    if (!rows.length) {
      box.appendChild(node("p", "notice", emptyMessage));
      return;
    }
    var table = node("table");
    var thead = node("thead");
    var header = node("tr");
    headings.forEach(function (heading) { header.appendChild(node("th", "", heading)); });
    thead.appendChild(header);
    table.appendChild(thead);
    var tbody = node("tbody");
    rows.forEach(function (values) {
      var row = node("tr");
      values.forEach(function (value) { cell(row, value); });
      tbody.appendChild(row);
    });
    table.appendChild(tbody);
    box.appendChild(table);
  }

  async function loadOperations() {
    showState("operations-state", "Actualisation des données…", false);
    try {
      var results = await Promise.all([
        getJSON("/api/health"), getJSON("/api/dashboard"), getJSON("/api/agents"),
        getJSON("/api/tasks"), getJSON("/api/executions?limit=100"),
        getJSON("/api/errors"), getJSON("/api/approvals")
      ]);
      var health = results[0], dash = results[1], agents = results[2].agents || [];
      var tasks = results[3].tasks || [], executions = results[4].executions || [];
      var errors = results[5].errors || [], approvals = results[6].approvals || [];
      var metrics = document.getElementById("operations-metrics");
      metrics.replaceChildren();
      [
        ["API", health.status === "ok" ? "Disponible" : "Inconnue"],
        ["Agents disponibles", dash.agents_available + " / " + dash.agents_total],
        ["Tâches actives", tasks.filter(function (t) { return ["TODO", "IN_PROGRESS", "BLOCKED"].includes(t.status); }).length],
        ["Exécutions consultées", executions.length],
        ["Erreurs", errors.length],
        ["Validations en attente", dash.approvals_pending]
      ].forEach(function (metric) { metrics.appendChild(renderMetric(metric[0], metric[1])); });

      renderSimpleList("operations-agents", ["Agent", "Rôle", "État", "Modèle"],
        agents.map(function (a) { return [a.name + " (" + a.agent_id + ")", a.role, a.status, a.model_id || "—"]; }),
        "Aucun agent enregistré.");
      renderSimpleList("operations-tasks", ["Statut", "Nombre"],
        Object.keys(dash.tasks_by_status || {}).sort().map(function (key) {
          return [key, dash.tasks_by_status[key]];
        }), "Aucune tâche.");
      renderSimpleList("operations-registry", ["Opération"],
        (dash.registered_operations || []).map(function (op) { return [op]; }),
        "Aucune opération enregistrée.");
      renderSimpleList("operations-errors", ["Source", "Identifiant", "Statut", "Horodatage"],
        errors.slice(0, 8).map(function (e) { return [e.source, e.id, e.status, e.timestamp]; }),
        "Aucune erreur active.");
      renderSimpleList("operations-approvals", ["Validation", "Action", "Statut"],
        approvals.filter(function (a) { return a.status === "PENDING"; }).map(function (a) {
          return [a.approval_id, a.action_type, a.status];
        }), "Aucune validation en attente.");
      showState("operations-state", "Données actualisées. Vue strictement consultative.", false);
    } catch (error) {
      showState("operations-state", "Impossible de charger la console : " + error.message, true);
    }
  }

  function auditQuery() {
    var params = new URLSearchParams();
    params.set("limit", String(auditLimit));
    params.set("offset", String(auditOffset));
    [
      ["operation_id", "audit-operation"],
      ["outcome", "audit-outcome"],
      ["role", "audit-role"],
      ["target", "audit-target"]
    ].forEach(function (pair) {
      var value = document.getElementById(pair[1]).value.trim();
      if (value) params.set(pair[0], value);
    });
    [["since", "audit-since"], ["until", "audit-until"]].forEach(function (pair) {
      var value = document.getElementById(pair[1]).value;
      if (value) params.set(pair[0], new Date(value).toISOString());
    });
    return params.toString();
  }

  function renderAudit(items) {
    var box = document.getElementById("audit-results");
    box.replaceChildren();
    if (!items.length) {
      box.appendChild(node("p", "notice", "Aucun événement ne correspond aux filtres."));
      return;
    }
    var table = node("table", "audit-table");
    var thead = node("thead"), header = node("tr");
    ["Date UTC", "Opération", "Rôle", "Résultat", "Cible", "Détail"].forEach(function (label) {
      header.appendChild(node("th", "", label));
    });
    thead.appendChild(header); table.appendChild(thead);
    var tbody = node("tbody");
    items.forEach(function (event) {
      var row = node("tr");
      cell(row, event.ts); cell(row, event.operation_id); cell(row, event.role);
      cell(row, event.outcome); cell(row, event.target);
      var detailCell = node("td");
      var details = node("details");
      var summary = node("summary", "", "Afficher");
      var pre = node("pre", "audit-detail", JSON.stringify(event.detail, null, 2));
      details.appendChild(summary); details.appendChild(pre); detailCell.appendChild(details);
      row.appendChild(detailCell); tbody.appendChild(row);
    });
    table.appendChild(tbody); box.appendChild(table);
  }

  async function loadAudit() {
    if (auditBusy) return;
    auditBusy = true;
    showState("audit-state", "Chargement du journal…", false);
    try {
      var result = await getJSON("/api/audit?" + auditQuery());
      auditTotal = result.total || 0;
      renderAudit(result.items || []);
      var page = Math.floor(auditOffset / auditLimit) + 1;
      var pages = Math.max(1, Math.ceil(auditTotal / auditLimit));
      document.getElementById("audit-page").textContent =
        "Page " + page + " / " + pages + " — " + auditTotal + " événement(s)";
      document.getElementById("audit-prev").disabled = auditOffset <= 0;
      document.getElementById("audit-next").disabled = !result.has_more;
      showState("audit-state", "Journal chargé. Les champs sensibles sont expurgés par le serveur.", false);
    } catch (error) {
      showState("audit-state", "Erreur de lecture du journal : " + error.message, true);
      document.getElementById("audit-results").replaceChildren();
      document.getElementById("audit-prev").disabled = true;
      document.getElementById("audit-next").disabled = true;
    } finally {
      auditBusy = false;
    }
  }

  function bind() {
    document.getElementById("operations-refresh").addEventListener("click", loadOperations);
    document.getElementById("audit-refresh").addEventListener("click", loadAudit);
    document.getElementById("audit-filter-form").addEventListener("submit", function (event) {
      event.preventDefault(); auditOffset = 0; loadAudit();
    });
    document.getElementById("audit-reset").addEventListener("click", function () {
      document.getElementById("audit-filter-form").reset(); auditOffset = 0; loadAudit();
    });
    document.getElementById("audit-prev").addEventListener("click", function () {
      auditOffset = Math.max(0, auditOffset - auditLimit); loadAudit();
    });
    document.getElementById("audit-next").addEventListener("click", function () {
      if (auditOffset + auditLimit < auditTotal) { auditOffset += auditLimit; loadAudit(); }
    });
    document.querySelectorAll('#nav-tabs [data-screen="operations"]').forEach(function (tab) {
      tab.addEventListener("click", loadOperations);
    });
    document.querySelectorAll('#nav-tabs [data-screen="audit"]').forEach(function (tab) {
      tab.addEventListener("click", function () { auditOffset = 0; loadAudit(); });
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", bind);
  else bind();
})();


/* --- DEV-038: specialized Board review views --- */
(function () {
  "use strict";

  function el(tag, className, value) {
    var item = document.createElement(tag);
    if (className) item.className = className;
    if (value !== undefined && value !== null) item.textContent = String(value);
    return item;
  }

  function cell(row, value) {
    row.appendChild(el("td", "", value === undefined || value === null || value === "" ? "—" : value));
  }

  function table(containerId, headers, rows, emptyText) {
    var root = document.getElementById(containerId);
    root.replaceChildren();
    if (!rows.length) {
      root.appendChild(el("p", "notice", emptyText));
      return;
    }
    var tableNode = el("table", "board-review-table");
    var thead = el("thead"), head = el("tr");
    headers.forEach(function (name) { head.appendChild(el("th", "", name)); });
    thead.appendChild(head); tableNode.appendChild(thead);
    var tbody = el("tbody");
    rows.forEach(function (values) {
      var row = el("tr");
      values.forEach(function (value) { cell(row, value); });
      tbody.appendChild(row);
    });
    tableNode.appendChild(tbody); root.appendChild(tableNode);
  }

  function api(url) {
    return fetch(url, { headers: { "Accept": "application/json" } }).then(function (response) {
      return response.json().then(function (data) {
        if (!response.ok) throw new Error(data.error || ("HTTP " + response.status));
        return data;
      });
    });
  }

  function status(message, error) {
    var target = document.getElementById("board-review-status");
    target.textContent = message;
    target.classList.toggle("audit-error", !!error);
  }

  function loadDeliberations() {
    api("/api/deliberations").then(function (result) {
      var select = document.getElementById("board-review-deliberation");
      var previous = select.value;
      select.replaceChildren(el("option", "", "Sélectionner une délibération…"));
      select.options[0].value = "";
      (result.items || []).forEach(function (item) {
        var option = el("option", "", item.subject + " — " + item.deliberation_id);
        option.value = item.deliberation_id;
        select.appendChild(option);
      });
      if (previous) select.value = previous;
      status((result.items || []).length + " délibération(s) disponibles.", false);
    }).catch(function (error) {
      status("Impossible de charger les délibérations : " + error.message, true);
    });
  }

  function render(payload) {
    var opinions = payload.opinions || [];
    var challenges = payload.challenges || [];
    var redRows = challenges.map(function (item) {
      return [item.challenge_id, item.opinion_id, item.attack_family, item.severity,
        item.status, item.reviewer, item.justification, item.resolution];
    });
    table("board-review-red-team",
      ["Challenge", "Opinion", "Famille", "Sévérité", "Statut", "Reviewer", "Justification", "Résolution"],
      redRows, "Aucun challenge Red Team enregistré.");

    var claims = [];
    opinions.forEach(function (opinion) {
      (opinion.key_claims || []).forEach(function (claim) {
        claims.push([opinion.analyst_id, claim.claim_id, claim.text, claim.source, claim.evidence_status]);
      });
      (opinion.counter_evidence || []).forEach(function (item) {
        claims.push([opinion.analyst_id, "Contre-preuve", item.text, item.source, item.evidence_status]);
      });
    });
    table("board-review-fact-check",
      ["Analyste", "Référence", "Assertion / contre-preuve", "Source déclarée", "Statut preuve"],
      claims, "Aucune assertion ou contre-preuve structurée enregistrée.");
    (payload.fact_checks || []).forEach(function (item) {
      claims.push(["FactCheck formel", item.claim_id, item.fact_check_id,
        item.primary_source + " | " + item.evidence_ref, item.status]);
    });
    table("board-review-fact-check",
      ["Analyste / type", "Référence", "Assertion / ID", "Source / preuve", "Statut"],
      claims, "Aucune assertion ni revue FactCheck enregistrée.");

    var risks = [];
    opinions.forEach(function (opinion) {
      (opinion.risk_factors || []).forEach(function (factor) {
        risks.push([opinion.analyst_id, opinion.opinion_id, factor.name, factor.severity,
          factor.description, factor.mitigation]);
      });
      (opinion.invalidation_conditions || []).forEach(function (condition) {
        risks.push([opinion.analyst_id, opinion.opinion_id, "Invalidation",
          condition.threshold || "—", condition.description, condition.deadline || "—"]);
      });
    });
    (payload.risk_reviews || []).forEach(function (review) {
      (review.factors || []).forEach(function (factor) {
        risks.push(["RiskReview formel", review.opinion_id, factor.name, factor.severity,
          factor.description, factor.mitigation || review.risk_review_id]);
      });
    });
    table("board-review-risk",
      ["Analyste / type", "Opinion", "Facteur", "Niveau / seuil", "Description", "Mitigation / échéance"],
      risks, "Aucun facteur de risque ni RiskReview formel enregistré.");

    var trace = payload.review_traceability || {};
    status(
      "Délibération " + payload.deliberation_id + " — " + opinions.length +
      " opinion(s), " + challenges.length + " challenge(s). FactCheck formels persistés : " +
      (trace.fact_checker && trace.fact_checker.fact_check_records_persisted ? "oui" : "non") +
      " ; RiskReview formels persistés : " +
      (trace.risk_officer && trace.risk_officer.risk_review_records_persisted ? "oui" : "non") + ".",
      false
    );
  }

  function bind() {
    var select = document.getElementById("board-review-deliberation");
    var button = document.getElementById("board-review-load");
    if (!select || !button) return;
    loadDeliberations();
    button.addEventListener("click", function () {
      var id = select.value;
      if (!id) { status("Sélectionnez une délibération.", true); return; }
      status("Chargement des éléments de revue…", false);
      api("/api/deliberations/" + encodeURIComponent(id))
        .then(render)
        .catch(function (error) { status("Lecture impossible : " + error.message, true); });
    });
    function submitReview(kind, payload) {
      var id = select.value;
      var token = (document.getElementById("node-token") || {}).value || "";
      if (!id) { status("Sélectionnez une délibération.", true); return; }
      if (!token) { status("Token de nœud requis.", true); return; }
      fetch("/api/deliberations/" + encodeURIComponent(id) + "/" + kind, {
        method: "POST",
        headers: {"Content-Type": "application/json", "X-Node-Token": token},
        body: JSON.stringify(payload)
      }).then(function (response) {
        return response.json().then(function (data) {
          if (!response.ok) throw new Error(data.error || ("HTTP " + response.status));
          return data;
        });
      }).then(function () {
        status(kind === "fact-checks" ? "FactCheck enregistré." : "RiskReview enregistré.", false);
        return api("/api/deliberations/" + encodeURIComponent(id));
      }).then(render).catch(function (error) {
        status("Écriture refusée : " + error.message, true);
      });
    }
    var fcButton = document.getElementById("fc-submit");
    if (fcButton) fcButton.addEventListener("click", function () {
      var confidenceRaw = document.getElementById("fc-confidence").value;
      var payload = {
        fact_check_id: document.getElementById("fc-id").value.trim(),
        claim_id: document.getElementById("fc-claim").value.trim(),
        status: document.getElementById("fc-status").value,
        primary_source: document.getElementById("fc-source").value.trim(),
        accessed_at: document.getElementById("fc-accessed").value.trim(),
        evidence_ref: document.getElementById("fc-evidence").value.trim()
      };
      if (confidenceRaw !== "") payload.confidence = Number(confidenceRaw);
      submitReview("fact-checks", payload);
    });
    var rrButton = document.getElementById("rr-submit");
    if (rrButton) rrButton.addEventListener("click", function () {
      var evidence = document.getElementById("rr-evidence").value.trim();
      submitReview("risk-reviews", {
        risk_review_id: document.getElementById("rr-id").value.trim(),
        opinion_id: document.getElementById("rr-opinion").value.trim(),
        severity: document.getElementById("rr-severity").value,
        rule: document.getElementById("rr-rule").value.trim(),
        factors: [{
          name: document.getElementById("rr-factor").value.trim(),
          severity: document.getElementById("rr-severity").value,
          description: document.getElementById("rr-description").value.trim(),
          mitigation: document.getElementById("rr-mitigation").value.trim()
        }],
        evidence: evidence ? [evidence] : []
      });
    });
    select.addEventListener("change", function () {
      ["board-review-red-team", "board-review-fact-check", "board-review-risk"].forEach(function (id) {
        document.getElementById(id).replaceChildren();
      });
      status("Délibération sélectionnée. Chargez ses revues.", false);
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", bind);
  else bind();
})();

/* DEV-057 — Sélection des délibérations existantes dans le Board. */
(function () {
  function node(id) { return document.getElementById(id); }
  async function refreshDeliberations() {
    var status = node("board-deliberations-status");
    var list = node("board-deliberations-list");
    if (!status || !list) return;
    status.textContent = "Chargement des délibérations…";
    list.replaceChildren();
    try {
      var response = await fetch("/api/deliberations", { headers: { "Accept": "application/json" } });
      var payload = await response.json();
      if (!response.ok) throw new Error(payload.error || ("HTTP " + response.status));
      var items = Array.isArray(payload.items) ? payload.items : [];
      if (!items.length) {
        status.textContent = "Aucune délibération enregistrée. Créez une première opinion ou chargez le jeu de démonstration.";
        return;
      }
      status.textContent = items.length + " délibération(s) disponible(s).";
      items.forEach(function (item) {
        var button = document.createElement("button");
        button.type = "button";
        button.className = "board-deliberation-item";
        var heading = document.createElement("strong");
        heading.textContent = item.subject || item.deliberation_id;
        var meta = document.createElement("span");
        meta.textContent = item.deliberation_id + " · " + item.status + " · " + item.created_at;
        button.append(heading, meta);
        button.addEventListener("click", function () {
          var field = node("board-delib-id");
          if (field) field.value = item.deliberation_id;
          var review = node("board-review-deliberation");
          if (review) review.value = item.deliberation_id;
          var open = node("board-refresh");
          if (open) open.click();
        });
        list.appendChild(button);
      });
    } catch (error) {
      status.textContent = "Impossible de charger les délibérations : " + error.message;
    }
  }
  function bind() {
    var refresh = node("board-deliberations-refresh");
    if (refresh) refresh.addEventListener("click", refreshDeliberations);
    var boardTab = document.querySelector('[data-screen="board"]');
    if (boardTab) boardTab.addEventListener("click", refreshDeliberations);
    refreshDeliberations();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", bind);
  else bind();
})();

/* DEV-061 — Console humaine du kill switch. Les transitions restent autorisées côté API uniquement. */
(function () {
  "use strict";
  function byId(id) { return document.getElementById(id); }
  function textCell(value) { return value === null || value === undefined || value === "" ? "—" : String(value); }
  function tokenHeaders() { var token = (byId("node-token") || {}).value || ""; return token ? { "X-Node-Token": token } : {}; }
  async function request(path, options) {
    var response = await fetch(path, Object.assign({ headers: Object.assign({ "Content-Type": "application/json", "Accept": "application/json" }, tokenHeaders()) }, options || {}));
    var payload = await response.json();
    if (!response.ok) throw new Error(payload.error || ("HTTP " + response.status));
    return payload;
  }
  function cell(row, value) { var td = document.createElement("td"); td.textContent = textCell(value); row.appendChild(td); }
  function renderTable(container, columns, items, empty) {
    container.replaceChildren();
    if (!items.length) { var note = document.createElement("p"); note.className = "notice"; note.textContent = empty; container.appendChild(note); return; }
    var table = document.createElement("table"); var head = document.createElement("thead"); var headerRow = document.createElement("tr");
    columns.forEach(function (column) { var th = document.createElement("th"); th.textContent = column.label; headerRow.appendChild(th); });
    head.appendChild(headerRow); table.appendChild(head); var body = document.createElement("tbody");
    items.forEach(function (item) { var row = document.createElement("tr"); columns.forEach(function (column) { cell(row, item[column.key]); }); body.appendChild(row); });
    table.appendChild(body); container.appendChild(table);
  }
  async function refresh() {
    var status = byId("kill-switch-status"); status.textContent = "Lecture de l’état du kill switch…";
    try {
      var snapshot = await request("/api/kill-switch");
      var active = Array.isArray(snapshot.active_stops) ? snapshot.active_stops : [];
      var journal = Array.isArray(snapshot.journal) ? snapshot.journal : [];
      renderTable(byId("kill-switch-active"), [
        { key: "scope", label: "Portée" }, { key: "target", label: "Cible" }, { key: "reason", label: "Motif" }, { key: "actor", label: "Acteur" }, { key: "updated_at", label: "Mis à jour le" }
      ], active, "Aucun arrêt actif. L’orchestration n’est pas bloquée par le kill switch.");
      renderTable(byId("kill-switch-journal"), [
        { key: "action", label: "Action" }, { key: "scope", label: "Portée" }, { key: "target", label: "Cible" }, { key: "reason", label: "Motif" }, { key: "actor", label: "Acteur" }, { key: "at", label: "Date" }
      ], journal, "Aucune transition enregistrée.");
      status.textContent = active.length + " arrêt(s) actif(s) · " + journal.length + " transition(s) dans le journal.";
    } catch (error) { status.textContent = "Lecture refusée ou indisponible : " + error.message; }
  }
  function syncScope() { var scope = byId("kill-switch-scope").value; var target = byId("kill-switch-target"); target.disabled = scope === "GLOBAL"; target.required = scope !== "GLOBAL"; if (scope === "GLOBAL") target.value = ""; }
  function syncAction() { byId("kill-switch-submit").textContent = byId("kill-switch-action").value === "engage" ? "Activer l’arrêt" : "Lever l’arrêt"; }
  function bind() {
    if (!byId("kill-switch-form")) return;
    byId("kill-switch-refresh").addEventListener("click", refresh);
    var tab = document.querySelector('[data-screen="kill-switch"]'); if (tab) tab.addEventListener("click", refresh);
    byId("kill-switch-scope").addEventListener("change", syncScope);
    byId("kill-switch-action").addEventListener("change", syncAction);
    byId("kill-switch-form").addEventListener("submit", async function (event) {
      event.preventDefault(); var action = byId("kill-switch-action").value; var scope = byId("kill-switch-scope").value;
      var target = byId("kill-switch-target").value.trim(); var reason = byId("kill-switch-reason").value.trim();
      if (!byId("kill-switch-confirm").checked) { byId("kill-switch-status").textContent = "Cochez la confirmation humaine avant de continuer."; return; }
      if (!reason || reason.length > 500 || (scope !== "GLOBAL" && !target)) { byId("kill-switch-status").textContent = "Motif et cible de portée obligatoires (cible non requise pour GLOBAL)."; return; }
      var description = (action === "engage" ? "ACTIVER" : "LEVER") + " le STOP " + scope + (target ? " sur " + target : "") + " ?\n\nMotif : " + reason;
      if (!window.confirm(description)) return;
      var button = byId("kill-switch-submit"); button.disabled = true;
      try {
        await request("/api/kill-switch/" + action, { method: "POST", body: JSON.stringify({ scope: scope, target: target || null, reason: reason, actor: "HUMAIN", confirm: true }) });
        byId("kill-switch-confirm").checked = false; byId("kill-switch-reason").value = ""; await refresh();
      } catch (error) { byId("kill-switch-status").textContent = "Transition refusée : " + error.message; }
      finally { button.disabled = false; }
    });
    syncScope(); syncAction();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", bind); else bind();
})();
