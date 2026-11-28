"""Prueba end-to-end real contra Neon PostgreSQL (limpia los registros de prueba al finalizar)."""

import os
import socket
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


@unittest.skipUnless(db._is_postgres(), "Requiere DATABASE_URL de Neon PostgreSQL")
class TestNeonEndToEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db.init_db()
        cls.port = _find_free_port()
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        config = uvicorn.Config(app, host="127.0.0.1", port=cls.port, log_level="error")
        cls.server = uvicorn.Server(config)
        cls.thread = threading.Thread(target=cls.server.run, daemon=True)
        cls.thread.start()
        for _ in range(40):
            try:
                if requests.get(f"{cls.base_url}/api/health", timeout=0.5).status_code == 200:
                    break
            except requests.RequestException:
                time.sleep(0.1)
        cls.session = requests.Session()

    @classmethod
    def tearDownClass(cls):
        cls.server.should_exit = True
        cls.thread.join(timeout=3)

    def test_neon_full_flow(self):
        # 1. Login
        login_pwd = db.get_app_password("login")
        op_pwd = db.get_app_password("operativa")
        r_login = self.session.post(f"{self.base_url}/api/auth/login", json={"password": login_pwd})
        self.assertEqual(r_login.status_code, 200)

        # 2. Mensajero + Turnero + Servicio + Liquidación + Excel + Limpieza
        m_id = self.session.post(
            f"{self.base_url}/api/mensajeros",
            json={"nombre": "__NeonTestMensajero__", "telefono": "3000000000", "identificativo": 999},
        ).json()["id"]
        try:
            self.assertEqual(self.session.post(f"{self.base_url}/api/turnero/{m_id}").status_code, 200)
            self.assertEqual(
                self.session.post(
                    f"{self.base_url}/api/servicios",
                    json={"mensajero_id": m_id, "valor": 8000, "descripcion": "Test Neon", "es_bono": 1, "valor_bono": 1000},
                ).status_code,
                201,
            )
            liq_id = self.session.post(
                f"{self.base_url}/api/liquidaciones",
                json={"mensajero_id": m_id, "base": 0, "quitar_de_turno": True},
            ).json()["id"]
            self.assertEqual(self.session.get(f"{self.base_url}/api/export/liquidaciones?filtro=todo").status_code, 200)
            self.assertEqual(
                self.session.delete(f"{self.base_url}/api/liquidaciones/{liq_id}?password={op_pwd}").status_code,
                200,
            )
        finally:
            tab_g = db.get_app_password("tab_gestion")
            q = f"?password={tab_g}" if tab_g else ""
            self.session.delete(f"{self.base_url}/api/mensajeros/{m_id}{q}")

        # 3. Cliente + Gasto + Limpieza
        c_id = self.session.post(
            f"{self.base_url}/api/clientes",
            json={"nombre": "__NeonTestCliente__", "direccion": "Calle Neon", "telefono": "3110000000"},
        ).json()["id"]
        tab_c = db.get_app_password("tab_clientes")
        self.session.delete(f"{self.base_url}/api/clientes/{c_id}" + (f"?password={tab_c}" if tab_c else ""))

        g_id = self.session.post(
            f"{self.base_url}/api/gastos",
            json={"descripcion": "__NeonTestGasto__", "monto": 5000},
        ).json()["id"]
        self.session.delete(f"{self.base_url}/api/gastos/{g_id}?password={op_pwd}")


if __name__ == "__main__":
    unittest.main()
