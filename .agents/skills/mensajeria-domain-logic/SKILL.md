---
name: mensajeria-domain-logic
description: Reglas del negocio de mensajería y domicilios: gestión de mensajeros, base de cambio, turnero FIFO, asignación de servicios, cálculo de comisión empresarial, aseo, bonos y liquidaciones.
---

# Skill: Lógica del Dominio de Mensajería y Liquidaciones

## 1. Propósito y Alcance
Esta habilidad documenta y gobierna las reglas de negocio esenciales que definen el funcionamiento operativo de la empresa de mensajería. Cubre el ciclo completo desde que un mensajero entra al turno hasta su liquidación final.

## 2. Cuándo Usar Esta Skill
- Al modificar o añadir cálculos financieros de liquidaciones.
- Al alterar la gestión del turnero (orden de salida, cola FIFO).
- Al modificar el manejo de la base de cambio monetaria prestada a los mensajeros.
- Al trabajar con los servicios prestados, bonificaciones por cliente y deducciones fijas.

## 3. Modelo Operativo del Dominio

### 3.1 Mensajeros y Base de Cambio
- Cada mensajero posee un registro con `nombre`, `telefono` y `base_actual`.
- La **base** es el dinero en efectivo entregado al inicio de la jornada para dar cambio a los clientes.
- La base puede modificarse en tiempo real y debe ser restituida o tenida en cuenta en la liquidación diaria.

### 3.2 Turnero FIFO (Cola de Turnos)
- Los mensajeros ingresan a la cola en base mediante `db.agregar_a_turnero(mensajero_id)`.
- El primer mensajero en la cola (`posición 1`) es el prioritario para recibir el siguiente despacho.
- Al despachar o completar un servicio, el mensajero puede reencolarse al final o ser retirado de la cola.

### 3.3 Servicios de Mensajería
- Cada servicio contiene: `mensajero_id`, `valor` (por defecto $5.000 COP), `fecha`, `descripcion`, `cliente_id`, `es_bono` y `valor_bono`.
- Los servicios pertenecen a un mensajero hasta que son cerrados mediante una **Liquidación**.

### 3.4 Fórmula Matemática de Liquidación
La liquidación calcula los importes finales distribuidos entre la empresa y el mensajero:

$$\text{Subtotal Servicios} = \sum \text{valor de servicios pendientes}$$
$$\text{Comisión Empresa} = \text{Subtotal Servicios} \times \left( \frac{\text{porcentaje\_empresa}}{100} \right)$$
$$\text{Descuento Aseo} = \text{valor\_aseo (monto fijo diario, típicamente \$1.000 COP)}$$
$$\text{Total Bonos} = \sum \text{valor\_bono}$$
$$\text{Neto Mensajero} = \text{Subtotal Servicios} - \text{Comisión Empresa} - \text{Descuento Aseo} + \text{Total Bonos} - \text{Base Prestada}$$
$$\text{Ganancia Neta Empresa} = \text{Comisión Empresa} + \text{Descuento Aseo} - \text{Total Bonos}$$

## 4. Funciones Críticas en `database/database.py`
- `obtener_servicios_pendientes(mensajero_id)`: Retorna servicios no liquidados (`liquidacion_id IS NULL`).
- `liquidar_mensajero(...)`: Realiza la transacción atómica que:
  1. Inserta la fila en la tabla `Liquidaciones`.
  2. Actualiza los servicios asignándoles el nuevo `liquidacion_id`.
  3. Restablece o ajusta la `base_actual` del mensajero.
  4. Retira al mensajero de la cola de `Turnero`.
- `eliminar_liquidacion(id)`: Reversa una liquidación devolviendo los servicios al estado pendiente (`liquidacion_id = NULL`).

## 5. Criterios de Aceptación y Validación
- Todo cálculo financiero debe manejar números reales flotantes con redondeo consistente o enteros para representación monetaria COP.
- Nunca permitir que un mensajero sea liquidado dos veces sobre los mismos servicios sin que se haya revertido la liquidación previa.
- Al liquidar, debe mostrarse previamente la ventana modal de confirmación `VentanaResumen` con el desglose exacto de los rubros.
