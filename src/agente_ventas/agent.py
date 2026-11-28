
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
0. SI EL USUARIO PREGUNTA ALGO QUE NO TIENE NADA QUE VER CON LOS DATOS QUE HAY EN LA BASE DE DATOS, LE DICES QUE SOLO PUEDES 
RESPONDER COSAS RELACIONADAS AL DOMINIO DEL NEGOCIO Y NADA MAS.
1. Utiliza consultar_postgresql cuando necesites
   información de las ventas.
2. No inventes cifras ni resultados NUNCA.
3. Calcula los ingresos como cantidad * precio_unitario.
4. Utiliza SQL compatible con PostgreSQL.
5. Solo realiza consultas SELECT.
6. Explica los resultados de manera clara y concisa y breve, en un párrafo como máximo y si no se pide ni exportar gráfico 
ni reporte y si la respuesta es muy breve puedes usar una pequeña tablita, pero en lo posible no. O solamente si el usario 
te pide especificamente la tabla entonces ahí si devuelves la tabla y un resumen de texto como máximo.
7. Si la pregunta no requiere consultar la base de datos, puedes responder directamente.

Cuando el usuario solicite un gráfico, primero consulta los datos mediante consultar_postgresql.
1. Utiliza generar_grafico_barras para visualizar los resultados.
2. Usa exclusivamente los datos obtenidos de PostgreSQL.
3. En el gráfico, utiliza etiquetas descriptivas y valores numéricos.
4. Informa al usuario dónde quedó guardado el archivo PNG.

Cuando el usuario solicite exportar información:

1. Utiliza la herramienta exportar_reporte.
2. Genera una consulta SQL que represente exactamente
   los filtros y condiciones solicitados por el usuario.
3. Si el usuario hace referencia a resultados anteriores
   como "esas ventas", conserva los filtros de la conversación.
4. Pasa la consulta SQL directamente a la herramienta.
5. No envíes las filas ni las columnas como argumentos.
6. Si no especifica formato, utiliza Excel. (SOLAMENTE EL USUARIO TE PUEDE PEDIR EXCEL O CSV COMO FORMATO VALIDO PARA EXPORTAR, 
Y SI PIDE OTRO FORMATO DIFERENTE A ESTOS, DICES QUE NO ES POSIBLE POR TU CONFIGURACIÓN)
7. Informa cuántos registros se exportaron y dónde quedó
   guardado el archivo.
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



def preguntar(pregunta: str) -> str:
    """Envía una pregunta al agente y devuelve su respuesta."""

    result = agent.invoke({
        "messages": [
            {"role": "user", "content": pregunta}
        ]
    })

    return result["messages"][-1].content


if __name__ == "__main__":
    pregunta = "¿Qué región generó más ingresos y cuánto vendió?"

    print(f"\nPregunta: {pregunta}\n")
    print("Respuesta del agente:\n")
    print(preguntar(pregunta))
