/* ── Estado Global y Utilidades ── */
const state = {
  authenticated: false,
  tabLocks: {},
  activeTab: "gestion",
  mensajeros: [],
  selectedMensajeroId: null,
  serviciosPendientes: [],
  previewLiquidacion: null,
  turnero: [],
  clientes: [],
  clientesFiltro: "todo",
  clientesGrupoId: "",
  grupos: [],
  facturasFiltro: "hoy",
  finanzasFiltro: "hoy",
};

function esc(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function fmtCOP(valor) {
  const num = Math.round(Number(valor || 0));
  const sign = num < 0 ? "-" : "";
  return `${sign}$${Math.abs(num).toLocaleString("es-CO")}`;
}

/* ── Formato de Fecha y Hora Militar (24h) ── */
function fmtFechaMilitar(str, incluirSegundos = false) {
  if (!str) return "-";
  const clean = String(str).replace("T", " ").trim();
  if (clean.length >= 16) {
    return incluirSegundos && clean.length >= 19 ? clean.slice(0, 19) : clean.slice(0, 16);
  }
  return clean;
}

function sincronizarInputsFecha(filtro, prefix = "facturas") {
  const d1 = document.getElementById(`${prefix}-desde`);
  const d2 = document.getElementById(`${prefix}-hasta`);
  if (!d1 || !d2) return;
  const now = new Date();
  const pad = (n) => String(n).padStart(2, "0");
  const hoyStr = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;

  if (filtro === "hoy") {
    d1.value = hoyStr;
    d2.value = hoyStr;
  } else if (filtro === "semana") {
    const day = (now.getDay() + 6) % 7; // Lunes = 0
    const lunes = new Date(now);
    lunes.setDate(now.getDate() - day);
    d1.value = `${lunes.getFullYear()}-${pad(lunes.getMonth() + 1)}-${pad(lunes.getDate())}`;
    d2.value = hoyStr;
  } else if (filtro === "mes") {
    d1.value = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-01`;
    d2.value = hoyStr;
  } else if (filtro === "todo") {
    d1.value = "";
    d2.value = "";
  }
}

function toast(msg, type = "info") {
  const container = document.getElementById("toast-container");
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.textContent = msg;
  container.appendChild(el);
  setTimeout(() => el.remove(), 3400);
}

async function api(url, options = {}) {
  const cfg = {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    credentials: "same-origin",
    ...options,
  };
  const res = await fetch(url, cfg);
  if (res.status === 401 && !url.includes("/api/auth/login")) {
    showLogin();
    throw new Error("Sesión expirada");
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || "Error en la solicitud");
  }
  return data;
}

function debounce(fn, delay = 250) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), delay);
  };
}

/* ── Tema Claro / Oscuro (adaptado de mobile/config.py) ── */
function applyTheme(theme) {
  const isDark = theme === "dark";
  document.documentElement.setAttribute("data-theme", isDark ? "dark" : "light");
  localStorage.setItem("mensajeria_theme", isDark ? "dark" : "light");
  const btn = document.getElementById("btn-theme-toggle");
  if (btn) btn.textContent = isDark ? "☀️" : "🌙";
}

/* ── Reloj en Vivo (Formato Militar 24h) ── */
function startClock() {
  const el = document.getElementById("live-clock");
  const update = () => {
    const now = new Date();
    const pad = (n) => String(n).padStart(2, "0");
    const y = now.getFullYear();
    const m = pad(now.getMonth() + 1);
    const d = pad(now.getDate());
    const hh = pad(now.getHours());
    const mm = pad(now.getMinutes());
    const ss = pad(now.getSeconds());
    el.textContent = `📅 ${y}-${m}-${d} — 🕒 ${hh}:${mm}:${ss}`;
  };
  update();
  setInterval(update, 1000);
}

/* ── Sistema de Modales ── */
function openModal(title, htmlContent, onMount) {
  document.getElementById("modal-title").textContent = title;
  const body = document.getElementById("modal-body");
  body.innerHTML = htmlContent;
  document.getElementById("modal-backdrop").classList.remove("hidden");
  if (typeof onMount === "function") onMount(body);
}

function closeModal() {
  document.getElementById("modal-backdrop").classList.add("hidden");
  document.getElementById("modal-body").innerHTML = "";
}

function confirmDialog(title, message, confirmLabel = "Confirmar", variant = "btn-danger") {
  return new Promise((resolve) => {
    openModal(
      title,
      `
      <p style="margin:0;color:var(--text)">${esc(message)}</p>
      <div class="modal-actions">
        <button type="button" class="btn btn-outline" id="confirm-cancel">Cancelar</button>
        <button type="button" class="btn ${variant}" id="confirm-ok">${esc(confirmLabel)}</button>
      </div>
      `,
      (body) => {
        body.querySelector("#confirm-cancel").onclick = () => {
          closeModal();
          resolve(false);
        };
        body.querySelector("#confirm-ok").onclick = () => {
          closeModal();
          resolve(true);
        };
      }
    );
  });
}

async function withLoading(btn, fn) {
  if (!btn) return fn();
  btn.classList.add("is-loading");
  btn.disabled = true;
  try {
    return await fn();
  } finally {
    btn.classList.remove("is-loading");
    btn.disabled = false;
  }
}

async function promptPasswordIfNeeded(tipo, title = "Autorización requerida") {
  if (tipo !== "operativa" && !state.tabLocks[tipo]) {
    return null;
  }
  return new Promise((resolve) => {
    openModal(
      title,
      `
      <p class="text-muted" style="margin:0">Ingresa la contraseña <strong>${esc(tipo)}</strong> para continuar.</p>
      <form id="pwd-prompt-form" class="login-form">
        <input id="pwd-prompt-input" type="password" class="input" placeholder="Contraseña..." required />
        <div class="modal-actions">
          <button type="button" class="btn btn-outline" id="pwd-cancel">Cancelar</button>
          <button type="submit" class="btn btn-primary">Confirmar</button>
        </div>
      </form>
      `,
      (body) => {
        const input = body.querySelector("#pwd-prompt-input");
        input.focus();
        body.querySelector("#pwd-cancel").onclick = () => {
          closeModal();
          resolve(undefined);
        };
        body.querySelector("#pwd-prompt-form").onsubmit = async (e) => {
          e.preventDefault();
          const pwd = input.value;
          try {
            await api("/api/auth/verify", {
              method: "POST",
              body: JSON.stringify({ tipo, password: pwd }),
            });
            closeModal();
            resolve(pwd);
          } catch (err) {
            toast(err.message, "error");
            input.value = "";
            input.focus();
          }
        };
      }
    );
  });
}

/* ── Autenticación y Navegación ── */
function showLogin() {
  state.authenticated = false;
  document.getElementById("app-shell").classList.add("hidden");
  document.getElementById("login-view").classList.remove("hidden");
  setTimeout(() => document.getElementById("login-password").focus(), 50);
}

function showApp() {
  state.authenticated = true;
  document.getElementById("login-view").classList.add("hidden");
  document.getElementById("app-shell").classList.remove("hidden");
  switchTab(state.activeTab);
}

function switchTab(tabName) {
  state.activeTab = tabName;
  document.querySelectorAll(".nav-tab, .mobile-tab").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.tab === tabName);
  });
  document.querySelectorAll(".tab-panel").forEach((panel) => {
    panel.classList.toggle("active", panel.id === `tab-${tabName}`);
  });

  if (tabName === "gestion") loadGestion();
  if (tabName === "clientes") loadClientes();
  if (tabName === "facturas") loadFacturas();
  if (tabName === "finanzas") loadFinanzas();
}

/* ══════════════════════════════════════════════════════════════════
   PESTAÑA 1: GESTIÓN DE MENSAJEROS Y TURNERO
══════════════════════════════════════════════════════════════════ */
async function loadGestion() {
  await Promise.all([loadMensajeros(), loadTurnero()]);
}

async function loadMensajeros() {
  const q = document.getElementById("search-mensajeros").value.trim();
  state.mensajeros = await api(`/api/mensajeros?q=${encodeURIComponent(q)}`);
  renderMensajerosList();
  renderTurneroSelect();

  if (state.selectedMensajeroId) {
    const stillExists = state.mensajeros.some((m) => m.id === state.selectedMensajeroId);
    if (stillExists) {
      await selectMensajero(state.selectedMensajeroId);
    } else {
      state.selectedMensajeroId = null;
      document.getElementById("mensajero-empty").classList.remove("hidden");
      document.getElementById("mensajero-active").classList.add("hidden");
    }
  }
}

function renderMensajerosList() {
  const container = document.getElementById("mensajeros-list");
  if (!state.mensajeros.length) {
    container.innerHTML = `<p class="text-muted text-center">No hay mensajeros registrados.</p>`;
    return;
  }
  container.innerHTML = state.mensajeros
    .map((m) => {
      const isActive = m.id === state.selectedMensajeroId;
      const turnoBadge = m.turno_posicion ? `<span class="badge badge-green">Turno #${m.turno_posicion}</span>` : "";
      const estadoBadge =
        m.estado_trabajo === "descansando"
          ? `<span class="badge badge-amber">Descanso</span>`
          : `<span class="badge badge-blue">#${esc(m.identificativo)}</span>`;
      return `
        <div class="mensajero-item ${isActive ? "active" : ""}" data-id="${m.id}">
          <span class="mensajero-avatar">#${esc(m.identificativo)}</span>
          <div class="mensajero-item-body">
            <div class="m-item-top">
              <span>${esc(m.nombre)}</span>
              <div style="display:flex;gap:4px">${turnoBadge}${estadoBadge}</div>
            </div>
            <div class="m-item-sub">
              <span>Pendientes: <strong>${m.pendientes_count}</strong></span>
              <span>${fmtCOP(m.pendientes_total)}</span>
            </div>
          </div>
        </div>
      `;
    })
    .join("");

  container.querySelectorAll(".mensajero-item").forEach((el) => {
    el.onclick = async () => {
      await selectMensajero(Number(el.dataset.id));
      if (window.innerWidth <= 768) {
        document.getElementById("mensajero-active")?.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    };
  });
}

async function selectMensajero(id) {
  state.selectedMensajeroId = id;
  renderMensajerosList();
  const m = state.mensajeros.find((item) => item.id === id);
  if (!m) return;

  document.getElementById("mensajero-empty").classList.add("hidden");
  document.getElementById("mensajero-active").classList.remove("hidden");

  document.getElementById("sel-m-id").textContent = `#${m.identificativo}`;
  const estEl = document.getElementById("sel-m-estado");
  const isDescanso = m.estado_trabajo === "descansando";
  estEl.textContent = isDescanso ? "Descansando" : "Trabajando";
  estEl.className = `badge ${isDescanso ? "badge-amber" : "badge-green"}`;
  document.getElementById("sel-m-nombre").textContent = m.nombre;
  document.getElementById("sel-m-meta").textContent = `📞 ${m.telefono || "Sin teléfono"}${m.dias_descanso ? ` • Descanso: ${m.dias_descanso}` : ""}`;
  document.getElementById("sel-m-base-display").textContent = fmtCOP(m.base_actual);
  document.getElementById("input-base").value = m.base_actual || 0;

  const data = await api(`/api/mensajeros/${id}/servicios-pendientes?base=${encodeURIComponent(m.base_actual || 0)}`);
  state.serviciosPendientes = data.servicios;
  state.previewLiquidacion = data.preview;
  renderServiciosPendientes();
}

function renderServiciosPendientes() {
  const p = state.previewLiquidacion || {};
  document.getElementById("pendientes-count").textContent = state.serviciosPendientes.length;
  document.getElementById("prev-subtotal").textContent = fmtCOP(p.subtotal);
  document.getElementById("prev-comision").textContent = fmtCOP(p.comision);
  document.getElementById("prev-aseo").textContent = fmtCOP(p.aseo);
  document.getElementById("prev-bonos").textContent = fmtCOP(p.total_bonos);
  document.getElementById("prev-neto").textContent = fmtCOP(p.neto_mensajero);
  document.getElementById("btn-abrir-liquidacion").disabled = state.serviciosPendientes.length === 0;

  const tbody = document.getElementById("servicios-pendientes-body");
  if (!state.serviciosPendientes.length) {
    tbody.innerHTML = `<tr><td colspan="6" class="text-center text-muted">No hay servicios pendientes.</td></tr>`;
    return;
  }
  tbody.innerHTML = state.serviciosPendientes
    .map(
      (s) => `
      <tr>
        <td data-label="Fecha">${esc(fmtFechaMilitar(s.fecha))}</td>
        <td data-label="Cliente">${esc(s.cliente_nombre || "-")}</td>
        <td data-label="Descripción">${esc(s.descripcion || "-")}</td>
        <td data-label="Valor" class="text-right"><strong>${fmtCOP(s.valor)}</strong></td>
        <td data-label="Bono" class="text-right text-success">${fmtCOP(s.valor_bono || 0)}</td>
        <td data-label="Acciones" class="text-center">
          <button class="btn btn-outline btn-sm" onclick="editServicioModal(${s.id})" title="Editar">✏️</button>
          <button class="btn btn-danger-outline btn-sm" onclick="deleteServicio(${s.id})" title="Eliminar">🗑️</button>
        </td>
      </tr>
    `
    )
    .join("");
}

function openMensajeroModal(mensajero = null) {
  const isEdit = Boolean(mensajero);
  openModal(
    isEdit ? "Editar Mensajero" : "Nuevo Mensajero",
    `
    <form id="form-mensajero-modal" style="display:flex;flex-direction:column;gap:10px">
      <div class="form-group">
        <label>Nombre completo *</label>
        <input name="nombre" class="input" value="${esc(mensajero?.nombre || "")}" required />
      </div>
      <div class="form-group">
        <label>Teléfono</label>
        <input name="telefono" class="input" value="${esc(mensajero?.telefono || "")}" />
      </div>
      <div class="form-group">
        <label>Identificativo (#)</label>
        <input name="identificativo" type="number" class="input" value="${esc(mensajero?.identificativo ?? 0)}" />
      </div>
      <div class="form-group">
        <label>Estado de trabajo</label>
        <select name="estado_trabajo" class="input">
          <option value="trabajando" ${mensajero?.estado_trabajo !== "descansando" ? "selected" : ""}>Trabajando</option>
          <option value="descansando" ${mensajero?.estado_trabajo === "descansando" ? "selected" : ""}>Descansando</option>
        </select>
      </div>
      <div class="form-group">
        <label>Días de descanso</label>
        <input name="dias_descanso" class="input" placeholder="Ej: Domingo" value="${esc(mensajero?.dias_descanso || "")}" />
      </div>
      <div class="modal-actions">
        <button type="button" class="btn btn-outline" onclick="closeModal()">Cancelar</button>
        <button type="submit" class="btn btn-primary">${isEdit ? "Guardar Cambios" : "Crear Mensajero"}</button>
      </div>
    </form>
    `,
    (body) => {
      body.querySelector("#form-mensajero-modal").onsubmit = async (e) => {
        e.preventDefault();
        const fd = new FormData(e.target);
        const payload = {
          nombre: fd.get("nombre"),
          telefono: fd.get("telefono"),
          identificativo: Number(fd.get("identificativo") || 0),
          estado_trabajo: fd.get("estado_trabajo"),
          dias_descanso: fd.get("dias_descanso"),
        };
        try {
          if (isEdit) {
            const pwd = await promptPasswordIfNeeded("tab_gestion", "Autorizar edición");
            if (pwd === undefined) return;
            payload.password = pwd;
            await api(`/api/mensajeros/${mensajero.id}`, { method: "PUT", body: JSON.stringify(payload) });
            toast("Mensajero actualizado", "success");
          } else {
            const res = await api("/api/mensajeros", { method: "POST", body: JSON.stringify(payload) });
            state.selectedMensajeroId = res.id;
            toast("Mensajero creado", "success");
          }
          closeModal();
          await loadGestion();
        } catch (err) {
          toast(err.message, "error");
        }
      };
    }
  );
}

window.editServicioModal = function (id) {
  const s = state.serviciosPendientes.find((item) => item.id === id);
  if (!s) return;
  openModal(
    "Editar Servicio",
    `
    <form id="form-edit-srv" style="display:flex;flex-direction:column;gap:10px">
      <div class="form-group">
        <label>Valor ($)</label>
        <input name="valor" type="number" min="0" step="500" class="input" value="${s.valor}" required />
      </div>
      <div class="form-group">
        <label>Cliente</label>
        <input name="cliente_nombre" class="input" value="${esc(s.cliente_nombre || "")}" />
      </div>
      <div class="form-group">
        <label>Descripción</label>
        <input name="descripcion" class="input" value="${esc(s.descripcion || "")}" />
      </div>
      <div class="form-group">
        <label>Bono ($)</label>
        <input name="valor_bono" type="number" min="0" step="500" class="input" value="${s.valor_bono || 0}" />
      </div>
      <div class="modal-actions">
        <button type="button" class="btn btn-outline" onclick="closeModal()">Cancelar</button>
        <button type="submit" class="btn btn-primary">Guardar</button>
      </div>
    </form>
    `,
    (body) => {
      body.querySelector("#form-edit-srv").onsubmit = async (e) => {
        e.preventDefault();
        const pwd = await promptPasswordIfNeeded("tab_gestion", "Autorizar edición de servicio");
        if (pwd === undefined) return;
        const fd = new FormData(e.target);
        const bono = Number(fd.get("valor_bono") || 0);
        try {
          await api(`/api/servicios/${id}`, {
            method: "PUT",
            body: JSON.stringify({
              valor: Number(fd.get("valor")),
              cliente_nombre: fd.get("cliente_nombre") || null,
              descripcion: fd.get("descripcion") || "",
              es_bono: bono > 0 ? 1 : 0,
              valor_bono: bono,
              password: pwd,
            }),
          });
          closeModal();
          toast("Servicio actualizado", "success");
          await loadMensajeros();
        } catch (err) {
          toast(err.message, "error");
        }
      };
    }
  );
};

window.deleteServicio = async function (id) {
  const pwd = await promptPasswordIfNeeded("tab_gestion", "Autorizar eliminación de servicio");
  if (pwd === undefined) return;
  const ok = await confirmDialog("Eliminar Servicio", "¿Deseas eliminar este servicio pendiente?", "Eliminar");
  if (!ok) return;
  try {
    const q = pwd ? `?password=${encodeURIComponent(pwd)}` : "";
    await api(`/api/servicios/${id}${q}`, { method: "DELETE" });
    toast("Servicio eliminado", "success");
    await loadMensajeros();
  } catch (err) {
    toast(err.message, "error");
  }
};

function openLiquidacionModal() {
  const m = state.mensajeros.find((x) => x.id === state.selectedMensajeroId);
  const p = state.previewLiquidacion;
  if (!m || !p) return;
  openModal(
    `Confirmar Liquidación — ${m.nombre}`,
    `
    <div class="modal-section">
      <div style="display:flex;justify-content:space-between"><span>Servicios (${p.cantidad_servicios}):</span><strong>${fmtCOP(p.subtotal)}</strong></div>
      <div style="display:flex;justify-content:space-between"><span>Comisión Empresa (${p.porcentaje_empresa}%):</span><strong class="text-danger">- ${fmtCOP(p.comision)}</strong></div>
      <div style="display:flex;justify-content:space-between"><span>Descuento Aseo (${p.dias_unicos} día(s)):</span><strong class="text-danger">- ${fmtCOP(p.aseo)}</strong></div>
      <div style="display:flex;justify-content:space-between"><span>Total Bonos:</span><strong class="text-success">+ ${fmtCOP(p.total_bonos)}</strong></div>
      <hr style="border:none;border-top:1px solid var(--border);margin:4px 0" />
      <div style="display:flex;justify-content:space-between;font-size:1.05rem"><span>Neto Mensajero:</span><strong class="text-blue">${fmtCOP(p.neto_mensajero)}</strong></div>
      <div style="display:flex;justify-content:space-between"><span>Base prestada registrada:</span><strong>${fmtCOP(p.base)}</strong></div>
      <div style="display:flex;justify-content:space-between"><span>Ganancia Neta Empresa:</span><strong class="text-success">${fmtCOP(p.ganancia_empresa)}</strong></div>
    </div>
    <label style="display:flex;align-items:center;gap:8px;font-size:0.9rem">
      <input type="checkbox" id="liq-quitar-turno" checked />
      Retirar mensajero del turnero FIFO al liquidar
    </label>
    <div class="modal-actions">
      <button class="btn btn-outline" onclick="closeModal()">Cancelar</button>
      <button id="btn-confirmar-liq" class="btn btn-success">✅ Ejecutar Liquidación</button>
    </div>
    `,
    (body) => {
      body.querySelector("#btn-confirmar-liq").onclick = async () => {
        const quitar = body.querySelector("#liq-quitar-turno").checked;
        try {
          await api("/api/liquidaciones", {
            method: "POST",
            body: JSON.stringify({
              mensajero_id: m.id,
              base: m.base_actual || 0,
              quitar_de_turno: quitar,
            }),
          });
          closeModal();
          toast("Liquidación registrada con éxito", "success");
          await loadGestion();
        } catch (err) {
          toast(err.message, "error");
        }
      };
    }
  );
}

/* ── Turnero FIFO ── */
async function loadTurnero() {
  state.turnero = await api("/api/turnero");
  const list = document.getElementById("turnero-list");
  if (!state.turnero.length) {
    list.innerHTML = `<p class="text-muted text-center">La cola de turnos está vacía.</p>`;
    return;
  }
  list.innerHTML = state.turnero
    .map(
      (t, idx) => `
      <div class="turnero-item ${idx === 0 ? "first" : ""}">
        <span class="turnero-pos">${idx + 1}</span>
        <div class="turnero-info">
          <strong>${esc(t.nombre)}</strong>
          <small>${esc(fmtFechaMilitar(t.fecha_entrada).slice(11, 16))}</small>
        </div>
        <div class="turnero-actions">
          <button class="btn btn-outline btn-sm" onclick="avanzarTurno(${t.mensajero_id})" title="Despachar / mover al final">⏭️</button>
          <button class="btn btn-danger-outline btn-sm" onclick="quitarTurno(${t.mensajero_id})" title="Quitar">✕</button>
        </div>
      </div>
    `
    )
    .join("");
}

function renderTurneroSelect() {
  const select = document.getElementById("turnero-select");
  const current = select.value;
  select.innerHTML =
    `<option value="">Seleccionar mensajero...</option>` +
    state.mensajeros.map((m) => `<option value="${m.id}">${esc(m.nombre)} (#${m.identificativo})</option>`).join("");
  if (current) select.value = current;
}

window.avanzarTurno = async (id) => {
  await api(`/api/turnero/${id}/avanzar`, { method: "POST" });
  await loadGestion();
};

window.quitarTurno = async (id) => {
  await api(`/api/turnero/${id}`, { method: "DELETE" });
  await loadGestion();
};

/* ══════════════════════════════════════════════════════════════════
   PESTAÑA 2: CLIENTES Y GRUPOS
══════════════════════════════════════════════════════════════════ */
async function loadClientes() {
  const q = document.getElementById("search-clientes").value.trim();
  const [clientes, grupos] = await Promise.all([
    state.clientesGrupoId
      ? api(`/api/grupos/${state.clientesGrupoId}/clientes`)
      : api(`/api/clientes?q=${encodeURIComponent(q)}&filtro=${encodeURIComponent(state.clientesFiltro)}`),
    api("/api/grupos"),
  ]);
  state.grupos = grupos;
  state.clientes = q && state.clientesGrupoId
    ? clientes.filter((c) => c.nombre.toLowerCase().includes(q.toLowerCase()))
    : clientes;

  const select = document.getElementById("filter-grupo-clientes");
  select.innerHTML =
    `<option value="">Todos los grupos</option>` +
    grupos.map((g) => `<option value="${g.id}" ${String(g.id) === String(state.clientesGrupoId) ? "selected" : ""}>${esc(g.nombre)}</option>`).join("");

  document.getElementById("clientes-count-badge").textContent = `${state.clientes.length} clientes`;
  const grid = document.getElementById("clientes-grid");
  if (!state.clientes.length) {
    grid.innerHTML = `<div class="card empty-state" style="grid-column:1/-1"><p>No se encontraron clientes para este filtro.</p></div>`;
    return;
  }
  grid.innerHTML = state.clientes
    .map(
      (c) => `
      <article class="cliente-card">
        <h3>${esc(c.nombre)}</h3>
        <div class="cliente-meta">
          <span>📍 ${esc(c.direccion || "Sin dirección")}</span>
          <span>📞 ${esc(c.telefono || "Sin teléfono")}</span>
        </div>
        <div class="cliente-stats">
          <div><span>Servicios</span><strong>${c.total_servicios || 0}</strong></div>
          <div><span>Último</span><strong>${esc(fmtFechaMilitar(c.ultima_fecha).slice(0, 10))}</strong></div>
        </div>
        <div class="cliente-actions">
          <button class="btn btn-outline btn-sm" onclick="openClienteModal(${c.id})">✏️ Editar</button>
          <button class="btn btn-danger-outline btn-sm" onclick="deleteCliente(${c.id})">🗑️ Eliminar</button>
        </div>
      </article>
    `
    )
    .join("");
}

window.openClienteModal = function (id = null) {
  const cliente = id ? state.clientes.find((c) => c.id === id) : null;
  const isEdit = Boolean(cliente);
  openModal(
    isEdit ? "Editar Cliente" : "Nuevo Cliente",
    `
    <form id="form-cliente-modal" style="display:flex;flex-direction:column;gap:10px">
      <div class="form-group">
        <label>Nombre *</label>
        <input name="nombre" class="input" value="${esc(cliente?.nombre || "")}" required />
      </div>
      <div class="form-group">
        <label>Dirección</label>
        <input name="direccion" class="input" value="${esc(cliente?.direccion || "")}" />
      </div>
      <div class="form-group">
        <label>Teléfono</label>
        <input name="telefono" class="input" value="${esc(cliente?.telefono || "")}" />
      </div>
      <div class="modal-actions">
        <button type="button" class="btn btn-outline" onclick="closeModal()">Cancelar</button>
        <button type="submit" class="btn btn-orange">${isEdit ? "Guardar" : "Crear Cliente"}</button>
      </div>
    </form>
    `,
    (body) => {
      body.querySelector("#form-cliente-modal").onsubmit = async (e) => {
        e.preventDefault();
        const fd = new FormData(e.target);
        const payload = {
          nombre: fd.get("nombre"),
          direccion: fd.get("direccion"),
          telefono: fd.get("telefono"),
        };
        try {
          if (isEdit) {
            const pwd = await promptPasswordIfNeeded("tab_clientes", "Autorizar edición de cliente");
            if (pwd === undefined) return;
            payload.password = pwd;
            await api(`/api/clientes/${cliente.id}`, { method: "PUT", body: JSON.stringify(payload) });
            toast("Cliente actualizado", "success");
          } else {
            await api("/api/clientes", { method: "POST", body: JSON.stringify(payload) });
            toast("Cliente creado", "success");
          }
          closeModal();
          await loadClientes();
        } catch (err) {
          toast(err.message, "error");
        }
      };
    }
  );
};

window.deleteCliente = async function (id) {
  const pwd = await promptPasswordIfNeeded("tab_clientes", "Autorizar eliminación de cliente");
  if (pwd === undefined) return;
  const ok = await confirmDialog("Eliminar Cliente", "¿Deseas eliminar este cliente del directorio?", "Eliminar");
  if (!ok) return;
  try {
    const q = pwd ? `?password=${encodeURIComponent(pwd)}` : "";
    await api(`/api/clientes/${id}${q}`, { method: "DELETE" });
    toast("Cliente eliminado", "success");
    await loadClientes();
  } catch (err) {
    toast(err.message, "error");
  }
};

function openGruposModal() {
  openModal(
    "🏷️ Grupos de Clientes",
    `
    <form id="form-nuevo-grupo" style="display:flex;gap:8px">
      <input id="nuevo-grupo-nombre" class="input" placeholder="Nombre del nuevo grupo..." required />
      <button type="submit" class="btn btn-orange">Crear</button>
    </form>
    <div id="grupos-modal-list" style="display:flex;flex-direction:column;gap:8px"></div>
    `,
    async (body) => {
      const renderGrupos = async () => {
        const grupos = await api("/api/grupos");
        const container = body.querySelector("#grupos-modal-list");
        if (!grupos.length) {
          container.innerHTML = `<p class="text-muted text-center">No hay grupos creados.</p>`;
          return;
        }
        container.innerHTML = grupos
          .map(
            (g) => `
            <div class="modal-section" style="flex-direction:row;align-items:center;justify-content:space-between">
              <strong>${esc(g.nombre)}</strong>
              <div style="display:flex;gap:6px">
                <button class="btn btn-outline btn-sm" onclick="manageGrupoClientes(${g.id}, '${esc(g.nombre)}')">Miembros</button>
                <button class="btn btn-danger-outline btn-sm" onclick="deleteGrupo(${g.id})">🗑️</button>
              </div>
            </div>
          `
          )
          .join("");
      };
      body.querySelector("#form-nuevo-grupo").onsubmit = async (e) => {
        e.preventDefault();
        const input = body.querySelector("#nuevo-grupo-nombre");
        try {
          await api("/api/grupos", { method: "POST", body: JSON.stringify({ nombre: input.value }) });
          input.value = "";
          await renderGrupos();
          await loadClientes();
        } catch (err) {
          toast(err.message, "error");
        }
      };
      await renderGrupos();
    }
  );
}

window.manageGrupoClientes = async function (grupoId, nombre) {
  const [todos, miembros] = await Promise.all([
    api("/api/clientes?filtro=todo"),
    api(`/api/grupos/${grupoId}/clientes`),
  ]);
  const miembroIds = new Set(miembros.map((m) => m.id));
  openModal(
    `Miembros de ${nombre}`,
    `
    <div style="display:flex;flex-direction:column;gap:6px;max-height:55dvh;overflow-y:auto">
      ${todos
        .map(
          (c) => `
          <label style="display:flex;align-items:center;gap:8px;padding:6px;border:1px solid var(--border);border-radius:6px">
            <input type="checkbox" data-cid="${c.id}" ${miembroIds.has(c.id) ? "checked" : ""} />
            <span>${esc(c.nombre)}</span>
          </label>
        `
        )
        .join("")}
    </div>
    `,
    (body) => {
      body.querySelectorAll("input[type=checkbox]").forEach((cb) => {
        cb.onchange = async () => {
          const cid = cb.dataset.cid;
          if (cb.checked) {
            await api(`/api/grupos/${grupoId}/clientes/${cid}`, { method: "POST" });
          } else {
            await api(`/api/grupos/${grupoId}/clientes/${cid}`, { method: "DELETE" });
          }
          await loadClientes();
        };
      });
    }
  );
};

window.deleteGrupo = async function (grupoId) {
  const pwd = await promptPasswordIfNeeded("tab_clientes", "Autorizar eliminación de grupo");
  if (pwd === undefined) return;
  const q = pwd ? `?password=${encodeURIComponent(pwd)}` : "";
  await api(`/api/grupos/${grupoId}${q}`, { method: "DELETE" });
  closeModal();
  await loadClientes();
  toast("Grupo eliminado", "success");
};

/* ══════════════════════════════════════════════════════════════════
   PESTAÑA 3: FACTURAS E INFORMES
══════════════════════════════════════════════════════════════════ */
async function loadFacturas() {
  const rows = await api(`/api/liquidaciones?filtro=${encodeURIComponent(state.facturasFiltro)}`);
  const totalSub = rows.reduce((acc, l) => acc + Number(l.subtotal_servicios || 0), 0);
  const totalCom = rows.reduce((acc, l) => acc + Number(l.comision_empresa || 0), 0);
  document.getElementById("fac-kpi-count").textContent = rows.length;
  document.getElementById("fac-kpi-subtotal").textContent = fmtCOP(totalSub);
  document.getElementById("fac-kpi-comision").textContent = fmtCOP(totalCom);

  const tbody = document.getElementById("facturas-body");
  if (!rows.length) {
    tbody.innerHTML = `<tr><td colspan="9" class="text-center text-muted">No hay liquidaciones para este periodo.</td></tr>`;
    return;
  }
  tbody.innerHTML = rows
    .map(
      (l) => `
      <tr>
        <td data-label="Fecha">${esc(fmtFechaMilitar(l.fecha))}</td>
        <td data-label="Mensajero"><strong>${esc(l.mensajero_nombre || "-")}</strong></td>
        <td data-label="Servicios" class="text-center">${l.num_servicios || 0}</td>
        <td data-label="Subtotal" class="text-right">${fmtCOP(l.subtotal_servicios)}</td>
        <td data-label="Comisión" class="text-right text-success">${fmtCOP(l.comision_empresa)}</td>
        <td data-label="Aseo" class="text-right">${fmtCOP(l.descuento_aseo)}</td>
        <td data-label="Bonos" class="text-right text-danger">${fmtCOP(l.total_bonos)}</td>
        <td data-label="Neto Mensajero" class="text-right"><strong>${fmtCOP(l.neto_mensajero)}</strong></td>
        <td data-label="Acciones" class="text-center">
          <button class="btn btn-outline btn-sm" onclick="verDetalleLiquidacion(${l.id})" title="Ver servicios">👁️</button>
          <button class="btn btn-danger-outline btn-sm" onclick="eliminarLiquidacion(${l.id})" title="Revertir liquidación">🗑️</button>
        </td>
      </tr>
    `
    )
    .join("");
}

window.verDetalleLiquidacion = async function (id) {
  const servicios = await api(`/api/liquidaciones/${id}/servicios`);
  openModal(
    `Servicios de Liquidación #${id}`,
    `
    <div class="table-responsive">
      <table class="data-table" style="min-width:420px">
        <thead>
          <tr><th>Fecha</th><th>Cliente</th><th>Descripción</th><th class="text-right">Valor</th><th class="text-right">Bono</th></tr>
        </thead>
        <tbody>
          ${servicios
            .map(
              (s) => `
              <tr>
                <td data-label="Fecha">${esc(fmtFechaMilitar(s.fecha))}</td>
                <td data-label="Cliente">${esc(s.cliente_nombre || "-")}</td>
                <td data-label="Descripción">${esc(s.descripcion || "-")}</td>
                <td data-label="Valor" class="text-right">${fmtCOP(s.valor)}</td>
                <td data-label="Bono" class="text-right text-success">${fmtCOP(s.valor_bono || 0)}</td>
              </tr>
            `
            )
            .join("")}
        </tbody>
      </table>
    </div>
    `
  );
};

window.eliminarLiquidacion = async function (id) {
  const pwd = await promptPasswordIfNeeded("operativa", "Autorizar reversión de liquidación");
  if (pwd === undefined) return;
  const ok = await confirmDialog("Revertir Liquidación", "¿Revertir esta liquidación? Los servicios volverán a estado pendiente.", "Revertir");
  if (!ok) return;
  try {
    await api(`/api/liquidaciones/${id}?password=${encodeURIComponent(pwd || "")}`, { method: "DELETE" });
    toast("Liquidación revertida", "success");
    await loadFacturas();
  } catch (err) {
    toast(err.message, "error");
  }
};

/* ══════════════════════════════════════════════════════════════════
   PESTAÑA 4: FINANZAS (INGRESOS Y GASTOS)
══════════════════════════════════════════════════════════════════ */
async function loadFinanzas() {
  const data = await api(`/api/finanzas?filtro=${encodeURIComponent(state.finanzasFiltro)}`);
  document.getElementById("kpi-ingresos").textContent = fmtCOP(data.ingresos);
  document.getElementById("kpi-gastos").textContent = fmtCOP(data.gastos_total);
  const balEl = document.getElementById("kpi-balance");
  const balCard = document.getElementById("kpi-balance-card");
  balEl.textContent = fmtCOP(data.balance_neto);
  balCard.className = `card kpi-card ${data.balance_neto < 0 ? "kpi-danger" : "kpi-info"}`;

  const sumCom = data.liquidaciones.reduce((a, l) => a + Number(l.comision_empresa || 0), 0);
  const sumAseo = data.liquidaciones.reduce((a, l) => a + Number(l.descuento_aseo || 0), 0);
  const sumBonos = data.liquidaciones.reduce((a, l) => a + Number(l.total_bonos || 0), 0);
  document.getElementById("fin-desg-comision").textContent = fmtCOP(sumCom);
  document.getElementById("fin-desg-aseo").textContent = fmtCOP(sumAseo);
  document.getElementById("fin-desg-bonos").textContent = `-${fmtCOP(sumBonos)}`;
  document.getElementById("fin-desg-total").textContent = fmtCOP(data.ingresos);

  const gastosBody = document.getElementById("gastos-body");
  gastosBody.innerHTML = data.gastos.length
    ? data.gastos
        .map(
          (g) => `
          <tr>
            <td data-label="Fecha">${esc(fmtFechaMilitar(g.fecha))}</td>
            <td data-label="Descripción">${esc(g.descripcion)}</td>
            <td data-label="Monto" class="text-right text-danger"><strong>${fmtCOP(g.monto)}</strong></td>
            <td data-label="Acción" class="text-center">
              <button class="btn btn-danger-outline btn-sm" onclick="eliminarGasto(${g.id})">🗑️</button>
            </td>
          </tr>
        `
        )
        .join("")
    : `<tr><td colspan="4" class="text-center text-muted">Sin gastos en este periodo.</td></tr>`;

  const liqBody = document.getElementById("finanzas-liq-body");
  liqBody.innerHTML = data.liquidaciones.length
    ? data.liquidaciones
        .map((l) => {
          const ingreso = (l.comision_empresa || 0) + (l.descuento_aseo || 0) - (l.total_bonos || 0);
          return `
            <tr>
              <td data-label="Fecha">${esc(fmtFechaMilitar(l.fecha))}</td>
              <td data-label="Mensajero">${esc(l.mensajero_nombre || "-")}</td>
              <td data-label="Comisión" class="text-right">${fmtCOP(l.comision_empresa)}</td>
              <td data-label="Aseo" class="text-right">${fmtCOP(l.descuento_aseo)}</td>
              <td data-label="Bonos" class="text-right text-danger">${fmtCOP(l.total_bonos)}</td>
              <td data-label="Ingreso Neto" class="text-right text-success"><strong>${fmtCOP(ingreso)}</strong></td>
            </tr>
          `;
        })
        .join("")
    : `<tr><td colspan="6" class="text-center text-muted">Sin liquidaciones en este periodo.</td></tr>`;
}

function openGastoModal() {
  openModal(
    "Registrar Gasto Operativo",
    `
    <form id="form-gasto-modal" style="display:flex;flex-direction:column;gap:10px">
      <div class="form-group">
        <label>Descripción *</label>
        <input name="descripcion" class="input" placeholder="Ej: Papelería, servicios..." required />
      </div>
      <div class="form-group">
        <label>Monto ($) *</label>
        <input name="monto" type="number" min="1" step="100" class="input" required />
      </div>
      <div class="modal-actions">
        <button type="button" class="btn btn-outline" onclick="closeModal()">Cancelar</button>
        <button type="submit" class="btn btn-danger">Guardar Gasto</button>
      </div>
    </form>
    `,
    (body) => {
      body.querySelector("#form-gasto-modal").onsubmit = async (e) => {
        e.preventDefault();
        const fd = new FormData(e.target);
        try {
          await api("/api/gastos", {
            method: "POST",
            body: JSON.stringify({
              descripcion: fd.get("descripcion"),
              monto: Number(fd.get("monto")),
            }),
          });
          closeModal();
          toast("Gasto registrado", "success");
          await loadFinanzas();
        } catch (err) {
          toast(err.message, "error");
        }
      };
    }
  );
}

window.eliminarGasto = async function (id) {
  const pwd = await promptPasswordIfNeeded("operativa", "Autorizar eliminación de gasto");
  if (pwd === undefined) return;
  const ok = await confirmDialog("Eliminar Gasto", "¿Deseas eliminar este gasto operativo?", "Eliminar");
  if (!ok) return;
  try {
    await api(`/api/gastos/${id}?password=${encodeURIComponent(pwd || "")}`, { method: "DELETE" });
    toast("Gasto eliminado", "success");
    await loadFinanzas();
  } catch (err) {
    toast(err.message, "error");
  }
};

/* ══════════════════════════════════════════════════════════════════
   CONFIGURACIÓN DE SEGURIDAD Y PARÁMETROS
══════════════════════════════════════════════════════════════════ */
async function openConfigModal() {
  const authOp = await promptPasswordIfNeeded("operativa", "Acceso a Configuración");
  if (authOp === undefined) return;
  const cfg = await api("/api/config");

  openModal(
    "⚙️ Configuración de Seguridad y Negocio",
    `
    <div class="modal-section">
      <h4>📈 Parámetros Operativos</h4>
      <div class="form-group">
        <label>Porcentaje Empresa (%)</label>
        <input id="cfg-pct" type="number" min="0" max="100" class="input" value="${cfg.porcentaje_empresa}" />
      </div>
      <div class="form-group">
        <label>Valor Aseo Diario ($)</label>
        <input id="cfg-aseo" type="number" min="0" step="100" class="input" value="${cfg.valor_aseo}" />
      </div>
      <button id="cfg-save-params" class="btn btn-success btn-sm">Guardar Parámetros</button>
    </div>

    <div class="modal-section">
      <h4>🔑 Cambiar Contraseña de Inicio / Operativa</h4>
      <select id="cfg-pwd-tipo" class="input">
        <option value="login">Contraseña de Inicio (Login)</option>
        <option value="operativa">Contraseña Operativa</option>
      </select>
      <input id="cfg-pwd-actual" type="password" class="input" placeholder="Contraseña actual" />
      <input id="cfg-pwd-nueva" type="password" class="input" placeholder="Nueva contraseña (mín. 4 caracteres)" />
      <input id="cfg-pwd-conf" type="password" class="input" placeholder="Confirmar nueva" />
      <button id="cfg-save-pwd" class="btn btn-primary btn-sm">Actualizar Contraseña</button>
    </div>

    <div class="modal-section">
      <h4>🔒 Bloqueo por Pestaña (dejar vacío para quitar)</h4>
      <select id="cfg-tab-key" class="input">
        <option value="tab_gestion">Gestión (${cfg.tab_locks.tab_gestion ? "Protegida" : "Libre"})</option>
        <option value="tab_clientes">Clientes (${cfg.tab_locks.tab_clientes ? "Protegida" : "Libre"})</option>
        <option value="tab_facturas">Facturas (${cfg.tab_locks.tab_facturas ? "Protegida" : "Libre"})</option>
        <option value="tab_finanzas">Finanzas (${cfg.tab_locks.tab_finanzas ? "Protegida" : "Libre"})</option>
      </select>
      <input id="cfg-tab-pwd" type="password" class="input" placeholder="Nueva clave (o vacío para desactivar)" />
      <button id="cfg-save-tab-pwd" class="btn btn-outline btn-sm">Guardar Clave de Pestaña</button>
    </div>
    `,
    (body) => {
      body.querySelector("#cfg-save-params").onclick = async () => {
        try {
          await api("/api/config/parametros", {
            method: "PUT",
            body: JSON.stringify({
              porcentaje_empresa: Number(body.querySelector("#cfg-pct").value),
              valor_aseo: Number(body.querySelector("#cfg-aseo").value),
              auth_operativa: authOp,
            }),
          });
          toast("Parámetros actualizados", "success");
          if (state.selectedMensajeroId) await selectMensajero(state.selectedMensajeroId);
        } catch (err) {
          toast(err.message, "error");
        }
      };

      body.querySelector("#cfg-save-pwd").onclick = async () => {
        const nueva = body.querySelector("#cfg-pwd-nueva").value;
        const conf = body.querySelector("#cfg-pwd-conf").value;
        if (nueva !== conf) return toast("Las contraseñas no coinciden", "warning");
        try {
          await api("/api/config/password", {
            method: "POST",
            body: JSON.stringify({
              tipo: body.querySelector("#cfg-pwd-tipo").value,
              actual: body.querySelector("#cfg-pwd-actual").value,
              nueva,
            }),
          });
          toast("Contraseña actualizada", "success");
          body.querySelector("#cfg-pwd-actual").value = "";
          body.querySelector("#cfg-pwd-nueva").value = "";
          body.querySelector("#cfg-pwd-conf").value = "";
        } catch (err) {
          toast(err.message, "error");
        }
      };

      body.querySelector("#cfg-save-tab-pwd").onclick = async () => {
        try {
          const res = await api("/api/config/password", {
            method: "POST",
            body: JSON.stringify({
              tipo: body.querySelector("#cfg-tab-key").value,
              nueva: body.querySelector("#cfg-tab-pwd").value,
              auth_operativa: authOp,
            }),
          });
          state.tabLocks = res.tab_locks || state.tabLocks;
          toast("Clave de pestaña actualizada", "success");
          body.querySelector("#cfg-tab-pwd").value = "";
        } catch (err) {
          toast(err.message, "error");
        }
      };
    }
  );
}

/* ══════════════════════════════════════════════════════════════════
   INICIALIZACIÓN DE EVENTOS
══════════════════════════════════════════════════════════════════ */
document.addEventListener("DOMContentLoaded", async () => {
  applyTheme(localStorage.getItem("mensajeria_theme") || "light");
  startClock();

  document.getElementById("btn-theme-toggle").onclick = () => {
    const current = document.documentElement.getAttribute("data-theme") || "light";
    applyTheme(current === "dark" ? "light" : "dark");
  };

  // Cerrar modal con Escape o botón X
  document.getElementById("modal-close").onclick = closeModal;
  document.getElementById("modal-backdrop").onclick = (e) => {
    if (e.target.id === "modal-backdrop") closeModal();
  };
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeModal();
  });

  // Toggle visibilidad de contraseña en Login
  const loginPwdInput = document.getElementById("login-password");
  document.getElementById("toggle-login-pwd").onclick = () => {
    const isHidden = loginPwdInput.type === "password";
    loginPwdInput.type = isHidden ? "text" : "password";
  };

  // Login
  document.getElementById("login-form").onsubmit = async (e) => {
    e.preventDefault();
    const submitBtn = document.getElementById("login-submit");
    await withLoading(submitBtn, async () => {
      try {
        const res = await api("/api/auth/login", {
          method: "POST",
          body: JSON.stringify({ password: loginPwdInput.value }),
        });
        loginPwdInput.value = "";
        loginPwdInput.type = "password";
        state.tabLocks = res.tab_locks || {};
        showApp();
      } catch (err) {
        toast(err.message, "error");
        loginPwdInput.value = "";
        loginPwdInput.focus();
      }
    });
  };

  // Logout & Config
  document.getElementById("btn-logout").onclick = async () => {
    await api("/api/auth/logout", { method: "POST" });
    showLogin();
  };
  document.getElementById("btn-open-config").onclick = openConfigModal;

  // Navegación
  document.querySelectorAll(".nav-tab, .mobile-tab").forEach((btn) => {
    btn.onclick = () => switchTab(btn.dataset.tab);
  });

  // Gestión: Mensajeros & Servicios
  document.getElementById("search-mensajeros").oninput = debounce(loadMensajeros, 200);
  document.getElementById("btn-nuevo-mensajero").onclick = () => openMensajeroModal(null);
  document.getElementById("btn-volver-mensajeros").onclick = () => {
    document.querySelector(".panel-mensajeros")?.scrollIntoView({ behavior: "smooth", block: "start" });
  };
  document.getElementById("btn-encolar-seleccionado").onclick = async () => {
    if (!state.selectedMensajeroId) return;
    await api(`/api/turnero/${state.selectedMensajeroId}`, { method: "POST" });
    toast("Mensajero agregado al turnero FIFO", "success");
    await loadGestion();
  };
  document.getElementById("btn-editar-mensajero").onclick = () => {
    const m = state.mensajeros.find((x) => x.id === state.selectedMensajeroId);
    if (m) openMensajeroModal(m);
  };
  document.getElementById("btn-eliminar-mensajero").onclick = async () => {
    if (!state.selectedMensajeroId) return;
    const pwd = await promptPasswordIfNeeded("tab_gestion", "Autorizar eliminación");
    if (pwd === undefined) return;
    const ok = await confirmDialog("Eliminar Mensajero", "¿Eliminar mensajero y todos sus servicios asociados?", "Eliminar");
    if (!ok) return;
    const q = pwd ? `?password=${encodeURIComponent(pwd)}` : "";
    await api(`/api/mensajeros/${state.selectedMensajeroId}${q}`, { method: "DELETE" });
    state.selectedMensajeroId = null;
    toast("Mensajero eliminado", "success");
    await loadGestion();
  };

  // Chips de valor rápido para servicio
  document.querySelectorAll("[data-srv-valor]").forEach((chip) => {
    chip.onclick = () => {
      document.getElementById("srv-valor").value = chip.dataset.srvValor;
      document.querySelectorAll("[data-srv-valor]").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
    };
  });

  document.getElementById("form-base").onsubmit = async (e) => {
    e.preventDefault();
    if (!state.selectedMensajeroId) return;
    const base = Number(document.getElementById("input-base").value || 0);
    await api(`/api/mensajeros/${state.selectedMensajeroId}/base`, {
      method: "PATCH",
      body: JSON.stringify({ base }),
    });
    toast("Base actualizada", "success");
    await loadMensajeros();
  };

  // Autocompletado de clientes en servicio
  const srvClienteInput = document.getElementById("srv-cliente");
  const sugBox = document.getElementById("srv-cliente-sugerencias");
  srvClienteInput.oninput = debounce(async () => {
    const q = srvClienteInput.value.trim();
    if (!q) return sugBox.classList.add("hidden");
    const items = await api(`/api/clientes/sugerir?q=${encodeURIComponent(q)}`);
    if (!items.length) return sugBox.classList.add("hidden");
    sugBox.innerHTML = items.map((n) => `<div class="autocomplete-item">${esc(n)}</div>`).join("");
    sugBox.classList.remove("hidden");
    sugBox.querySelectorAll(".autocomplete-item").forEach((el) => {
      el.onclick = () => {
        srvClienteInput.value = el.textContent;
        sugBox.classList.add("hidden");
      };
    });
  }, 180);
  document.addEventListener("click", (e) => {
    if (!e.target.closest(".autocomplete-wrap")) sugBox.classList.add("hidden");
  });

  document.getElementById("form-servicio").onsubmit = async (e) => {
    e.preventDefault();
    if (!state.selectedMensajeroId) return;
    const btn = document.getElementById("btn-submit-servicio");
    await withLoading(btn, async () => {
      const bono = Number(document.getElementById("srv-bono").value || 0);
      await api("/api/servicios", {
        method: "POST",
        body: JSON.stringify({
          mensajero_id: state.selectedMensajeroId,
          valor: Number(document.getElementById("srv-valor").value || 0),
          cliente_nombre: srvClienteInput.value.trim() || null,
          descripcion: document.getElementById("srv-desc").value.trim(),
          es_bono: bono > 0 ? 1 : 0,
          valor_bono: bono,
        }),
      });
      srvClienteInput.value = "";
      document.getElementById("srv-desc").value = "";
      document.getElementById("srv-bono").value = "0";
      toast("Servicio registrado", "success");
      await loadMensajeros();
    });
  };

  document.getElementById("btn-abrir-liquidacion").onclick = openLiquidacionModal;

  // Turnero
  document.getElementById("btn-agregar-turno").onclick = async () => {
    const id = document.getElementById("turnero-select").value;
    if (!id) return;
    await api(`/api/turnero/${id}`, { method: "POST" });
    await loadGestion();
  };
  document.getElementById("btn-limpiar-turnero").onclick = async () => {
    const ok = await confirmDialog("Vaciar Turnero", "¿Deseas vaciar toda la cola de turnos FIFO?", "Vaciar Cola");
    if (!ok) return;
    await api("/api/turnero", { method: "DELETE" });
    await loadGestion();
  };

  // Clientes
  document.getElementById("search-clientes").oninput = debounce(loadClientes, 200);
  document.getElementById("btn-nuevo-cliente").onclick = () => openClienteModal(null);
  document.getElementById("btn-gestionar-grupos").onclick = openGruposModal;
  document.getElementById("filter-grupo-clientes").onchange = (e) => {
    state.clientesGrupoId = e.target.value;
    loadClientes();
  };
  document.querySelectorAll('[data-filter-group="clientes"] .pill').forEach((btn) => {
    btn.onclick = () => {
      document.querySelectorAll('[data-filter-group="clientes"] .pill').forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.clientesFiltro = btn.dataset.filtro;
      state.clientesGrupoId = "";
      loadClientes();
    };
  });

  // Facturas
  document.querySelectorAll('[data-filter-group="facturas"] .pill').forEach((btn) => {
    btn.onclick = () => {
      document.querySelectorAll('[data-filter-group="facturas"] .pill').forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.facturasFiltro = btn.dataset.filtro;
      sincronizarInputsFecha(state.facturasFiltro, "facturas");
      loadFacturas();
    };
  });
  document.getElementById("btn-facturas-rango").onclick = () => {
    const d1 = document.getElementById("facturas-desde").value;
    const d2 = document.getElementById("facturas-hasta").value;
    if (!d1 || !d2) return toast("Selecciona fecha inicio y fin", "warning");
    document.querySelectorAll('[data-filter-group="facturas"] .pill').forEach((b) => b.classList.remove("active"));
    state.facturasFiltro = `${d1}..${d2}`;
    loadFacturas();
  };
  document.getElementById("btn-export-liquidaciones").onclick = () => {
    window.location.href = `/api/export/liquidaciones?filtro=${encodeURIComponent(state.facturasFiltro)}`;
  };
  document.getElementById("btn-export-pendientes").onclick = () => {
    window.location.href = `/api/export/servicios-pendientes`;
  };

  // Finanzas
  document.getElementById("btn-nuevo-gasto").onclick = openGastoModal;
  document.querySelectorAll('[data-filter-group="finanzas"] .pill').forEach((btn) => {
    btn.onclick = () => {
      document.querySelectorAll('[data-filter-group="finanzas"] .pill').forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.finanzasFiltro = btn.dataset.filtro;
      sincronizarInputsFecha(state.finanzasFiltro, "finanzas");
      loadFinanzas();
    };
  });
  document.getElementById("btn-finanzas-rango").onclick = () => {
    const d1 = document.getElementById("finanzas-desde").value;
    const d2 = document.getElementById("finanzas-hasta").value;
    if (!d1 || !d2) return toast("Selecciona fecha inicio y fin", "warning");
    document.querySelectorAll('[data-filter-group="finanzas"] .pill').forEach((b) => b.classList.remove("active"));
    state.finanzasFiltro = `${d1}..${d2}`;
    loadFinanzas();
  };

  // Inicializar inputs de fecha con 'hoy' por defecto
  sincronizarInputsFecha("hoy", "facturas");
  sincronizarInputsFecha("hoy", "finanzas");

  // Verificar sesión inicial
  try {
    const auth = await api("/api/auth/status");
    if (auth.authenticated) {
      state.tabLocks = auth.tab_locks || {};
      showApp();
    } else {
      showLogin();
    }
  } catch {
    showLogin();
  }
});
