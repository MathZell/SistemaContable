# Dashboard — Sistema Contable

Página única (React + Vite + TypeScript) que consulta la API del backend y muestra el
Estado de Resultados Integrales (ERI General), el Estado de Situación Financiera (ESF) y
un resumen del Balance de Comprobación, con enlaces de descarga a Excel para cada uno.

## Cómo correr

1. Backend corriendo en otra terminal: `make run` desde la raíz del proyecto (o
   `uv run uvicorn sistema_contable.interfaces.api.main:app --reload`).
2. Copia `.env.example` a `.env` si necesitas apuntar a una API en otra URL
   (por defecto `http://127.0.0.1:8000`).
3. Desde la raíz del proyecto: `make frontend-install` (una vez) y luego
   `make frontend-run` — o, dentro de `frontend/`: `npm install && npm run dev`.
4. Abre `http://127.0.0.1:5173`.

## Alcance actual

Muestra el período único disponible en los datos importados (Mayo 2026). No hay selector
de período/sucursal: el dataset actual solo cubre un mes, y el ERI por sucursal quedó fuera
de alcance por falta de un campo confiable para atribuir movimientos a una tienda (ver
`README.md` de la raíz, hallazgos de la Fase 5). Se añadirán cuando haya datos multi-período.
