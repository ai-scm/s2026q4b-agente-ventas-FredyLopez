
import asyncio

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_aws import ChatBedrockConverse

from agente_ventas.mcp_tools import consultar_postgresql

from agente_ventas.chart_tools import generar_grafico_barras

from agente_ventas.export_tools import exportar_reporte


load_dotenv()

# Modelo de Amazon Bedrock
model = ChatBedrockConverse(
    model_id="us.amazon.nova-2-lite-v1:0",
    region_name="us-east-1",
    temperature=0.2,
    max_tokens=1000,
)

SYSTEM_PROMPT = """
Eres un agente especializado en análisis de ventas.

Tu fuente de información es una base de datos PostgreSQL
que contiene una tabla llamada ventas.

La tabla tiene las siguientes columnas:
- id
- fecha
- cliente
- producto
- categoria
- cantidad
- precio_unitario
- region
- canal
- vendedor

Reglas:
1. Utiliza consultar_postgresql cuando necesites
   información de las ventas.
2. No inventes cifras ni resultados.
3. Calcula los ingresos como cantidad * precio_unitario.
4. Utiliza SQL compatible con PostgreSQL.
5. Solo realiza consultas SELECT.
6. Explica los resultados de manera clara y concisa.
7. Si la pregunta no requiere consultar la base de datos,
   puedes responder directamente.
8. Cuando el usuario solicite un gráfico, primero consulta
   los datos mediante consultar_postgresql.
9. Utiliza generar_grafico_barras para visualizar los resultados.
10. Usa exclusivamente los datos obtenidos de PostgreSQL.
11. En el gráfico, utiliza etiquetas descriptivas y valores numéricos.
12. Informa al usuario dónde quedó guardado el archivo PNG.
13. Cuando el usuario solicite exportar resultados,
    consulta primero PostgreSQL.
14. Utiliza exportar_reporte para generar el archivo.
15. Envía a la herramienta los nombres de las columnas
    y las filas obtenidas de la consulta.
16. No inventes ni modifiques los datos exportados.
17. Si el usuario no especifica formato, utiliza Excel.
18. Informa la ruta del archivo generado.
"""

# Construcción del agente
agent = create_agent(
    model=model,
    tools=[
        consultar_postgresql,
        generar_grafico_barras,
        exportar_reporte,
    ],
    system_prompt=SYSTEM_PROMPT,
)


async def preguntar(pregunta: str) -> str:
    """Envía una pregunta al agente y devuelve su respuesta."""

    result = await agent.ainvoke({
        "messages": [
            {"role": "user", "content": pregunta}
        ]
    })

    return result["messages"][-1].content


if __name__ == "__main__":
    pregunta = (
        "Consulta las ventas agrupadas por región, "
        "incluyendo la cantidad de ventas y los ingresos. "
        "Exporta los resultados a Excel."
    )

    print(f"\nPregunta: {pregunta}\n")
    print("Respuesta del agente:\n")

    respuesta = asyncio.run(preguntar(pregunta))
    print(respuesta)
