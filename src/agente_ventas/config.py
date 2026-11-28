
import os
from urllib.parse import quote_plus
from dotenv import dotenv_values

# Leer las credenciales del archivo .env
config = dotenv_values(".env")

postgres_password = config["MCP_READER_PASSWORD"]

# Construir la URI codificando la contraseña para evitar
# problemas si contiene caracteres especiales.
database_uri = (
    "postgresql://mcp_reader:"
    f"{quote_plus(postgres_password)}"
    "@localhost:5432/ventas_db"
)

# Variables que heredará el proceso del servidor MCP
MCP_SERVER_ENV = {
    **os.environ,
    "DATABASE_URI": database_uri,
}
