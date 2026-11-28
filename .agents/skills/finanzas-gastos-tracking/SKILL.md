---
name: finanzas-gastos-tracking
description: Control financiero de ingresos y egresos de la empresa, registro de gastos operativos, balances netos por periodo y consolidación contable en tab_finanzas y tab_facturas.
---

# Skill: Control Financiero de Ingresos y Gastos

## 1. Propósito y Alcance
Esta habilidad rige los módulos contables del sistema: el seguimiento de gastos operativos (`Gastos`), la recaudación de comisiones de mensajería, el cobro del aseo diario, y el cálculo del balance general de la empresa en `ui/tabs/tab_finanzas.py` y `ui/tabs/tab_facturas.py`.

## 2. Cuándo Usar Esta Skill
- Al modificar o añadir métricas financieras a las tarjetas KPI de la empresa (Ingresos Totales, Gastos Totales, Ganancia Neta).
- Al modificar la gestión de gastos (crear, listar o eliminar gastos en `Gastos`).
- Al alterar los filtros temporales de facturación o finanzas (Hoy, Semana, Mes, Rango de Fechas con `DateEntry`).

## 3. Modelo Financiero y Fórmulas
1. **Ingresos de la Empresa:**
   - Provienen de las liquidaciones cerradas en el periodo seleccionado:
     $$\text{Ingresos} = \sum (\text{comisión\_empresa} + \text{descuento\_aseo} - \text{total\_bonos})$$
2. **Gastos Operativos:**
   - Registrados en la tabla `Gastos` con `descripcion`, `monto` y `fecha` (`YYYY-MM-DD HH:MM:SS`).
     $$\text{Gastos} = \sum \text{monto}$$
3. **Balance / Ganancia Neta:**
   $$\text{Balance Neto} = \text{Ingresos de Liquidaciones} - \text{Gastos Operativos}$$

## 4. Estructura de Interfaz en `TabFinanzas`
- **Barra Superior de Filtros:** Contiene botones de radio para acceso rápido (`hoy`, `semana`, `mes`, `todo`) y el radio especial de calendario (`fecha`), el cual despliega selectores `DateEntry` de `tkcalendar`.
- **Tarjetas Resumen (KPI Cards):**
  - Tarjeta 1: **Total Ingresos (Verde)**
  - Tarjeta 2: **Total Gastos (Rojo)**
  - Tarjeta 3: **Balance Neto (Azul si es positivo / Rojo si es negativo)**
- **Tablas de Detalle:**
  - Desglose de liquidaciones del periodo.
  - Registro de gastos con botón para añadir nuevo gasto y botón protegido para eliminar gasto.

## 5. Criterios de Aceptación y Validación
- Toda cifra monetaria debe representarse en COP con `fmt_moneda()`.
- Si el balance neto es menor a cero, debe resaltarse visualmente con color de alerta (`COLORS["danger"]`).
- La eliminación de gastos o liquidaciones debe requerir autorización mediante contraseña operativa (`pedir_contrasena(..., tipo="operativa")`).
