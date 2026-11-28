
from datetime import datetime
from pathlib import Path

import pandas as pd
import psycopg
from langchain_core.tools import tool

from agente_ventas.config import MCP_SERVER_ENV


PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "reportes"


@tool
def exportar_reporte(
    sql: str,
    nombre: str = "reporte_ventas",
    formato: str = "excel",
) -> str:
    """
    Ejecuta una consulta SELECT de ventas y exporta directamente
    sus resultados a CSV o Excel.

    Recibe el SQL, el nombre del reporte y el formato.
    No necesita recibir las filas ni las columnas manualmente.
    """

    print("\n========== INICIO DE EXPORTACIÓN ==========", flush=True)
    print(f"SQL: {sql}", flush=True)

    try:
        consulta = sql.strip()

        # Validación básica: solo permitir consultas de lectura.
        if not consulta.upper().startswith(("SELECT", "WITH")):
            return "Error: solo se permiten consultas SELECT o WITH."

        # Evitar múltiples sentencias SQL.
        if ";" in consulta.rstrip(";"):
            return "Error: solo se permite una sentencia SQL."

        formato = formato.lower().strip()

        if formato not in ("csv", "excel"):
            return "Formato no válido. Utiliza csv o excel."

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        print("Conectando a PostgreSQL...", flush=True)

        # Conexión de solo lectura.
        with psycopg.connect(
            MCP_SERVER_ENV["DATABASE_URI"]
        ) as connection:

            with connection.cursor() as cursor:
                cursor.execute("SET TRANSACTION READ ONLY")
                cursor.execute(consulta)

                columnas = [column.name for column in cursor.description]
                filas = cursor.fetchall()

        print(f"Registros recuperados: {len(filas)}", flush=True)

        if not filas:
            return "La consulta no devolvió registros para exportar."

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

        print(f"Archivo generado: {ruta}", flush=True)
        print("========== EXPORTACIÓN FINALIZADA ==========\n", flush=True)

        return (
            f"Reporte generado correctamente. "
            f"Se exportaron {len(df)} registros. "
            f"Archivo: {ruta}"
        )

    except Exception as error:
        print(f"ERROR EN EXPORTACIÓN: {error}", flush=True)
        return f"No se pudo generar el reporte: {error}"
