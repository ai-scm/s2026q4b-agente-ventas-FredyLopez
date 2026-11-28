
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from langchain_core.tools import tool


# Carpeta donde se guardarán los gráficos
PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "graficos"


@tool
def generar_grafico_barras(
    titulo: str,
    etiquetas: list[str],
    valores: list[float],
    etiqueta_x: str = "Categoría",
    etiqueta_y: str = "Valor",
) -> str:
    """
    Genera un gráfico de barras a partir de etiquetas y valores.

    Utiliza esta herramienta cuando el usuario solicite un gráfico
    o una visualización de los resultados de ventas.
    """

    if not etiquetas or not valores:
        return "No hay datos suficientes para generar el gráfico."

    if len(etiquetas) != len(valores):
        return "Error: las etiquetas y los valores deben tener la misma longitud."

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    nombre_archivo = (
        f"grafico_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.png"
    )
    ruta = OUTPUT_DIR / nombre_archivo

    plt.figure(figsize=(10, 6))
    plt.bar(etiquetas, valores)

    plt.title(titulo)
    plt.xlabel(etiqueta_x)
    plt.ylabel(etiqueta_y)
    plt.xticks(rotation=30, ha="right")
    plt.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    plt.savefig(ruta, dpi=150)
    plt.close()

    return f"Gráfico generado correctamente: {ruta}"
