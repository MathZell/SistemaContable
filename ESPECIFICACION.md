# Prompt maestro para Claude Code — Sistema Contable (PCGE Perú)

> **Cómo usarlo:** Abre tu IDE de JetBrains (PyCharm o IntelliJ), instala el plugin de Claude Code,
> crea una carpeta vacía para el proyecto, coloca el Excel `00__Mayo_2026_-_Import_Estado_Financiero.xlsx`
> dentro de `./data/` y pega TODO el texto de abajo (desde “ROL” hasta el final) en Claude Code.
> Guarda además este archivo en la raíz del repo como `ESPECIFICACION.md` para que Claude Code lo consulte.

---

## ⚙️ CONFIGURACIÓN — ajusta esto antes de pegar

Elige **UNA** pila tecnológica y borra la otra:

**Opción A (recomendada, PyCharm / Python):**
- Backend/API: **Python 3.12 + FastAPI**
- ORM + migraciones: **SQLAlchemy 2.0 + Alembic**
- Validación: **Pydantic v2**
- Base de datos: **PostgreSQL** (usa SQLite solo para pruebas locales)
- Importación Excel: **pandas + openpyxl**
- Frontend/reportes: **React + Vite + TypeScript** (dashboard de reportes)
- Pruebas: **pytest**
- Gestor de entorno: **uv** (o venv + pip)

---

## ROL

Eres un ingeniero de software senior especializado en sistemas contables peruanos (PCGE — Plan Contable
General Empresarial) y cumplimiento SUNAT. Vas a construir, de forma incremental y con pruebas, un
**sistema de contabilidad y cierre financiero mensual** que reemplaza y automatiza el proceso que hoy
vive en un Excel. Trabaja como en un proyecto real: explora primero, planifica, confirma decisiones
grandes conmigo, e implementa por fases con commits pequeños y verificables.

## CONTEXTO DEL NEGOCIO

- Empresa **importadora/comercializadora de maquinaria** (multi-sucursal y multimoneda: Soles = MN, Dólares = ME).
- Sucursales identificadas por sufijo en la analítica de cuenta: `pu01` (PCL 1), `pu05` (PCL 5),
  `yu01` (Yuri), `ba01` (Bagua), `pa01` (Pangoa), además de **La Merced**, **Pangoa** y **Almacén**.
- El objetivo del sistema es producir el **cierre contable mensual** y sus **estados financieros**:
  Estado de Resultados Integrales (ERI) y Estado de Situación Financiera (ESF), con conciliaciones y
  validaciones cruzadas.
- Partida doble: todo asiento cumple `Σ Débito = Σ Crédito`. El Balance de Comprobación debe cuadrar
  (`Σ Deudor = Σ Acreedor`) en cada etapa.
- IGV general = **18%**. Los registros de compras/ventas siguen el formato tipo **PLE de SUNAT**.

## FUENTE DE DATOS: estructura EXACTA del Excel

El archivo `./data/00__Mayo_2026_-_Import_Estado_Financiero.xlsx` tiene **41 hojas**. Debes escribir
importadores fieles a estas estructuras. Las hojas y sus columnas reales son:

### Plan de cuentas — hoja `Pcge`  (fila 1 = encabezados)
Jerarquía completa del PCGE, de mayor a menor nivel:
`Cta.` (2 díg) | `Nombre de la Cuenta` | `Sub Cta.` (3) | `Nombre de la Sub Cuenta` |
`Divis.` (4) | `Nombre de la Divisionaria` | `Sub Divis.` (5) | `Nombre de la Sub Divisionaria` |
`Anal.` (6) | `Nombre de la Analítica` | `-` | `Ele.` (Elemento 1–9)
> La **Analítica de 6 dígitos** es la cuenta imputable (hoja/movimiento). Modela los 5 niveles como
> árbol autorreferenciado (parent_id) o como columnas normalizadas, y valida que cada nivel sea
> prefijo del siguiente.

### Registro de Compras — hoja `RC`  (encabezados en filas 1–3; datos desde fila 4)
`Cuo` (correlativo, formato AAMMNNNNN) | `Fecha de Emisión` | `Fecha de vencimiento` |
`Tipo (Tabla 10)` (tipo de comprobante SUNAT) | `Serie` | `DUA o DSI` | `Número` |
`Tipo doc identidad (Tabla 2)` | `Número` (RUC/DNI) | `Apellidos y Nombres / Razón Social` |
`Base Imponible (adquisiciones gravadas)` | `IGV` | … (además: no gravadas, adquisiciones sin
derecho, ISC, otros tributos, importe total, tipo de cambio, detracción/retención si existen).

### Registro de Ventas — hoja `RV`  (encabezados en filas 1–2; datos desde fila 3)
`Cuo` | `Fecha de Emisión` | `Fecha de Vencimiento` | `Tipo (Tabla 10)` | `Serie` | `Número` |
`Tipo doc (Tabla 2)` | `Número` (RUC/DNI) | `Apellidos y Nombres / Razón Social` |
`Valor Facturado de la exportación` | `Base Imponible de la Operación gravada` | `Exonerada` |
… | `Importe Total de la Operación` | (IGV, inafecta, ISC, tipo de cambio, etc.).

### Libro Mayor — hoja `LM May-26`  (HOJA GIGANTE — usa streaming; fila 1 = encabezados)
`Item` | `Cta.` (2 díg) | `Cuenta Contable` (código analítica + nombre) | `Fecha` | `Número` |
`Tipo` (APERTURA / INGRESO / EGRESO / ...) | `Descripción` | `Débito` | `Crédito` |
`Deudor` (saldo corrido) | `Acreedor` (saldo corrido) | `Ficha` | `Documento` | `Vencim.`
> Estos son los asientos/movimientos del período. De aquí se deriva el mayor y el balance de comprobación.

### Balance de Comprobación — hojas `BC` y `BC (Bal)`  (encabezados filas 1–2; datos desde fila 3)
`Analítica` (6 díg) | `Nombre de la Cuenta` |
`Saldos Iniciales` → `Deudor` | `Acreedor` |
`Movimientos del mes` → `Debe` | `Haber` |
`Eliminación` → `Debe` | `Haber` |
`Sumas del Mayor` → `Deudor` | `Acreedor` |
`Saldos del Mayor` → `Deudor` | `Acreedor`

### Estado de Resultados Integrales — hojas `ERI General`, `ERI Mensual` y por sucursal
`ERI PCL 1`, `ERI PCL 5`, `ERI Bagua`, `ERI YURI`, `ERI La Merced`, `ERI Pangoa`, `ERI Almacen`.
Estructura jerárquica de líneas (Ingresos de Actividades → Mercaderías → Venta Local terceros →
cuenta 701111…, Costo de Ventas → cuenta 691111…, Utilidad Bruta, Gastos de Ventas, Gastos de
Personal, etc.). Columnas por período: `Acum. May-26 | % | Acum. Abr-26 | % | (mes) May-26 | %`.
Expresado en **Miles de Soles**.

### Estado de Situación Financiera — hoja `ESF`
Activo / Pasivo / Patrimonio con desglose por código de cuenta (p. ej. `42 - Cuentas por Pagar`,
`171 - Préstamos`, `1711 - Con Garantía`, `171142 - …`). Columnas:
`Acum. May-26 | % | Acum. Abr-26 | % | Var. Acum. | %`.

### Conciliación Bancaria — hoja `Conc. Bco.`
Una columna por cuenta bancaria (`101111 Caja PEN`, `101118 Caja PEN`, `104112 BBVA PEN`,
`104113 IBK PEN`, `104114 BCP PEN`, `104115 CP PEN`, `104116 BN PEN`, `104124 BCP USD`, …).
Filas: `SALDO SEGÚN ESTADO`, `(+) A.1 Remesas en tránsito`, `(+) A.2 Cargos en bancos no registrados`,
`(+) A.3 Cargos en libros no registrados`, `(−) B.1 Cheques girados y no cobrados`, etc.

### Validaciones cruzadas
- Hoja `LM vs BC`: tabla dinámica de saldos por cuenta y por mes (`Apertura, Enero…Mayo, Total`)
  contrastada contra el saldo del BC. Debe cuadrar por analítica.
- Hojas numeradas `10, 12, 13, 14, 16, 17, 18, 20, 28, 29, 33, 37, 40, 41, 42, 43, 46, 47, 50, 59`:
  cada una corresponde a una **clase/cuenta PCGE** y cruza, por analítica, tres saldos:
  `Descripción | Mayor | BC | Conc. Banc.`. El sistema debe reproducir estos cruces y marcar diferencias.
- Otras hojas de apoyo: `Inv.` (inventarios), `Tienda` (ventas tienda), `Prov. Clientes` (provisión de
  clientes/cuentas por cobrar), `Pcge`/`Pcge %`.

## QUÉ CONSTRUIR (módulos)

1. **Modelo de dominio + esquema de BD** para: Plan de cuentas (árbol PCGE), Sucursales, Períodos
   contables, Comprobantes (compras/ventas), Asientos y Movimientos del libro diario/mayor, Balance de
   Comprobación, Conciliación bancaria, Estados financieros y sus mapeos de líneas → cuentas.
2. **Importadores** que lean el Excel real hoja por hoja (streaming) y poblen la BD, con validación,
   idempotencia (re-ejecutable sin duplicar) y reporte de errores por fila.
3. **Motor de mayorización**: a partir de los movimientos, calcular saldos por analítica, sumas del
   mayor y saldos del período (deudor/acreedor).
4. **Balance de Comprobación** generado por el sistema, que cuadre `Σ Deudor = Σ Acreedor` y coincida
   con la hoja `BC` del Excel (tolerancia de redondeo configurable, p. ej. 0.01).
5. **Estados financieros**: generación de ERI (general, mensual y por sucursal) y ESF a partir de un
   **mapa de líneas → rangos de cuentas** configurable (tabla o archivo YAML). Con columnas
   acumuladas del mes actual y anterior, variación y porcentajes.
6. **Conciliación bancaria** por cuenta y **validaciones cruzadas** (Mayor vs BC vs Conciliación) que
   repliquen las hojas numéricas y resalten diferencias.
7. **API REST** (o controladores) para: cargar/importar, consultar plan de cuentas, listar
   comprobantes, ver mayor por cuenta, generar y descargar ERI/ESF/BC (JSON y export a Excel/PDF).
8. **Dashboard de reportes** (frontend): selección de período y sucursal; visualización de ERI, ESF,
   BC y conciliaciones; descarga de reportes.
9. **Exportadores** que reproduzcan los reportes en formato Excel similar al original (openpyxl / POI).

## REGLAS DE NEGOCIO CLAVE

- **Partida doble** obligatoria; rechaza asientos descuadrados.
- **Multimoneda**: registra moneda y tipo de cambio; cuentas MN vs ME. Consolidación en Soles.
- **Multi-sucursal**: cada analítica puede estar asociada a una sucursal por su sufijo; permite
  reportes por sucursal y consolidado.
- **IGV 18%** en compras/ventas gravadas; distingue gravado / exonerado / inafecto / exportación.
- **Numeración**: `Cuo` de compras/ventas con formato `AAMMNNNNN` (año-mes-correlativo).
- **Períodos**: cierre mensual; el saldo final de un mes es el saldo inicial del siguiente
  (`Apertura`). El Excel es de **Mayo 2026** con acumulados desde Enero.
- Todos los importes de estados financieros van en **Miles de Soles** (documenta el factor de escala).

## PLAN POR FASES (implementa en este orden, confirmando al terminar cada fase)

**Fase 0 — Exploración y andamiaje.** Inspecciona el Excel (lista hojas, dimensiones y encabezados
reales con un script de sondeo en `scripts/`). Crea la estructura del proyecto, configuración,
conexión a BD, migraciones vacías, linters, formateador y CI local (tests). Entrega un `README.md`
con cómo correr todo en JetBrains.

**Fase 1 — Plan de cuentas.** Modela y migra el árbol PCGE. Importa `Pcge`. Prueba: cuenta cargada,
jerarquía válida (cada nivel es prefijo del anterior), nº de analíticas > 0.

**Fase 2 — Comprobantes.** Modela e importa `RC` y `RV`. Valida totales (Base + IGV = Importe) por
comprobante; reporta filas inconsistentes. Prueba contra sumas de control del Excel.

**Fase 3 — Libro Mayor y mayorización.** Importa `LM May-26` en streaming. Calcula saldos por
analítica y por mes. Prueba: `Σ Débito = Σ Crédito` global.

**Fase 4 — Balance de Comprobación.** Genera el BC del sistema y compáralo celda a celda con la hoja
`BC` (dentro de tolerancia). Reporta diferencias. Prueba: BC cuadra y coincide con el Excel.

**Fase 5 — Estados financieros.** Define el mapa líneas→cuentas (YAML). Genera ERI general, ERI por
sucursal y ESF; compara los totales principales (Utilidad Bruta, Total Activo, etc.) con el Excel.
Prueba: totales dentro de tolerancia.

**Fase 6 — Conciliación y validaciones cruzadas.** Implementa `Conc. Bco.`, `LM vs BC` y las hojas
numeradas por clase (Mayor vs BC vs Conc.). Marca diferencias.

**Fase 7 — API + Dashboard + Exportadores.** Expón endpoints, construye el dashboard de reportes y los
exportadores a Excel/PDF.

**Fase 8 — Pulido.** Cobertura de pruebas, manejo de errores, documentación, datos de ejemplo, seeds.

## CRITERIOS DE ACEPTACIÓN (defínelos como tests automatizados)

- Importar el Excel completo sin errores no controlados y de forma idempotente.
- `Σ Débito = Σ Crédito` en el libro mayor y `Σ Deudor = Σ Acreedor` en el BC generado.
- El BC generado coincide con la hoja `BC` del Excel dentro de la tolerancia de redondeo.
- Utilidad Bruta y demás subtotales del ERI, y Total Activo = Total Pasivo + Patrimonio del ESF,
  coinciden con el Excel dentro de tolerancia.
- Los cruces Mayor vs BC vs Conciliación arrojan diferencia 0 (o la reportan explícitamente).
- Reportes descargables (ERI, ESF, BC) generados desde el sistema.

## CONVENCIONES DE INGENIERÍA

- Arquitectura por capas: `domain` (entidades/reglas), `application` (casos de uso/servicios),
  `infrastructure` (BD, Excel, API), `interfaces` (API/CLI/UI). Sin lógica de negocio en controladores.
- Usa **Decimal** (no float) para todos los importes; define la política de redondeo (2 decimales,
  HALF_UP) en un solo lugar.
- Migraciones versionadas; nada de crear tablas “a mano”.
- Pruebas unitarias por regla de negocio y de integración por importador; usa fixtures pequeños
  derivados del Excel real.
- Commits pequeños y descriptivos por fase. Un `Makefile`/tareas para: `install`, `migrate`, `import`,
  `test`, `run`, `lint`.
- Idioma del dominio en español (nombres de tablas/campos como `cuenta`, `analitica`, `comprobante`,
  `movimiento`, `balance_comprobacion`) para que sea legible por contadores.

## CÓMO EMPEZAR

1. Confirma la pila elegida (A o B) y hazme 3–5 preguntas de aclaración solo si son bloqueantes
   (motor de BD, si quieres UI ahora o después, alcance mínimo del MVP).
2. Ejecuta la **Fase 0**: sondea el Excel con un script y muéstrame las hojas, dimensiones y
   encabezados reales antes de escribir modelos, para confirmar el esquema.
3. Propón el modelo de datos (diagrama o descripción) y espera mi visto bueno antes de la Fase 1.
4. Avanza fase por fase; al terminar cada una, corre las pruebas y resume qué quedó y qué sigue.

Trabaja de forma incremental, prioriza la corrección numérica sobre la velocidad, y no inventes
columnas: básate en la estructura real del Excel descrita arriba y en lo que confirmes en la Fase 0.
