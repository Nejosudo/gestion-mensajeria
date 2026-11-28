"""Servidor FastAPI y API REST para la versión web responsiva."""

import os
import sqlite3
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from database import database as db
from database import exportador
from web.auth import (
    SESSION_COOKIE_NAME,
    create_session_token,
    require_auth,
    require_tab_or_op_password,
    verify_password,
    verify_session_token,
)

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"


_db_initialized = False


def _ensure_db():
    global _db_initialized
    if not _db_initialized:
        db.init_db()
        _db_initialized = True


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Inicializa la base de datos al arrancar el servidor."""
    _ensure_db()
    yield


app = FastAPI(
    title="Sistema de Gestión de Mensajería - Web",
    version="1.0.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def ensure_db_middleware(request: Request, call_next):
    _ensure_db()
    return await call_next(request)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


# ── Esquemas Pydantic ──────────────────────────────────────────────

class LoginRequest(BaseModel):
    password: str


class VerifyPasswordRequest(BaseModel):
    tipo: str = "operativa"
    password: str = ""


class MensajeroIn(BaseModel):
    nombre: str = Field(..., min_length=1)
    telefono: str = ""
    identificativo: int = 0
    estado_trabajo: str = "trabajando"
    dias_descanso: str = ""
    password: Optional[str] = None


class BaseUpdateIn(BaseModel):
    base: float = Field(..., ge=0)


class ServicioIn(BaseModel):
    mensajero_id: int
    valor: float = Field(5000, ge=0)
    descripcion: str = ""
    cliente_id: Optional[int] = None
    cliente_nombre: Optional[str] = None
    es_bono: int = 0
    valor_bono: float = Field(0, ge=0)


class ServicioUpdateIn(BaseModel):
    valor: float = Field(..., ge=0)
    descripcion: str = ""
    cliente_id: Optional[int] = None
    cliente_nombre: Optional[str] = None
    es_bono: int = 0
    valor_bono: float = Field(0, ge=0)
    password: Optional[str] = None


class LiquidacionIn(BaseModel):
    mensajero_id: int
    base: float = Field(0, ge=0)
    quitar_de_turno: bool = True


class ClienteIn(BaseModel):
    nombre: str = Field(..., min_length=1)
    direccion: str = ""
    telefono: str = ""
    password: Optional[str] = None


class GrupoIn(BaseModel):
    nombre: str = Field(..., min_length=1)


class GastoIn(BaseModel):
    descripcion: str = Field(..., min_length=1)
    monto: float = Field(..., gt=0)


class PasswordActionIn(BaseModel):
    password: Optional[str] = None


class UpdatePasswordIn(BaseModel):
    tipo: str
    actual: str = ""
    nueva: str = ""
    auth_operativa: str = ""


class UpdateParametrosIn(BaseModel):
    porcentaje_empresa: Optional[float] = Field(default=None, ge=0, le=100)
    valor_aseo: Optional[float] = Field(default=None, ge=0)
    auth_operativa: str


# ── Helpers ────────────────────────────────────────────────────────

def _tab_locks_status() -> dict[str, bool]:
    """Indica qué pestañas tienen contraseña configurada sin exponer las claves."""
    return {
        "tab_gestion": bool(db.get_app_password("tab_gestion")),
        "tab_clientes": bool(db.get_app_password("tab_clientes")),
        "tab_facturas": bool(db.get_app_password("tab_facturas")),
        "tab_finanzas": bool(db.get_app_password("tab_finanzas")),
    }


def _cleanup_file(path: str):
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except OSError:
        pass


def _calcular_preview_liquidacion(pendientes: list[dict], base: float) -> dict:
    """Calcula el desglose previo de liquidación usando las reglas del dominio."""
    subtotal = sum(float(s.get("valor", 0) or 0) for s in pendientes)
    porcentaje = db.get_porcentaje_empresa()
    comision = subtotal * (porcentaje / 100.0)
    val_aseo_unit = db.get_valor_aseo()
    dias_unicos = {str(s.get("fecha", "")).split(" ")[0] for s in pendientes if s.get("fecha")}
    aseo = len(dias_unicos) * val_aseo_unit
    total_bonos = sum(float(s.get("valor_bono", 0) or 0) for s in pendientes)
    neto = subtotal - comision - aseo + total_bonos
    ganancia_empresa = comision + aseo - total_bonos
    return {
        "cantidad_items": len(pendientes),
        "cantidad_servicios": len([s for s in pendientes if float(s.get("valor", 0) or 0) > 0]),
        "subtotal": subtotal,
        "porcentaje_empresa": porcentaje,
        "comision": comision,
        "aseo_unitario": val_aseo_unit,
        "dias_unicos": len(dias_unicos),
        "aseo": aseo,
        "total_bonos": total_bonos,
        "base": base,
        "neto_mensajero": neto,
        "total_a_entregar": neto - base,
        "ganancia_empresa": ganancia_empresa,
    }


# ── Rutas HTML y Salud ─────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def serve_index(request: Request):
    return templates.TemplateResponse(request, "index.html")


@app.get("/api/health")
async def health():
    return {"status": "ok"}


# ── Autenticación ──────────────────────────────────────────────────

@app.get("/api/auth/status")
async def auth_status(request: Request):
    token = request.cookies.get(SESSION_COOKIE_NAME)
    authenticated = verify_session_token(token)
    return {
        "authenticated": authenticated,
        "tab_locks": _tab_locks_status() if authenticated else {},
    }


@app.post("/api/auth/login")
async def login(body: LoginRequest, response: Response):
    if not verify_password(body.password, "login"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Contraseña incorrecta.")
    token = create_session_token()
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 12,
    )
    return {"authenticated": True, "tab_locks": _tab_locks_status()}


@app.post("/api/auth/logout")
async def logout(response: Response):
    response.delete_cookie(key=SESSION_COOKIE_NAME)
    return {"authenticated": False}


@app.post("/api/auth/verify", dependencies=[Depends(require_auth)])
async def verify_role_password(body: VerifyPasswordRequest):
    allowed = {"login", "operativa", "tab_gestion", "tab_clientes", "tab_facturas", "tab_finanzas"}
    if body.tipo not in allowed:
        raise HTTPException(status_code=400, detail="Tipo de contraseña no válido.")
    if not verify_password(body.password, body.tipo):
        raise HTTPException(status_code=403, detail="Contraseña incorrecta.")
    return {"valid": True}


# ── Mensajeros ─────────────────────────────────────────────────────

@app.get("/api/mensajeros", dependencies=[Depends(require_auth)])
async def listar_mensajeros(q: str = ""):
    mensajeros = db.obtener_mensajeros(q)
    cola = {item["mensajero_id"]: idx + 1 for idx, item in enumerate(db.obtener_cola_turnos())}
    for m in mensajeros:
        pend = db.obtener_servicios_pendientes(m["id"])
        m["pendientes_count"] = len(pend)
        m["pendientes_total"] = sum(float(s.get("valor", 0) or 0) for s in pend)
        m["turno_posicion"] = cola.get(m["id"])
    return mensajeros


@app.post("/api/mensajeros", dependencies=[Depends(require_auth)], status_code=201)
async def crear_mensajero(body: MensajeroIn):
    new_id = db.crear_mensajero(
        nombre=body.nombre.strip(),
        telefono=body.telefono.strip(),
        identificativo=body.identificativo,
        estado_trabajo=body.estado_trabajo,
        dias_descanso=body.dias_descanso.strip(),
    )
    return {"id": new_id}


@app.put("/api/mensajeros/{mensajero_id}", dependencies=[Depends(require_auth)])
async def actualizar_mensajero(mensajero_id: int, body: MensajeroIn):
    require_tab_or_op_password(body.password, "tab_gestion")
    db.actualizar_mensajero(
        id_=mensajero_id,
        nombre=body.nombre.strip(),
        telefono=body.telefono.strip(),
        identificativo=body.identificativo,
        estado_trabajo=body.estado_trabajo,
        dias_descanso=body.dias_descanso.strip(),
    )
    return {"updated": True}


@app.delete("/api/mensajeros/{mensajero_id}", dependencies=[Depends(require_auth)])
async def eliminar_mensajero(mensajero_id: int, password: Optional[str] = Query(default=None)):
    require_tab_or_op_password(password, "tab_gestion")
    db.eliminar_mensajero(mensajero_id)
    return {"deleted": True}


@app.patch("/api/mensajeros/{mensajero_id}/base", dependencies=[Depends(require_auth)])
async def actualizar_base(mensajero_id: int, body: BaseUpdateIn):
    db.actualizar_base_mensajero(mensajero_id, body.base)
    return {"updated": True, "base_actual": body.base}


# ── Servicios ──────────────────────────────────────────────────────

@app.get("/api/mensajeros/{mensajero_id}/servicios-pendientes", dependencies=[Depends(require_auth)])
async def obtener_servicios_pendientes(mensajero_id: int, base: float = 0):
    pendientes = db.obtener_servicios_pendientes(mensajero_id)
    preview = _calcular_preview_liquidacion(pendientes, base)
    return {"servicios": pendientes, "preview": preview}


@app.post("/api/servicios", dependencies=[Depends(require_auth)], status_code=201)
async def crear_servicio(body: ServicioIn):
    srv_id = db.crear_servicio(
        mensajero_id=body.mensajero_id,
        valor=body.valor,
        descripcion=body.descripcion.strip(),
        cliente_id=body.cliente_id,
        cliente_nombre=body.cliente_nombre.strip() if body.cliente_nombre else None,
        es_bono=body.es_bono,
        valor_bono=body.valor_bono,
    )
    return {"id": srv_id}


@app.put("/api/servicios/{servicio_id}", dependencies=[Depends(require_auth)])
async def actualizar_servicio(servicio_id: int, body: ServicioUpdateIn):
    require_tab_or_op_password(body.password, "tab_gestion")
    db.actualizar_servicio_completo(
        id_servicio=servicio_id,
        valor=body.valor,
        descripcion=body.descripcion.strip(),
        cliente_id=body.cliente_id,
        cliente_nombre=body.cliente_nombre.strip() if body.cliente_nombre else None,
        es_bono=body.es_bono,
        valor_bono=body.valor_bono,
    )
    return {"updated": True}


@app.delete("/api/servicios/{servicio_id}", dependencies=[Depends(require_auth)])
async def eliminar_servicio(servicio_id: int, password: Optional[str] = Query(default=None)):
    require_tab_or_op_password(password, "tab_gestion")
    db.eliminar_servicio(servicio_id)
    return {"deleted": True}


# ── Turnero FIFO ───────────────────────────────────────────────────

@app.get("/api/turnero", dependencies=[Depends(require_auth)])
async def obtener_turnero():
    return db.obtener_cola_turnos()


@app.post("/api/turnero/{mensajero_id}", dependencies=[Depends(require_auth)])
async def agregar_a_turnero(mensajero_id: int):
    db.registrar_en_turno(mensajero_id)
    return {"queued": True}


@app.post("/api/turnero/{mensajero_id}/avanzar", dependencies=[Depends(require_auth)])
async def avanzar_turnero(mensajero_id: int):
    db.avanzar_turno(mensajero_id)
    return {"moved": True}


@app.delete("/api/turnero/{mensajero_id}", dependencies=[Depends(require_auth)])
async def quitar_de_turnero(mensajero_id: int):
    db.quitar_de_turno(mensajero_id)
    return {"removed": True}


@app.delete("/api/turnero", dependencies=[Depends(require_auth)])
async def vaciar_turnero():
    db.limpiar_turnero()
    return {"cleared": True}


# ── Liquidaciones y Facturas ───────────────────────────────────────

@app.post("/api/liquidaciones", dependencies=[Depends(require_auth)], status_code=201)
async def crear_liquidacion(body: LiquidacionIn):
    resultado = db.ejecutar_liquidacion(mensajero_id=body.mensajero_id, base=body.base)
    if resultado is None:
        raise HTTPException(status_code=400, detail="El mensajero no tiene servicios pendientes para liquidar.")
    if body.quitar_de_turno:
        db.quitar_de_turno(body.mensajero_id)
    return resultado


@app.get("/api/liquidaciones", dependencies=[Depends(require_auth)])
async def listar_liquidaciones(filtro: str = "todo"):
    return db.obtener_liquidaciones(filtro)


@app.get("/api/liquidaciones/{liquidacion_id}/servicios", dependencies=[Depends(require_auth)])
async def servicios_por_liquidacion(liquidacion_id: int):
    return db.obtener_servicios_por_liquidacion(liquidacion_id)


@app.delete("/api/liquidaciones/{liquidacion_id}", dependencies=[Depends(require_auth)])
async def eliminar_liquidacion(liquidacion_id: int, password: Optional[str] = Query(default=None)):
    require_tab_or_op_password(password, "operativa")
    db.eliminar_liquidacion(liquidacion_id)
    return {"deleted": True}


# ── Exportación Excel ──────────────────────────────────────────────

@app.get("/api/export/liquidaciones", dependencies=[Depends(require_auth)])
async def descargar_excel_liquidaciones(background_tasks: BackgroundTasks, filtro: str = "todo"):
    datos = db.obtener_liquidaciones(filtro)
    fd, tmp_path = tempfile.mkstemp(suffix=".xlsx", prefix="liquidaciones_")
    os.close(fd)
    exportador.exportar_liquidaciones(datos, tmp_path)
    background_tasks.add_task(_cleanup_file, tmp_path)
    return FileResponse(
        path=tmp_path,
        filename=f"liquidaciones_{filtro}.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@app.get("/api/export/servicios-pendientes", dependencies=[Depends(require_auth)])
async def descargar_excel_pendientes(background_tasks: BackgroundTasks):
    fd, tmp_path = tempfile.mkstemp(suffix=".xlsx", prefix="pendientes_")
    os.close(fd)
    exportador.exportar_servicios_pendientes(tmp_path)
    background_tasks.add_task(_cleanup_file, tmp_path)
    return FileResponse(
        path=tmp_path,
        filename="servicios_pendientes.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


# ── Clientes y Grupos ──────────────────────────────────────────────

@app.get("/api/clientes", dependencies=[Depends(require_auth)])
async def listar_clientes(q: str = "", filtro: str = "todo"):
    return db.obtener_clientes(busqueda=q, filtro=filtro)


@app.get("/api/clientes/sugerir", dependencies=[Depends(require_auth)])
async def sugerir_clientes(q: str = ""):
    return db.sugerir_clientes(q)


@app.post("/api/clientes", dependencies=[Depends(require_auth)], status_code=201)
async def crear_cliente(body: ClienteIn):
    new_id = db.crear_cliente(
        nombre=body.nombre.strip(),
        direccion=body.direccion.strip(),
        telefono=body.telefono.strip(),
    )
    if not new_id:
        raise HTTPException(status_code=409, detail="Ya existe un cliente con ese nombre.")
    return {"id": new_id}


@app.put("/api/clientes/{cliente_id}", dependencies=[Depends(require_auth)])
async def actualizar_cliente(cliente_id: int, body: ClienteIn):
    require_tab_or_op_password(body.password, "tab_clientes")
    try:
        db.actualizar_cliente(
            id_=cliente_id,
            nombre=body.nombre.strip(),
            direccion=body.direccion.strip(),
            telefono=body.telefono.strip(),
        )
        return {"updated": True}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="Ya existe otro cliente con ese nombre.")


@app.delete("/api/clientes/{cliente_id}", dependencies=[Depends(require_auth)])
async def eliminar_cliente(cliente_id: int, password: Optional[str] = Query(default=None)):
    require_tab_or_op_password(password, "tab_clientes")
    db.eliminar_cliente(cliente_id)
    return {"deleted": True}


@app.get("/api/grupos", dependencies=[Depends(require_auth)])
async def listar_grupos():
    return db.obtener_grupos_clientes()


@app.post("/api/grupos", dependencies=[Depends(require_auth)], status_code=201)
async def crear_grupo(body: GrupoIn):
    grupo_id = db.crear_grupo_clientes(body.nombre.strip())
    if not grupo_id:
        raise HTTPException(status_code=409, detail="Ya existe un grupo con ese nombre.")
    return {"id": grupo_id}


@app.delete("/api/grupos/{grupo_id}", dependencies=[Depends(require_auth)])
async def eliminar_grupo(grupo_id: int, password: Optional[str] = Query(default=None)):
    require_tab_or_op_password(password, "tab_clientes")
    db.eliminar_grupo_clientes(grupo_id)
    return {"deleted": True}


@app.get("/api/grupos/{grupo_id}/clientes", dependencies=[Depends(require_auth)])
async def clientes_de_grupo(grupo_id: int):
    return db.obtener_clientes_por_grupo(grupo_id)


@app.post("/api/grupos/{grupo_id}/clientes/{cliente_id}", dependencies=[Depends(require_auth)])
async def agregar_a_grupo(grupo_id: int, cliente_id: int):
    db.agregar_cliente_a_grupo(grupo_id, cliente_id)
    return {"added": True}


@app.delete("/api/grupos/{grupo_id}/clientes/{cliente_id}", dependencies=[Depends(require_auth)])
async def quitar_de_grupo(grupo_id: int, cliente_id: int):
    db.remover_cliente_de_grupo(grupo_id, cliente_id)
    return {"removed": True}


# ── Finanzas y Gastos ──────────────────────────────────────────────

@app.get("/api/finanzas", dependencies=[Depends(require_auth)])
async def resumen_finanzas(filtro: str = "todo"):
    liquidaciones = db.obtener_liquidaciones(filtro)
    gastos = db.obtener_gastos(filtro)
    ingresos = sum(
        float(l.get("comision_empresa", 0) or 0)
        + float(l.get("descuento_aseo", 0) or 0)
        - float(l.get("total_bonos", 0) or 0)
        for l in liquidaciones
    )
    gastos_total = sum(float(g.get("monto", 0) or 0) for g in gastos)
    return {
        "ingresos": ingresos,
        "gastos_total": gastos_total,
        "balance_neto": ingresos - gastos_total,
        "liquidaciones": liquidaciones,
        "gastos": gastos,
    }


@app.post("/api/gastos", dependencies=[Depends(require_auth)], status_code=201)
async def crear_gasto(body: GastoIn):
    new_id = db.crear_gasto(body.descripcion.strip(), body.monto)
    return {"id": new_id}


@app.delete("/api/gastos/{gasto_id}", dependencies=[Depends(require_auth)])
async def eliminar_gasto(gasto_id: int, password: Optional[str] = Query(default=None)):
    require_tab_or_op_password(password, "operativa")
    db.eliminar_gasto(gasto_id)
    return {"deleted": True}


# ── Configuración de Seguridad y Parámetros ────────────────────────

@app.get("/api/config", dependencies=[Depends(require_auth)])
async def obtener_config():
    return {
        "porcentaje_empresa": db.get_porcentaje_empresa(),
        "valor_aseo": db.get_valor_aseo(),
        "tab_locks": _tab_locks_status(),
    }


@app.post("/api/config/password", dependencies=[Depends(require_auth)])
async def actualizar_password(body: UpdatePasswordIn):
    if body.tipo in ("login", "operativa"):
        if not verify_password(body.actual, body.tipo):
            raise HTTPException(status_code=403, detail=f"Contraseña actual '{body.tipo}' incorrecta.")
        if len(body.nueva) < 4:
            raise HTTPException(status_code=400, detail="La nueva contraseña debe tener al menos 4 caracteres.")
        db.set_app_password(body.nueva, body.tipo)
        return {"updated": True}

    if body.tipo in ("tab_gestion", "tab_clientes", "tab_facturas", "tab_finanzas"):
        require_tab_or_op_password(body.auth_operativa, "operativa")
        if body.nueva and len(body.nueva) < 4:
            raise HTTPException(status_code=400, detail="Si defines una contraseña de pestaña, debe tener al menos 4 caracteres.")
        db.set_app_password(body.nueva, body.tipo)
        return {"updated": True, "tab_locks": _tab_locks_status()}

    raise HTTPException(status_code=400, detail="Tipo de contraseña no soportado.")


@app.put("/api/config/parametros", dependencies=[Depends(require_auth)])
async def actualizar_parametros(body: UpdateParametrosIn):
    require_tab_or_op_password(body.auth_operativa, "operativa")
    if body.porcentaje_empresa is not None:
        db.set_porcentaje_empresa(body.porcentaje_empresa)
    if body.valor_aseo is not None:
        db.set_valor_aseo(body.valor_aseo)
    return {
        "porcentaje_empresa": db.get_porcentaje_empresa(),
        "valor_aseo": db.get_valor_aseo(),
    }
