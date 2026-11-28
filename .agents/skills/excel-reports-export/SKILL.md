---
name: excel-reports-export
description: Generación de reportes de auditoría y facturas en formato Microsoft Excel (.xlsx) con estilos tipográficos, bordes, colores institucionales y formateo de moneda COP usando openpyxl.
---

# Skill: Exportación de Reportes en Excel con openpyxl

## 1. Propósito y Alcance
Esta habilidad estandariza la creación y formateo de hojas de cálculo de Microsoft Excel (`.xlsx`) en el archivo `database/exportador.py`. Asegura que los reportes financieros generados para clientes, contadores y administración tengan una presentación visual profesional, encabezados claros, fórmulas monetarias y autoajuste de columnas.

## 2. Cuándo Usar Esta Skill
- Al modificar o crear reportes exportables a Excel (por ejemplo, reporte de liquidaciones o reporte de servicios pendientes).
- Al añadir nuevas columnas, métricas financieras o resúmenes consolidados a las hojas de cálculo.
- Al solucionar problemas de estilos, ancho de celdas o codificación en los archivos generados con `openpyxl`.

## 3. Convenciones Visuales en Excel
El módulo `database/exportador.py` aplica la siguiente guía de estilo:
- **Encabezado Principal del Reporte:**
  - Celdas fusionadas (`ws.merge_cells`) con altura de fila 30.
  - Fuente `Calibri`, tamaño 14, negrita, color `#1a1a2e`.
  - Subtítulo de fecha de generación: tamaño 9, cursiva, color `#666666`.
- **Encabezados de Tabla:**
  - Fondo oscuro institucional: `PatternFill(start_color="1a1a2e", end_color="1a1a2e", fill_type="solid")`.
  - Texto blanco: `Font(name="Calibri", bold=True, color="FFFFFF", size=11)`.
  - Alineación centrada vertical y horizontal.
- **Filas de Datos:**
  - Filas alternadas con fondo suave (`#F2F2F2`) para mejorar la legibilidad.
  - Celdas monetarias formateadas mediante `formatear_moneda()` en verde esmeralda (`#2ecc71`) o negro según el rubro, alineadas a la derecha.
  - Bordes finos (`Side(style="thin", color="333333")`) en todas las celdas de la cuadrícula.
- **Autoajuste de Ancho de Columnas:**
  - Se debe iterar sobre las columnas (`ws.columns`) y calcular `max_len = max(len(str(cell.value or "")) for cell in col)` para ajustar `ws.column_dimensions[col_letter].width = max(max_len + 3, 10)`.

## 4. Funciones Principales
- `exportar_liquidaciones(datos: list[dict], ruta_destino: str) -> str`: Genera el reporte integral de liquidaciones con detalle de mensajero, servicios, comisión, aseo, bonos, neto pagado y ganancia de empresa.
- `exportar_servicios_pendientes(datos: list[dict], ruta_destino: str) -> str`: Genera la lista de servicios activos pendientes de cobro/liquidación.

## 5. Criterios de Aceptación y Validación
- El archivo generado debe ser un `.xlsx` válido que abra correctamente en Microsoft Excel y LibreOffice Calc sin advertencias de corrupción.
- Validar siempre que la ruta destino (`ruta_destino`) no esté vacía antes de instanciar `Workbook()`.
- Capturar adecuadamente errores de permiso si el usuario tiene el archivo abierto en Excel al intentar sobrescribirlo.
