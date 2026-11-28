
import asyncio

from langchain_core.tools import tool
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from agente_ventas.config import MCP_SERVER_ENV


server_params = StdioServerParameters(
    command="docker",
    args=[
        "run",
        "-i",
        "--rm",
        "-e",
        "DATABASE_URI",
        "crystaldba/postgres-mcp",
        "--access-mode=restricted",
    ],
    env=MCP_SERVER_ENV,
)


async def _ejecutar_consulta(sql: str) -> str:
    """Abre una sesión MCP, ejecuta SQL y devuelve el resultado."""

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                "execute_sql",
                arguments={"sql": sql},
            )

            if result.isError:
                return "\n".join(
                    item.text
                    for item in result.content
                    if hasattr(item, "text")
                )

            return "\n".join(
                item.text
                for item in result.content
                if hasattr(item, "text")
            )


@tool
def consultar_postgresql(sql: str) -> str:
    """Ejecuta consultas SQL de solo lectura en PostgreSQL."""

    print("\n========== CONSULTA SQL GENERADA ==========")
    print(sql)
    print("===========================================\n", flush=True)

    try:
        resultado = asyncio.run(_ejecutar_consulta(sql))

        print("========== RESULTADO MCP ==========")
        print(resultado)
        print("===================================\n", flush=True)

        return resultado

    except Exception as error:
        print(f"Error al consultar PostgreSQL mediante MCP: {error}", flush=True)
        return f"Error al ejecutar la consulta en PostgreSQL: {error}"
