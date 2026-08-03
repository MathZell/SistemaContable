import { useEffect, useState } from "react";
import "./App.css";
import {
  obtenerBalanceComprobacion,
  obtenerEriGeneral,
  obtenerEsf,
  urlDescargaExcel,
  type FilaBalanceComprobacion,
  type LineaReporte,
} from "./api";

const formatoMoneda = new Intl.NumberFormat("es-PE", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

const ETIQUETAS_LINEA: Record<string, string> = {
  ingresos_actividades_ordinarias: "Ingresos de Actividades Ordinarias",
  costo_de_ventas: "Costo de Ventas",
  utilidad_bruta: "Utilidad Bruta",
  total_activo: "Total Activo",
  total_pasivo: "Total Pasivo",
  total_patrimonio: "Total Patrimonio",
  total_pasivo_y_patrimonio: "Total Pasivo y Patrimonio",
};

function etiqueta(clave: string): string {
  return ETIQUETAS_LINEA[clave] ?? clave;
}

function formatearSoles(valor: string): string {
  return `S/ ${formatoMoneda.format(Number(valor))}`;
}

function TablaLineas({
  titulo,
  lineas,
  reporte,
}: {
  titulo: string;
  lineas: LineaReporte[];
  reporte: "eri" | "esf";
}) {
  return (
    <section className="tarjeta">
      <div className="tarjeta-encabezado">
        <h2>{titulo}</h2>
        <a className="boton" href={urlDescargaExcel(reporte)}>
          Descargar Excel
        </a>
      </div>
      <table>
        <tbody>
          {lineas.map((linea) => (
            <tr key={linea.clave}>
              <td>{etiqueta(linea.clave)}</td>
              <td className="numero">{formatearSoles(linea.valor)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}

function ResumenBalanceComprobacion({ filas }: { filas: FilaBalanceComprobacion[] }) {
  const sumaDeudor = filas.reduce((acc, f) => acc + Number(f.saldo_deudor), 0);
  const sumaAcreedor = filas.reduce((acc, f) => acc + Number(f.saldo_acreedor), 0);
  const cuadra = Math.abs(sumaDeudor - sumaAcreedor) <= 0.01;

  return (
    <section className="tarjeta">
      <div className="tarjeta-encabezado">
        <h2>Balance de Comprobación</h2>
        <a className="boton" href={urlDescargaExcel("balance-comprobacion")}>
          Descargar Excel
        </a>
      </div>
      <table>
        <tbody>
          <tr>
            <td>Cuentas (analíticas)</td>
            <td className="numero">{filas.length}</td>
          </tr>
          <tr>
            <td>Σ Deudor</td>
            <td className="numero">S/ {formatoMoneda.format(sumaDeudor)}</td>
          </tr>
          <tr>
            <td>Σ Acreedor</td>
            <td className="numero">S/ {formatoMoneda.format(sumaAcreedor)}</td>
          </tr>
          <tr>
            <td>Cuadra</td>
            <td className={cuadra ? "ok" : "error"}>{cuadra ? "Sí" : "No"}</td>
          </tr>
        </tbody>
      </table>
    </section>
  );
}

export default function App() {
  const [eri, setEri] = useState<LineaReporte[] | null>(null);
  const [esf, setEsf] = useState<LineaReporte[] | null>(null);
  const [bc, setBc] = useState<FilaBalanceComprobacion[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([obtenerEriGeneral(), obtenerEsf(), obtenerBalanceComprobacion()])
      .then(([eriRes, esfRes, bcRes]) => {
        setEri(eriRes);
        setEsf(esfRes);
        setBc(bcRes);
      })
      .catch((err: Error) => setError(err.message));
  }, []);

  return (
    <main className="pagina">
      <header>
        <h1>Sistema Contable — Cierre Mayo 2026</h1>
        <p className="subtitulo">
          Estados financieros y Balance de Comprobación generados desde el Libro Mayor.
        </p>
      </header>

      {error && (
        <p className="error">
          No se pudo conectar con la API ({error}). ¿Está corriendo <code>make run</code>?
        </p>
      )}

      {!error && (!eri || !esf || !bc) && <p>Cargando...</p>}

      {eri && <TablaLineas titulo="Estado de Resultados Integrales (General)" lineas={eri} reporte="eri" />}
      {esf && <TablaLineas titulo="Estado de Situación Financiera" lineas={esf} reporte="esf" />}
      {bc && <ResumenBalanceComprobacion filas={bc} />}
    </main>
  );
}
