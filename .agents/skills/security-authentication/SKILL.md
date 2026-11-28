---
name: security-authentication
description: Mecanismos de autenticación y control de acceso multinivel del sistema: contraseña de login, contraseña operativa de seguridad y contraseñas por pestaña almacenadas en SQLite.
---

# Skill: Seguridad y Control de Acceso Multinivel

## 1. Propósito y Alcance
Esta habilidad documenta y gobierna la arquitectura de seguridad y autenticación dentro de `gestion-mensajeria`. Establece los estándares para desafiar al usuario mediante diálogos de contraseña antes de permitir el acceso general a la aplicación o la ejecución de operaciones críticas y destructivas.

## 2. Cuándo Usar Esta Skill
- Al crear o modificar ventanas de login, modales de verificación de contraseña o vistas de configuración de seguridad.
- Al proteger nuevas acciones destructivas (eliminar mensajeros, borrar clientes, cancelar facturas, limpiar cola de turnos o resetear bases).
- Al gestionar las claves en la tabla `Configuracion` (`get_app_password`, `set_app_password`).

## 3. Arquitectura Multinivel de Contraseñas
El sistema cuenta con tres niveles diferenciados de control:

1. **Nivel 1: Contraseña de Login (`clave="login"`)**
   - Bloquea el acceso a la aplicación completa al iniciar (`_ventana_login` en `app.py`).
   - Valor predeterminado de fábrica si no existe: `1234`.
2. **Nivel 2: Contraseña Operativa (`clave="operativa"`)**
   - Autoriza acciones de alto impacto para la empresa:
     - Apertura del panel de configuración global.
     - Modificación del porcentaje de ganancia de la empresa (`set_porcentaje_empresa`).
     - Modificación de la tarifa diaria de aseo (`set_valor_aseo`).
     - Eliminación de registros contables o reversión de liquidaciones.
   - Valor predeterminado de fábrica si no existe: `admin`.
3. **Nivel 3: Contraseñas por Pestaña (`tab_gestion`, `tab_clientes`, `tab_facturas`, `tab_finanzas`)**
   - Permiten restringir individualmente los botones de edición y eliminación dentro de cada pestaña.
   - Si el valor está vacío (`""`), el sistema no solicita contraseña para esa pestaña.

## 4. Función de Desafío Modal (`pedir_contrasena` en `ui/modals.py`)
```python
def pedir_contrasena(parent, on_success, tipo="login"):
    """
    Despliega un diálogo modal sobre `parent`.
    Verifica que la contraseña ingresada coincida con `db.get_app_password(tipo)`.
    Si coincide, ejecuta `on_success()`.
    Si falla, muestra alerta de error y mantiene el diálogo abierto.
    """
```

## 5. Criterios de Aceptación y Buenas Prácticas de Seguridad
- **Ocultamiento de Caracteres:** Todo campo de contraseña debe utilizar `show="*"`.
- **Protección de Credenciales:** Nunca imprimir las contraseñas en consola, archivos de log, reportes de auditoría o respuestas al usuario.
- **Validación de Longitud:** Toda nueva contraseña debe requerir un mínimo de 4 caracteres.
- **Confirmación Obligatoria:** Los formularios de cambio de contraseña deben incluir un campo de "Confirmar Nueva" para prevenir errores tipográficos del usuario.
