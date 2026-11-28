"""Punto de entrada para ejecutar la versión web responsiva del Sistema de Gestión."""

import os
import socket
import uvicorn


def _get_local_ip() -> str:
    """Obtiene la IP local de la red para acceso desde celulares o tablets."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def main():
    host = os.environ.get("WEB_HOST", "0.0.0.0")
    port = int(os.environ.get("WEB_PORT", "8000"))
    local_ip = _get_local_ip()
    print("=" * 60)
    print("  Sistema de Gestion de Mensajeria - Version Web")
    print(f"  Local:   http://127.0.0.1:{port}")
    print(f"  Red LAN: http://{local_ip}:{port}  (para celular/tablet)")
    print("=" * 60)
    uvicorn.run("web.server:app", host=host, port=port, reload=False)


if __name__ == "__main__":
    main()
