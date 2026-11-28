---
description: Reglas y convenciones de código para la aplicación de escritorio Python y CustomTkinter
---

# Regla: Estándares de Código y Preservación del Repositorio

1. **Tokens de Diseño y Colores:**
   - Todos los colores de interfaz deben referenciar el diccionario `COLORS` en `core/config.py`.
   - No usar colores hexadecimales arbitrarios dispersos en el código si ya existe una clave en `COLORS`.
2. **Formateo de Moneda:**
   - Usar la función `fmt_moneda()` de `core/config.py` para representar valores en pesos colombianos ($ COP con separador de miles por punto).
3. **Acceso a Base de Datos:**
   - Obtener conexiones mediante `database.database.get_connection()`.
   - Garantizar siempre el cierre de la conexión (`conn.close()`) en bloques adecuados.
   - Respetar el modo WAL y llaves foráneas.
4. **Preservación de Cambios:**
   - No sobrescribir, descartar ni revertir cambios locales existentes en el repositorio (`git status`).
   - Mantener comentarios útiles existentes y la convención de nombres del proyecto en español.
5. **Seguridad:**
   - No registrar en logs ni mostrar en texto visible las contraseñas del sistema.
