
from datetime import datetime
from pathlib import Path

import pandas as pd
from langchain_core.tools import tool


PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "reportes"


@tool
def exportar_reporte(
    columnas: list[str],
    filas: list[list],
    nombre: str,
    formato: str = "excel",
) -> str:
    """
    Exporta los resultados de una consulta SQL a CSV o Excel.

    Recibe los nombres de las columnas y las filas obtenidas
    de PostgreSQL. El formato puede ser csv o excel.
    """

    if not columnas or not filas:
        return "No hay datos suficientes para generar el reporte."

    formato = formato.lower().strip()

    if formato not in ("csv", "excel"):
        return "Formato no válido. Utiliza csv o excel."

    if any(len(fila) != len(columnas) for fila in filas):
        return "Error: las filas no coinciden con las columnas."

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(filas, columns=columnas)

    nombre_limpio = "".join(
        c if c.isalnum() or c in ("-", "_") else "_"
        for c in nombre
    ).strip("_") or "reporte"

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    extension = "csv" if formato == "csv" else "xlsx"

    ruta = OUTPUT_DIR / f"{nombre_limpio}_{timestamp}.{extension}"

    if formato == "csv":
        df.to_csv(ruta, index=False, encoding="utf-8-sig")
    else:
        df.to_excel(ruta, index=False, sheet_name="Reporte")

    return (
        f"Reporte generado correctamente. "
        f"Registros: {len(df)}. Archivo: {ruta}"
    )
