# Sistema Contable (PCGE Perú)

Sistema de contabilidad y cierre financiero mensual que reemplaza el proceso manual en Excel:
importa el Registro de Compras/Ventas, el Libro Mayor y el Plan de Cuentas PCGE, mayoriza,
genera el Balance de Comprobación y los Estados Financieros (ERI/ESF), y valida todo por
partida doble contra el Excel de origen.

Ver `ESPECIFICACION.md` para el detalle completo del encargo (estructura del Excel, reglas de
negocio, fases y criterios de aceptación).

## Pila tecnológica

- Backend/API: Python 3.12 + FastAPI
- ORM + migraciones: SQLAlchemy 2.0 + Alembic
- Validación: Pydantic v2
- Base de datos: SQLite en desarrollo (código compatible con PostgreSQL para producción)
- Importación de Excel: pandas + openpyxl
- Pruebas: pytest
- Gestor de entorno: uv

## Estructura del proyecto

```
src/sistema_contable/
  domain/            entidades y reglas de negocio (sin dependencias externas)
  application/        casos de uso / servicios (importadores, mayorización, cierre)
  infrastructure/
    db/                modelos SQLAlchemy, sesión, Alembic
    excel/             lectores de cada hoja del Excel origen
  interfaces/
    api/               endpoints FastAPI
    cli/                comandos de línea de comandos
alembic/               migraciones versionadas
scripts/                scripts de exploración/sondeo (no tocan la BD)
tests/
  unit/                 pruebas de reglas de negocio
  integration/           pruebas de importadores contra el Excel real
config/                mapas de líneas de reporte → cuentas (YAML), Fase 5
data/                   coloca aquí el Excel origen (no se versiona en git)
frontend/               dashboard de reportes (Fase 7)
```

## Cómo correr el proyecto (JetBrains / terminal)

1. Coloca el Excel de origen en `./data/00__Mayo_2026_-_Import_Estado_Financiero.xlsx`.
2. Copia `.env.example` a `.env` y ajusta si hace falta.
3. Instala dependencias:
   ```bash
   make install       # equivalente a: uv sync
   ```
4. Aplica las migraciones:
   ```bash
   make migrate        # equivalente a: uv run alembic upgrade head
   ```
5. Corre las pruebas:
   ```bash
   make test            # equivalente a: uv run pytest
   ```
6. Levanta la API:
   ```bash
   make run              # http://127.0.0.1:8000/salud — docs interactivas en /docs
   ```
7. (Opcional) Levanta el dashboard en otra terminal:
   ```bash
   make frontend-install   # una vez
   make frontend-run       # http://127.0.0.1:5173
   ```

> **Importante después de cada `make migrate`:** las migraciones de Alembic solo cambian el
> esquema (agregan/quitan columnas), nunca rellenan datos — no pueden, porque el dato sale del
> Excel, no de la propia base de datos. Si migras una base de datos que ya tenía filas antes de
> que se agregara una columna nueva (p. ej. `cuenta.categoria_ef`/`seccion_ef` de la Fase 5),
> esa columna queda en `NULL` hasta que vuelvas a correr `make import` (o el importador
> específico, como `scripts/importar_pcge.py`) — son todos idempotentes, así que repetirlos no
> duplica nada. Si un reporte generado (ERI/ESF/BC) te da todo en cero, esto es lo primero a
> revisar antes de sospechar un bug: `make migrate && make import`.

En PyCharm: abre la carpeta del proyecto, selecciona el intérprete `.venv` que crea `uv sync`
(Settings → Python Interpreter → Add → Existing → `.venv/bin/python`), y usa las configuraciones
de ejecución de pytest/uvicorn normales del IDE, o el terminal integrado con los comandos `make`.

## Hallazgos de la Fase 0 (sondeo del Excel real)

Sondeado con `scripts/explore_excel.py` (`uv run python scripts/explore_excel.py`). Confirma:

- **41 hojas**, exactamente las descritas en la especificación (ver lista completa en
  `tests/integration/test_explore_excel.py`, que las verifica con una prueba automatizada).
- **`Pcge`** (1915 filas, 29 columnas): encabezados en fila 1, datos desde fila 2. Además de las
  10 columnas jerárquicas descritas en la especificación, trae columnas derivadas útiles para
  reportes (`Categoría`, `Elemento`, `Partidas`, `Rubros`, y las concatenaciones
  `"código - nombre"` por nivel).
- **`RC`** (774 filas, 28 columnas): encabezados repartidos en **3 filas** (1–3), datos desde
  fila 4. `Cuo` con formato `AAMMNNNNN` confirmado (p. ej. `260100001` = 2026-01, correlativo 1).
- **`RV`** (5148 filas, 22 columnas): encabezados en **2 filas** (1–2), datos desde fila 3.
- **`LM May-26`** (47107 filas, 45 columnas): hoja gigante, encabezados en fila 1, datos desde
  fila 2. `Cuenta Contable` viene como `"101111\xa0Caja Soles"` (con espacio irrompible, no
  espacio normal — el importador debe normalizarlo). También trae ya una columna `Analítica`
  con formato `"101111 - caja soles"`.
- **`BC` / `BC (Bal)`** (169 y 173 filas, 20 columnas): encabezados en 2 filas (1–2), datos desde
  fila 3. Confirma las columnas: Saldos Iniciales (Deudor/Acreedor), Movimientos del mes
  (Debe/Haber), Eliminación (Debe/Haber), Sumas del Mayor (Deudor/Acreedor), Saldos del Mayor
  (Deudor/Acreedor), y columnas adicionales de clasificación (Activo/Pasivo/Pérdidas/Ganancias).
- **`ESF`** y **`ERI General` / `ERI Mensual`**: encabezados de negocio en filas 2–7 (nombre de
  empresa, título, período, "Expresado en Miles de Soles"), fila de encabezados de columnas en
  fila 9 (ESF) o fila 7 (ERI). Las líneas son jerárquicas por **indentación textual**, sin una
  columna de nivel explícita: las hojas de detalle contienen filas de agrupador (sin código) y
  filas hoja con formato `"código - nombre"` (p. ej. `701111 - ventas generales`). Por eso el
  mapa líneas→cuentas de la Fase 5 se define a mano en YAML, no se infiere automáticamente del
  Excel.
- **`Conc. Bco.`** (73 filas, 12 columnas): una columna por cuenta bancaria desde la columna E
  (fila 7), con la fila `SALDO SEGÚN ESTADO` y las partidas `A.1..A.3` / `B.1..B.3`. Además trae,
  más abajo en la misma hoja, detalle de movimientos por partida (fecha/documento/concepto).
- **`LM vs BC`**: tabla dinámica de saldos por analítica y mes (Apertura..Mayo, Total) junto a una
  segunda tabla con la diferencia contra BC — confirma el patrón que replican las hojas numeradas.
- **Hojas numeradas** (`10`, `12`, ... `59`): confirman el patrón de 3 columnas
  `Descripción | Mayor | BC | Conc. Banc.` desde la fila 3/4, una fila por analítica.
- **`Inv.`** (46801 filas) y **`Prov. Clientes`** (34522 filas): confirmadas como hojas de apoyo,
  no forman parte del ciclo contable central (no se prioriza su importación en las fases 1–6).
- Nota: la hoja `Conc. Bco.` titula la empresa como "Maquinarias del Perú HRI S.A.C.", mientras
  que `ESF`/`ERI General` titulan "Import Export Pucallpa S.A.C." — inconsistencia del Excel
  origen (posible plantilla reutilizada entre entidades del grupo); no afecta la estructura de
  columnas, se deja documentado para no interpretarlo como error del importador.

El archivo de origen contiene datos reales de negocio (razones sociales, RUC, importes). Por eso
`data/*.xlsx` está en `.gitignore`: no se versiona en el repositorio.

## Fase 1 — Plan de cuentas: hallazgo de calidad de datos

Al validar "cada nivel es prefijo del siguiente" contra las 1894 filas reales de `Pcge`
apareció una inconsistencia real del Excel origen: la columna **"Sub Divis." (nivel 4)** no es
prefijo de la propia Analítica de su fila en **437 de 1894 filas (~23%)**, sobre todo en cuentas
de gasto por centro de costo (`94xxx`, `95xxx`...). Además, un mismo código de 5 dígitos de
Sub Divisionaria puede repetirse bajo distintas Sub Cuentas padre con nombres distintos (p. ej.
`94200` es a la vez "Remuneraciones" bajo una Sub Cuenta y "Otras Remuneraciones" bajo otra) — el
código de 5 dígitos **no es único a nivel global** en esta hoja.

Decisión de diseño: el árbol `Cuenta` se construye respetando la cadena Cta→SubCta→Divis→
SubDivis→Anal **tal como la da cada fila** (no se deriva por truncado de la Analítica), y la
unicidad se define sobre `(parent_id, codigo)`, no sobre `codigo` solo. La función
`es_prefijo_valido` del dominio sigue evaluando la consistencia de prefijo, pero solo como
**diagnóstico** (`advertencias_prefijo` en el resultado de la importación): no rechaza filas,
porque hacerlo violaría el criterio de aceptación "importar el Excel completo sin errores no
controlados". El importador es idempotente: una segunda ejecución no crea filas nuevas.

## Fase 2 — Comprobantes (RC/RV): hallazgos de calidad de datos

- **`Base + IGV = Importe Total` cuadra al 100%** en las 760 filas de `RC` y las 5136 filas de
  `RV` (tolerancia 0.02), verificado antes de programar el importador. `RC` tiene tres pares
  Base/IGV (operación gravada / gravada-y-no-gravada / no gravada) más adquisiciones no
  gravadas, ISC y otros tributos; `RV` sólo un par Base/IGV más exportación, exonerada e
  inafecta. La regla se implementa en `domain.comprobante.cuadra_totales` y se guarda por fila
  (`cuadra: bool`) para poder auditar sin recalcular.
- **`Cuo` no es una clave natural confiable**: colisiona entre comprobantes genuinamente
  distintos (1 caso en RC, 28 en RV — mismo Cuo, distinto cliente/serie/fecha). La clave natural
  real, verificada única sobre el 100% de las filas de ambas hojas, es
  `(tipo_comprobante, serie, numero, numero_doc_identidad)`; esa es la restricción `UNIQUE` usada
  para la idempotencia del importador, no `cuo` (que se conserva como campo indexado, no único,
  para trazabilidad).

## Fase 3 — Libro Mayor y mayorización

- `LM May-26` tiene **47106 filas de datos** (no 47107: el `max_row` de openpyxl incluye una fila
  vacía de cierre). Débito y Crédito son mutuamente excluyentes en el 100% de las filas (nunca
  ambos distintos de cero, nunca ambos cero) y **Σ Débito = Σ Crédito** cuadra exacto tras
  redondear a centavos (la diferencia cruda en floats es ruido de punto flotante, ~5.6e-08).
  `Item` es el correlativo de fila (1..47106, secuencial y único) y se usa como clave de
  idempotencia del importador.
  La columna `Analítica` (formato `"código - nombre"`) es más confiable que `Cuenta Contable`
  (que trae un espacio irrompible) para resolver la cuenta: las 159 analíticas distintas usadas
  en movimientos existen todas en el Plan de Cuentas de la Fase 1 (0 huérfanas).
- El motor de mayorización (`domain.mayorizacion.SaldoCuenta` +
  `application.mayorizar.calcular_saldos_por_cuenta`) agrupa los movimientos por analítica y
  calcula `saldo_deudor`/`saldo_acreedor` como la diferencia entre sumas de débito y crédito —
  base para el Balance de Comprobación de la Fase 4.

## Fase 4 — Balance de Comprobación

- Se confirmó agregando el Libro Mayor por analítica y mes qué significa cada columna de la
  hoja `BC` real: **"Saldos Iniciales"** es el saldo neto (deudor si es positivo, acreedor si es
  negativo) de los movimientos de `Apertura + Enero..Abril`; **"Movimientos del mes"** son las
  sumas brutas de débito/crédito de **Mayo** exclusivamente (no acumulado). "Sumas del Mayor" =
  saldo inicial (ya neto) + movimientos del mes (en bruto); "Saldos del Mayor" = neteo final de
  esas sumas. La columna "Eliminación" vale 0 en el 100% de las 155 filas reales (no hay asientos
  de eliminación de consolidación en este Excel). Esta fórmula, verificada primero con un script
  ad-hoc contra las 155 filas reales, cuadra al 100% dentro de tolerancia 0.01 antes de escribir
  el generador — así que `BC` **no se importa** como fuente de verdad, solo se usa para validar.
- El sistema genera 159 filas (una por analítica con movimientos); la hoja `BC` real solo trae
  155 (más una fila "TOTAL", no numérica, que se descarta al leer). Las 4 analíticas que el
  sistema calcula y el Excel no incluye son cuentas de cierre de resultado
  (`401711` pagos a cuenta, `591112` utilidad del ejercicio, `881111` impuesto a la renta
  corriente, `891111` utilidad) — posteriores al balance de comprobación operativo, por eso
  SUNAT/el contador no las lista ahí. Se documenta como diferencia esperada, no como error.
- `Σ Deudor = Σ Acreedor = S/ 14,177,930.42` en el BC generado, 0 diferencias en las 155 filas
  comparadas contra el Excel. El BC no se persiste en una tabla propia: se calcula on-demand
  desde `Movimiento` (`application.generar_balance_comprobacion`), evitando tener que mantener
  sincronizado un snapshot con los movimientos.

## Fase 5 — Estados financieros (ERI/ESF)

- Pese a que las hojas dicen "Expresado en Miles de Soles", **los valores no están escalados**:
  coinciden 1:1 con las sumas de mayor en Soles reales (verificado con las cuentas 701111 y
  691111 antes de programar nada). Es otra etiqueta heredada del Excel origen que no describe
  los datos reales, como el nombre de empresa inconsistente de la Fase 0; documentado, no
  corregido en el dato.
- **El código de cuenta PCGE no siempre determina la sección del estado financiero.** La cuenta
  `422111` "anticipos a proveedores" está codificada bajo la clase `42` (Cuentas por Pagar,
  normalmente Pasivo) pero el Excel la clasifica como **Activo** — es un anticipo, no una deuda.
  Por eso el mapa de la Fase 5 no usa rangos de código de cuenta: usa la clasificación real que
  ya trae la hoja `Pcge` (columnas `Categoría`/`Elemento`/`Partidas`/`Rubros`), ahora persistida
  en `cuenta.categoria_ef/seccion_ef/partida_ef/rubro_ef` (poblada solo en analíticas). El mapa
  líneas→clasificación configurable pedido por la especificación vive en
  `config/estados_financieros.yaml`.
- **ERI por sucursal queda fuera de esta fase.** La especificación sugiere identificar la
  sucursal por el campo `C.Negocio` del Libro Mayor (mapeable a nombre de tienda vía la hoja
  `Tienda`: `EMP022`→Tienda Pucallpa 1, `EMP023`→Tienda Pucallpa 5, etc.), pero se verificó
  contrastando contra `ERI PCL 1` que **agrupar los movimientos de la cuenta 701111 por
  `C.Negocio` y mes no reproduce las cifras mensuales de esa hoja** (además, `C.Negocio` viene
  vacío en ~60% de las 47106 filas del Libro Mayor). No se encontró en los datos disponibles un
  campo que permita reconstruir el ERI por sucursal de forma confiable, así que no se implementa
  un cálculo que no cuadraría; queda documentado como pendiente de investigación (posiblemente
  requiera cruzar el Libro Mayor con el comprobante de origen en RC/RV, fuera del alcance
  actual).
- **ERI General**: `Ingresos de Actividades Ordinarias = S/ 3,745,440.51` y
  `Utilidad Bruta = S/ 469,574.19`, coinciden con el Excel dentro de tolerancia 0.01.
- **ESF**: `Total Activo = Total Pasivo y Patrimonio = S/ 5,513,709.84`, `Total Patrimonio =
  S/ 1,301,841.41`, coinciden con el Excel; se verifica además la identidad contable
  Activo = Pasivo + Patrimonio sobre los valores generados por el propio sistema.

## Fase 6 — Conciliación bancaria y validaciones cruzadas

- **`Conc. Bco.`**: el bloque resumen (filas 7-15) trae `SALDO SEGÚN ESTADO`, seis partidas
  conciliatorias (`A.1..A.3`, `B.1..B.3`) y `SALDO SEGÚN LIBROS`, una columna por cada una de
  las 8 cuentas bancarias/caja. Se verificó antes de programar que
  `Libros = Estado + suma directa de las 6 partidas` (sin invertir signos pese a los
  prefijos `(+)`/`(−)` de la hoja: el signo correcto ya viene cargado en el valor) — cuadra
  exacto en las 8 cuentas. Aunque las etiquetas de fila dicen "AL 30/04/2026", los valores
  corresponden al cierre de **Mayo** (coinciden con el saldo de mayor de esas cuentas al cierre
  del período, no con su saldo a fin de abril): es otra etiqueta desactualizada del Excel
  origen, como el nombre de empresa de la Fase 0 o "Miles de Soles" de la Fase 5; no se corrige
  el dato, se documenta.
- **Las "hojas numeradas" no tienen el formato uniforme de 4 columnas que describe la
  especificación.** Solo la hoja `10` (clase Efectivo) trae la tabla limpia
  `Descripción | Mayor | BC | Conc. Banc.` que describe el prompt maestro. Las otras 17 hojas
  con cruces (`12,13,14,16,17,18,28,29,37,40,41,42,43,46,47,50,59`) traen en cambio el detalle
  de movimientos de cada analítica seguido de un mini bloque de verificación con filas marcadas
  literalmente `Total`/`BC`/`Diario` en las columnas L-N. Dos hojas más (`20`, `33`) no son
  cruces de analítica en absoluto: `20` es un pivote de costo de inventario por mes/operación y
  `33` es el detalle de activo fijo — se excluyen de la validación cruzada. El sistema reproduce
  ambos formatos reales: `infrastructure.excel.cruces_reader.leer_cruce_efectivo` (hoja `10`) y
  `leer_marcadores_bc` (escaneo genérico de las filas `BC` en las otras 17).
- **Resultado de los cruces**: los 46 marcadores `BC` de las 17 hojas coinciden al 100% con el
  Balance de Comprobación generado en la Fase 4 (una validación independiente, porque lee una
  región completamente distinta del Excel a la hoja `BC`). De las 8 cuentas de la hoja `10`
  (24 comparaciones: Mayor/BC/Conc.Banc), solo hay **1 diferencia esperada**: la cuenta `104124`
  (BCP USD) aparece en dólares nativos en `Conc. Bco.` pero convertida a soles (TC≈3.412) en la
  columna "Conc. Banc." de la hoja `10` — inconsistencia de unidades entre dos hojas del propio
  Excel, no un error del sistema; documentada y afirmada explícitamente en la prueba, no oculta.
- **ERI por sucursal sigue pendiente** (ver Fase 5): no se encontró en esta fase un campo
  adicional que permita reconstruirlo de forma confiable.

## Fase 7 — API + Dashboard + Exportadores

- **API REST (FastAPI)**, documentación interactiva automática en `/docs`:
  - `GET /cuentas`, `GET /cuentas/{codigo}` — Plan de cuentas (por defecto solo analíticas
    imputables, único nivel con código globalmente único, ver hallazgos de la Fase 1).
  - `GET /comprobantes/compras`, `GET /comprobantes/ventas` — paginados (`limite`/`offset`).
  - `GET /mayor/{codigo}` — movimientos del Libro Mayor de una cuenta, paginado.
  - `GET /reportes/{balance-comprobacion,eri,esf}` — JSON; y `.../excel` — descarga `.xlsx`.
  - `POST /importar` — corre el pipeline completo de importación (idempotente; tarda ~1 min
    porque procesa el Libro Mayor de forma síncrona en la misma petición).
- **Exportadores a Excel** (`application/exportar_excel.py`, openpyxl): generan un `.xlsx`
  real por reporte (encabezados en negrita + filas de datos). Son una versión estructurada
  y simplificada, no una réplica pixel-a-pixel del formato original — reproducir el formato
  exacto (fuentes, anchos de columna, fórmulas) del Excel origen se dejó fuera de alcance.
- **Bug real encontrado y corregido durante esta fase**: las pruebas de la API usan
  `TestClient`, que ejecuta las peticiones en un hilo aparte; el fixture de sesión SQLite
  en memoria compartido (`tests/conftest.py`) no estaba preparado para eso y, sin
  `StaticPool` + `check_same_thread=False`, la conexión se corrompía y hacía fallar en
  cascada pruebas de *otros* módulos que corrían después en la misma sesión de pytest —
  no solo las de la API. Corregido y verificado con la suite completa en verde.
- **Dashboard** (`frontend/`, React + Vite + TypeScript): página única que consulta la API
  y muestra ERI General, ESF y un resumen del Balance de Comprobación, con botones de
  descarga a Excel. Verificado en navegador real (Playwright): renderiza los valores
  correctos y la descarga funciona de punta a punta. No tiene selector de período/sucursal
  — el dataset actual es de un solo mes y el ERI por sucursal no está disponible (Fase 5);
  se agregarán cuando haya datos que los respalden, en vez de construir controles que no
  hacen nada.

## Convenciones

- Todos los importes usan `Decimal`, nunca `float`; redondeo `ROUND_HALF_UP` a 2 decimales
  centralizado en `sistema_contable.config`.
- Arquitectura por capas (`domain` no depende de `infrastructure` ni de `interfaces`).
- Dominio nombrado en español (`cuenta`, `analitica`, `comprobante`, `movimiento`,
  `balance_comprobacion`) para que sea legible por contadores.
- Migraciones versionadas con Alembic; nunca se crean tablas a mano.

## Estado actual

- [x] Fase 0 — Exploración y andamiaje
- [x] Fase 1 — Plan de cuentas
- [x] Fase 2 — Comprobantes (RC/RV)
- [x] Fase 3 — Libro Mayor y mayorización
- [x] Fase 4 — Balance de Comprobación
- [x] Fase 5 — Estados financieros (ERI General y ESF; ERI por sucursal pendiente, ver hallazgos)
- [x] Fase 6 — Conciliación y validaciones cruzadas
- [x] Fase 7 — API + Dashboard + Exportadores
- [ ] Fase 8 — Pulido
