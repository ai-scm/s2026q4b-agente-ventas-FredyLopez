
import os

from dotenv import load_dotenv
from langchain_core.tools import tool
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from agente_ventas.config import MCP_SERVER_ENV


load_dotenv()

# Configuración del servidor MCP que ya probamos con Docker.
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


@tool
async def consultar_postgresql(sql: str) -> str:
    """Ejecuta una consulta SQL de solo lectura en la base de datos de ventas."""
    print("\n========== CONSULTA SQL GENERADA ==========")
    print(sql)
    print("===========================================\n")

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                "execute_sql",
                arguments={"sql": sql},
            )

            return "\n".join(
                item.text
                for item in result.content
                if hasattr(item, "text")
            )
