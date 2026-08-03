const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

export interface LineaReporte {
  clave: string;
  valor: string;
}

export interface FilaBalanceComprobacion {
  codigo: string;
  saldo_inicial_deudor: string;
  saldo_inicial_acreedor: string;
  movimientos_debe: string;
  movimientos_haber: string;
  sumas_deudor: string;
  sumas_acreedor: string;
  saldo_deudor: string;
  saldo_acreedor: string;
}

async function obtenerJson<T>(ruta: string): Promise<T> {
  const respuesta = await fetch(`${API_URL}${ruta}`);
  if (!respuesta.ok) {
    throw new Error(`${ruta}: HTTP ${respuesta.status}`);
  }
  return respuesta.json() as Promise<T>;
}

export function obtenerEriGeneral(): Promise<LineaReporte[]> {
  return obtenerJson<LineaReporte[]>("/reportes/eri");
}

export function obtenerEsf(): Promise<LineaReporte[]> {
  return obtenerJson<LineaReporte[]>("/reportes/esf");
}

export function obtenerBalanceComprobacion(): Promise<FilaBalanceComprobacion[]> {
  return obtenerJson<FilaBalanceComprobacion[]>("/reportes/balance-comprobacion");
}

export function urlDescargaExcel(reporte: "balance-comprobacion" | "eri" | "esf"): string {
  return `${API_URL}/reportes/${reporte}/excel`;
}
