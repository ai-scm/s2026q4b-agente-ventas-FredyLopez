
import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from agente_ventas.config import MCP_SERVER_ENV


async def main():
    server = StdioServerParameters(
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

    async with stdio_client(server) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:

            await session.initialize()

            print("\nConexión MCP establecida.")

            # Descubrir herramientas
            response = await session.list_tools()

            print("\nHerramientas disponibles:")
            for tool in response.tools:
                print(f"- {tool.name}")

            # Ejecutar una consulta SQL
            print("\nEjecutando consulta de ventas...")

            result = await session.call_tool(
                "execute_sql",
                arguments={
                    "sql": """
                        SELECT
                            region,
                            COUNT(*) AS total_ventas,
                            SUM(cantidad * precio_unitario) AS ingresos
                        FROM ventas
                        GROUP BY region
                        ORDER BY ingresos DESC;
                    """
                },
            )

            print("\nResultado:")
            for content in result.content:
                if hasattr(content, "text"):
                    print(content.text)


if __name__ == "__main__":
    asyncio.run(main())
