"""Pruebas de integración HTTP reales para la API web usando una BD SQLite temporal."""

import os
import socket
import tempfile
import threading
import time
import unittest
import requests
import uvicorn

from database import database as db
from web.server import app


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class TestWebAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._orig_db_path = db.DB_PATH
        fd, cls._tmp_db = tempfile.mkstemp(suffix=".db", prefix="test_web_")
        os.close(fd)
        db.DB_PATH = cls._tmp_db
        db.init_db()

        cls.port = _find_free_port()
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        config = uvicorn.Config(app, host="127.0.0.1", port=cls.port, log_level="error")
        cls.server = uvicorn.Server(config)
        cls.thread = threading.Thread(target=cls.server.run, daemon=True)
        cls.thread.start()

        for _ in range(40):
            try:
                r = requests.get(f"{cls.base_url}/api/health", timeout=0.5)
                if r.status_code == 200:
                    break
            except requests.RequestException:
                time.sleep(0.1)

        cls.session = requests.Session()

    @classmethod
    def tearDownClass(cls):
        cls.server.should_exit = True
        cls.thread.join(timeout=3)
        db.DB_PATH = cls._orig_db_path
        for suffix in ("", "-wal", "-shm"):
            path = cls._tmp_db + suffix
            if os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass

    def test_01_auth_protection_and_login(self):
        # Sin sesión debe rechazar acceso a API protegida
        res = self.session.get(f"{self.base_url}/api/mensajeros")
        self.assertEqual(res.status_code, 401)

        # Página principal HTML accesible
        home = self.session.get(f"{self.base_url}/")
        self.assertEqual(home.status_code, 200)
        self.assertIn("Sistema de Gestión de Mensajería", home.text)

        # Recursos estáticos accesibles
        css = self.session.get(f"{self.base_url}/static/css/styles.css")
        js = self.session.get(f"{self.base_url}/static/js/app.js")
        self.assertEqual(css.status_code, 200)
        self.assertEqual(js.status_code, 200)

        # Login incorrecto
        bad = self.session.post(f"{self.base_url}/api/auth/login", json={"password": "wrong"})
        self.assertEqual(bad.status_code, 401)

        # Login correcto
        ok = self.session.post(
            f"{self.base_url}/api/auth/login",
            json={"password": db.get_app_password("login")},
        )
        self.assertEqual(ok.status_code, 200)
        self.assertTrue(ok.json()["authenticated"])

    def test_02_mensajeros_servicios_turnero_y_liquidacion(self):
        r_m = self.session.post(
            f"{self.base_url}/api/mensajeros",
            json={"nombre": "Carlos Prueba", "telefono": "3001234567", "identificativo": 10},
        )
        self.assertEqual(r_m.status_code, 201)
        m_id = r_m.json()["id"]

        r_t = self.session.post(f"{self.base_url}/api/turnero/{m_id}")
        self.assertEqual(r_t.status_code, 200)
        cola = self.session.get(f"{self.base_url}/api/turnero").json()
        self.assertEqual(len(cola), 1)
        self.assertEqual(cola[0]["mensajero_id"], m_id)

        r_s = self.session.post(
            f"{self.base_url}/api/servicios",
            json={
                "mensajero_id": m_id,
                "valor": 10000,
                "descripcion": "Centro a Norte",
                "cliente_nombre": "Empresa X",
                "es_bono": 1,
                "valor_bono": 2000,
            },
        )
        self.assertEqual(r_s.status_code, 201)

        prev = self.session.get(f"{self.base_url}/api/mensajeros/{m_id}/servicios-pendientes?base=5000").json()
        self.assertEqual(len(prev["servicios"]), 1)
        self.assertEqual(prev["preview"]["subtotal"], 10000)
        self.assertEqual(prev["preview"]["total_bonos"], 2000)

        # Validación formato militar fecha en servicio
        srv_fecha = prev["servicios"][0]["fecha"]
        self.assertRegex(srv_fecha, r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")

        r_liq = self.session.post(
            f"{self.base_url}/api/liquidaciones",
            json={"mensajero_id": m_id, "base": 5000, "quitar_de_turno": True},
        )
        self.assertEqual(r_liq.status_code, 201)
        liq_data = r_liq.json()
        liq_id = liq_data["id"]
        # Validación formato militar fecha en liquidación
        self.assertRegex(liq_data["fecha"], r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")

        # Comprobar filtro 'hoy', 'semana' y rango 'YYYY-MM-DD..YYYY-MM-DD'
        hoy_str = db.get_now_colombia().strftime("%Y-%m-%d")
        liq_hoy = self.session.get(f"{self.base_url}/api/liquidaciones?filtro=hoy").json()
        self.assertTrue(any(l["id"] == liq_id for l in liq_hoy))

        liq_sem = self.session.get(f"{self.base_url}/api/liquidaciones?filtro=semana").json()
        self.assertTrue(any(l["id"] == liq_id for l in liq_sem))

        liq_rango = self.session.get(f"{self.base_url}/api/liquidaciones?filtro={hoy_str}..{hoy_str}").json()
        self.assertTrue(any(l["id"] == liq_id for l in liq_rango))

        self.assertEqual(len(self.session.get(f"{self.base_url}/api/turnero").json()), 0)
        pend_after = self.session.get(f"{self.base_url}/api/mensajeros/{m_id}/servicios-pendientes").json()
        self.assertEqual(len(pend_after["servicios"]), 0)

        exp = self.session.get(f"{self.base_url}/api/export/liquidaciones?filtro=todo")
        self.assertEqual(exp.status_code, 200)
        self.assertIn("spreadsheetml", exp.headers["content-type"])
        self.assertGreater(len(exp.content), 100)

        op_pwd = db.get_app_password("operativa")
        del_bad = self.session.delete(f"{self.base_url}/api/liquidaciones/{liq_id}?password=bad")
        self.assertEqual(del_bad.status_code, 403)
        del_ok = self.session.delete(f"{self.base_url}/api/liquidaciones/{liq_id}?password={op_pwd}")
        self.assertEqual(del_ok.status_code, 200)

    def test_03_clientes_grupos_y_finanzas(self):
        r_c = self.session.post(
            f"{self.base_url}/api/clientes",
            json={"nombre": "Cliente Uno", "direccion": "Calle 1", "telefono": "3110000000"},
        )
        self.assertEqual(r_c.status_code, 201)
        c_id = r_c.json()["id"]

        r_dup = self.session.post(f"{self.base_url}/api/clientes", json={"nombre": "Cliente Uno"})
        self.assertEqual(r_dup.status_code, 409)

        r_g = self.session.post(f"{self.base_url}/api/grupos", json={"nombre": "VIP"})
        self.assertEqual(r_g.status_code, 201)
        g_id = r_g.json()["id"]
        self.session.post(f"{self.base_url}/api/grupos/{g_id}/clientes/{c_id}")
        miembros = self.session.get(f"{self.base_url}/api/grupos/{g_id}/clientes").json()
        self.assertEqual(len(miembros), 1)

        r_gasto = self.session.post(
            f"{self.base_url}/api/gastos",
            json={"descripcion": "Papelería", "monto": 15000},
        )
        self.assertEqual(r_gasto.status_code, 201)
        fin = self.session.get(f"{self.base_url}/api/finanzas?filtro=todo").json()
        self.assertEqual(fin["gastos_total"], 15000)

        cfg = self.session.get(f"{self.base_url}/api/config").json()
        self.assertIn("porcentaje_empresa", cfg)
        self.assertIn("tab_locks", cfg)
        self.assertNotIn("password", str(cfg).lower())


if __name__ == "__main__":
    unittest.main()
