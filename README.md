# Agente de análisis de ventas con Agentic AI y MCP

**Taller práctico | 2026**

Asistente conversacional que permite analizar información de ventas mediante preguntas en lenguaje natural, utilizando inteligencia artificial, herramientas especializadas y acceso a una base de datos PostgreSQL.

---

## 1. Contexto y objetivo del proyecto

En muchas organizaciones, obtener información para tomar decisiones comerciales requiere conocimientos de SQL, intervención del equipo de datos o consultas manuales sobre diferentes reportes. Esto puede hacer que el análisis sea lento y limitar el acceso a la información para personas que no tienen conocimientos técnicos.

Para abordar esta necesidad, se desarrolló un asistente de análisis de ventas basado en **Agentic AI**, capaz de interpretar preguntas en lenguaje natural y decidir qué acciones ejecutar para responderlas. El agente puede consultar información almacenada en PostgreSQL mediante Model Context Protocol (MCP), generar gráficos y exportar reportes en formatos CSV y Excel.

El objetivo es demostrar cómo un modelo de lenguaje puede ir más allá de generar respuestas textuales y convertirse en un agente que razona, selecciona herramientas y ejecuta acciones para resolver solicitudes de negocio.

## 2. Funcionalidades principales

La solución permite:

- Consultar información de ventas mediante preguntas en lenguaje natural.
- Generar consultas SQL de lectura para obtener información de PostgreSQL.
- Acceder a la base de datos mediante un servidor MCP.
- Analizar ventas por producto, categoría, región, vendedor y otros atributos.
- Generar gráficos de barras a partir de los resultados.
- Exportar información a archivos CSV y Excel.
- Mantener el contexto de los mensajes durante una conversación activa.
- Interactuar con el agente mediante una interfaz web desarrollada con Streamlit.

## 3. Arquitectura general

La solución está organizada en diferentes componentes que trabajan conjuntamente para recibir las solicitudes, interpretarlas, consultar los datos y entregar resultados.

```mermaid
flowchart TB
    U["Usuario"]
    UI["Streamlit<br/>app.py"]
    AG["Agente LangChain<br/>agent.py + SYSTEM_PROMPT"]
    LLM["Amazon Bedrock<br/>Nova 2 Lite"]
    MCPTOOL["Herramienta consultar_postgresql<br/>mcp_tools.py"]
    MCP["Servidor PostgreSQL MCP<br/>Docker · restricted mode"]
    PG[("PostgreSQL 16<br/>ventas_db · tabla ventas")]
    CHART["Herramienta generar_grafico_barras<br/>chart_tools.py"]
    EXPORT["Herramienta exportar_reporte<br/>export_tools.py"]
    FILES[("Archivos de salida<br/>PNG · CSV · XLSX")]

    U -->|"Pregunta en lenguaje natural"| UI
    UI -->|"Mensajes de la sesión"| AG
    AG <-->|"Razonamiento y selección de herramientas"| LLM
    AG -->|"Invocación de consulta"| MCPTOOL
    MCPTOOL <-->|"Protocolo MCP sobre stdio"| MCP
    MCP <-->|"SQL de lectura"| PG
    MCPTOOL -->|"Resultado de consulta"| AG
    AG -->|"Parámetros del gráfico"| CHART
    CHART -->|"Guarda visualización"| FILES
    AG -->|"SQL y formato"| EXPORT
    EXPORT <-->|"Conexión SQL de solo lectura"| PG
    EXPORT -->|"Guarda reporte"| FILES
    AG -->|"Respuesta y resultados"| UI
    UI -->|"Respuesta, gráficos y descargas"| U
```

### Componentes principales

| Componente                  | Tecnología              | Responsabilidad dentro del proyecto                                         |
| --------------------------- | ----------------------- | --------------------------------------------------------------------------- |
| Interfaz de usuario         | Streamlit               | Recibe las preguntas y presenta respuestas, gráficos y archivos.            |
| Orquestación del agente     | LangChain               | Coordina el modelo de lenguaje y las herramientas disponibles.              |
| Modelo de lenguaje          | Amazon Nova 2 Lite      | Interpreta las solicitudes, razona y decide qué herramientas utilizar.      |
| Servicio de IA              | Amazon Bedrock          | Permite consumir el modelo Nova 2 Lite mediante una API administrada.       |
| Protocolo de herramientas   | MCP                     | Estandariza la comunicación entre el cliente y el servidor de herramientas. |
| Servidor de base de datos   | PostgreSQL MCP          | Expone herramientas para ejecutar consultas sobre PostgreSQL.               |
| Base de datos               | PostgreSQL 16           | Almacena los registros de ventas.                                           |
| Visualización               | Matplotlib              | Genera gráficos a partir de los datos analizados.                           |
| Procesamiento y exportación | Pandas y OpenPyXL       | Procesa los resultados y genera archivos CSV y Excel.                       |
| Contenerización             | Docker y Docker Compose | Ejecuta PostgreSQL y el servidor MCP en contenedores.                       |
| Gestión del entorno         | uv                      | Administra las dependencias y la ejecución del proyecto Python.             |

### Flujo general de funcionamiento

1. El usuario realiza una pregunta desde la interfaz Streamlit.
2. LangChain envía la solicitud al modelo Nova 2 Lite mediante Amazon Bedrock.
3. El modelo interpreta la intención y determina si necesita utilizar alguna herramienta.
4. Cuando requiere información de ventas, invoca la herramienta de consulta PostgreSQL.
5. La herramienta se comunica con el servidor MCP, que ejecuta la consulta sobre PostgreSQL.
6. Los resultados regresan al agente para su interpretación.
7. Si se solicita una visualización o exportación, el agente utiliza la herramienta correspondiente.
8. Finalmente, Streamlit presenta la respuesta y los archivos generados.

## 4. Tecnologías utilizadas

| Tecnología         | ¿Qué es?                                                                                | ¿Cómo se utilizó?                                                                       |
| ------------------ | --------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| Python             | Lenguaje de programación.                                                               | Implementa el agente, las herramientas y la interfaz.                                   |
| uv                 | Gestor de proyectos y dependencias de Python.                                           | Administra el entorno virtual y las librerías del proyecto.                             |
| PostgreSQL         | Sistema gestor de bases de datos relacional.                                            | Almacena los datos de ventas en la tabla `ventas`.                                      |
| Docker             | Plataforma de contenerización.                                                          | Ejecuta PostgreSQL y el servidor MCP sin instalarlos directamente en el sistema.        |
| Docker Compose     | Herramienta para definir y administrar servicios Docker.                                | Facilita el inicio y la detención del servicio PostgreSQL.                              |
| MCP                | Protocolo abierto para conectar aplicaciones de IA con herramientas y fuentes externas. | Permite que el agente invoque las capacidades del servidor PostgreSQL MCP.              |
| PostgreSQL MCP     | Servidor MCP especializado en PostgreSQL.                                               | Expone la herramienta `execute_sql` para ejecutar consultas sobre la base de datos.     |
| LangChain          | Framework para desarrollar aplicaciones con modelos de lenguaje y herramientas.         | Construye y coordina el agente, su prompt y las herramientas disponibles.               |
| Amazon Bedrock     | Servicio administrado de AWS para consumir modelos fundacionales.                       | Proporciona acceso al modelo Nova 2 Lite.                                               |
| Amazon Nova 2 Lite | Modelo de lenguaje de Amazon.                                                           | Interpreta las preguntas, genera argumentos para las herramientas y redacta respuestas. |
| Streamlit          | Framework Python para crear aplicaciones web interactivas.                              | Implementa la interfaz conversacional del asistente.                                    |
| Matplotlib         | Biblioteca de visualización de datos.                                                   | Genera los gráficos de barras solicitados por el usuario.                               |
| Pandas             | Biblioteca para manipulación y análisis de datos.                                       | Organiza los resultados en estructuras tabulares y facilita su exportación.             |
| OpenPyXL           | Biblioteca para trabajar con archivos Excel.                                            | Permite generar reportes en formato `.xlsx`.                                            |

## 5. Estructura del proyecto

La estructura principal del repositorio es la siguiente:

```text
s2026q4b-agente-ventas-FredyLopez/
│
├── src/
│   └── agente_ventas/
│       ├── app.py
│       ├── agent.py
│       ├── config.py
│       ├── mcp_tools.py
│       ├── chart_tools.py
│       └── export_tools.py
│
├── outputs/
│   ├── graficos/
│   └── reportes/
│
├── evidencias/
│
├── docker-compose.yml
├── pyproject.toml
├── uv.lock
├── .env
└── .gitignore
```

### Descripción de los archivos principales

| Archivo              | Descripción                                                                         |
| -------------------- | ----------------------------------------------------------------------------------- |
| `app.py`             | Implementa la interfaz de Streamlit y la interacción con el agente.                 |
| `agent.py`           | Configura el modelo, las herramientas y las instrucciones del agente.               |
| `config.py`          | Centraliza la configuración y las variables de entorno.                             |
| `mcp_tools.py`       | Implementa la comunicación con el servidor PostgreSQL MCP.                          |
| `chart_tools.py`     | Define la herramienta para generar gráficos de barras.                              |
| `export_tools.py`    | Define la herramienta para exportar resultados a CSV y Excel.                       |
| `docker-compose.yml` | Define el servicio PostgreSQL.                                                      |
| `pyproject.toml`     | Declara las dependencias y la configuración del proyecto Python.                    |
| `uv.lock`            | Registra las versiones resueltas de las dependencias.                               |
| `.env`               | Contiene las variables de configuración y credenciales locales. No debe publicarse. |

## 6. Modelo de datos

La solución utiliza PostgreSQL 16 y una base de datos llamada `ventas_db`.

Se creó una tabla denominada `ventas`, que contiene 400 registros sintéticos para simular información comercial.

### Estructura de la tabla

| Campo             | Descripción                                 |
| ----------------- | ------------------------------------------- |
| `id`              | Identificador único del registro de venta.  |
| `fecha`           | Fecha en la que se realizó la venta.        |
| `cliente`         | Nombre del cliente.                         |
| `producto`        | Producto vendido.                           |
| `categoria`       | Categoría a la que pertenece el producto.   |
| `cantidad`        | Unidades vendidas.                          |
| `precio_unitario` | Precio por unidad del producto.             |
| `region`          | Región donde se realizó la venta.           |
| `canal`           | Canal mediante el cual se realizó la venta. |
| `vendedor`        | Persona responsable de la venta.            |

Las regiones incluidas en los datos de prueba son Bogotá, Medellín, Cali, Barranquilla y Tunja.

## 7. Requisitos previos

Antes de ejecutar el proyecto, es necesario contar con:

- Ubuntu o una distribución Linux compatible.
- Python 3.12.
- Docker Engine.
- Docker Compose.
- uv.
- Una cuenta de AWS con acceso a Amazon Bedrock.
- Un token de acceso válido para el modelo configurado.
- Git.

Se pueden verificar las instalaciones con:

```bash
python3 --version
docker --version
docker compose version
uv --version
git --version
```

## 8. Instalación y configuración

### 8.1. Obtener el repositorio

Si el repositorio está publicado:

```bash
git clone https://github.com/ai-scm/s2026q4b-agente-ventas-FredyLopez
cd s2026q4b-agente-ventas-FredyLopez
```

Si ya se tiene el repositorio descargado, basta con ubicarse en su directorio raíz.

### 8.2. Configurar las variables de entorno

Crear un archivo `.env` en la raíz del proyecto.

Este archivo debe contener las variables que utiliza `src/agente_ventas/config.py`, incluyendo la configuración de conexión a PostgreSQL y las credenciales de Amazon Bedrock.

La configuración de AWS utilizada en el laboratorio corresponde a:

| Parámetro          | Valor                        |
| ------------------ | ---------------------------- |
| Región             | `us-east-1`                  |
| Modelo             | `us.amazon.nova-2-lite-v1:0` |
| Variable del token | `AWS_BEARER_TOKEN_BEDROCK`   |

Los nombres exactos de las variables de PostgreSQL deben corresponder a los definidos en `config.py`.

**Importante:** no se deben publicar contraseñas, tokens ni cadenas de conexión. El archivo `.env` debe permanecer excluido del repositorio mediante `.gitignore`.

El token temporal de Bedrock utilizado durante el laboratorio puede expirar. Si esto sucede, será necesario generar o configurar uno nuevo.

### 8.3. Instalar las dependencias

Desde la raíz del proyecto:

```bash
uv sync
```

Este comando crea o actualiza el entorno virtual e instala las dependencias declaradas en el proyecto.

### 8.4. Levantar PostgreSQL

Ejecutar:

```bash
docker compose up -d
```

Comprobar que el contenedor esté activo:

```bash
docker compose ps
```

La solución utiliza PostgreSQL 16 Alpine y la base de datos `ventas_db`.

La tabla `ventas` debe estar inicializada con los registros sintéticos del laboratorio antes de comenzar las consultas.

### 8.5. Ejecutar la aplicación

Iniciar Streamlit con:

```bash
uv run streamlit run src/agente_ventas/app.py
```

La aplicación estará disponible normalmente en:

```text
http://localhost:8501
```

Abrir la dirección en el navegador para comenzar a utilizar el asistente.

## 9. Uso del asistente

Una vez iniciada la aplicación, se pueden realizar preguntas sobre la información almacenada en PostgreSQL.

Algunos ejemplos:

**Consultar ventas de un vendedor**

```text
¿Cuáles son las ventas realizadas por Maria Lopez?
```

**Identificar productos destacados**

```text
¿Cuál es el producto más vendido?
```

**Analizar las regiones**

```text
Compara las ventas realizadas por región.
```

**Generar visualizaciones**

```text
Genera un gráfico de barras con las ventas por categoría.
```

**Exportar información**

```text
Exporta las ventas realizadas por Maria Lopez a CSV.
```

El agente interpreta cada solicitud y decide qué herramientas necesita utilizar para resolverla.

### Contexto conversacional

La aplicación mantiene los mensajes de la conversación activa mediante el estado de sesión de Streamlit. Esto permite realizar preguntas de seguimiento sin repetir todos los filtros o condiciones de una consulta anterior.

Por ejemplo:

1. ¿Cuáles son las ventas realizadas por Maria Lopez?
2. ¿Cuál es el producto más frecuente en esas ventas?
3. Genera un gráfico con esos resultados.
4. Exporta esas ventas a CSV.

**Limitación actual:** el historial no cuenta con almacenamiento persistente. Al detener o reiniciar la aplicación, no se garantiza que las conversaciones anteriores puedan recuperarse. Esta funcionalidad queda como una posible mejora futura.

## 10. Herramientas del agente

El agente dispone de tres herramientas principales:

| Herramienta              | Archivo           | Función                                                       |
| ------------------------ | ----------------- | ------------------------------------------------------------- |
| `consultar_postgresql`   | `mcp_tools.py`    | Ejecuta consultas SQL mediante el servidor PostgreSQL MCP.    |
| `generar_grafico_barras` | `chart_tools.py`  | Construye gráficos de barras y guarda imágenes PNG.           |
| `exportar_reporte`       | `export_tools.py` | Obtiene registros mediante SQL y genera archivos CSV o Excel. |

### Consulta de PostgreSQL mediante MCP

La herramienta `consultar_postgresql` se comunica con el servidor `crystaldba/postgres-mcp`, que se ejecuta en Docker.

El cliente establece una sesión MCP mediante transporte `stdio` e invoca la herramienta `execute_sql`. El resultado de la consulta se devuelve al agente para que pueda interpretarlo y responder al usuario.

### Generación de gráficos

La herramienta `generar_grafico_barras` utiliza Matplotlib. Recibe los datos necesarios para construir el gráfico y guarda la imagen en:

```text
outputs/graficos/
```

### Exportación de reportes

La herramienta `exportar_reporte` recibe una consulta SQL, recupera los registros directamente desde PostgreSQL y utiliza Pandas para generar el archivo solicitado.

Los formatos disponibles son:

- CSV.
- Excel (`.xlsx`).

Los reportes se guardan en:

```text
outputs/reportes/
```

**Nota de arquitectura:** las consultas analíticas habituales se ejecutan mediante MCP. La herramienta de exportación utiliza una conexión directa de solo lectura a PostgreSQL para evitar que el modelo tenga que reconstruir y retransmitir todas las filas de una consulta anterior.

## 11. Seguridad y restricciones

Se aplicaron algunas medidas para limitar las operaciones del agente sobre la base de datos:

- El servidor PostgreSQL MCP se inicia con `--access-mode=restricted`.
- Se utiliza el usuario `mcp_reader`, configurado con permisos de solo lectura.
- Las instrucciones del agente establecen que las consultas deben ser de lectura.
- La herramienta de exportación valida el tipo de consulta y utiliza una transacción `READ ONLY`.
- Las credenciales se administran mediante variables de entorno.

Estas medidas permiten reducir el riesgo de modificaciones accidentales sobre los datos. Las restricciones de seguridad no deben depender únicamente de las instrucciones del modelo, sino también de los permisos y controles implementados en la base de datos y las herramientas.

## 12. Solución de problemas

| Problema                                | Posible causa o solución                                                              |
| --------------------------------------- | ------------------------------------------------------------------------------------- |
| Streamlit no inicia                     | Revisar la instalación de dependencias con `uv sync` y los errores de la terminal.    |
| Error de autenticación con Bedrock      | Comprobar que el token sea válido y que la región esté configurada correctamente.     |
| El agente no puede consultar PostgreSQL | Verificar que el contenedor esté activo y revisar `DATABASE_URI`.                     |
| Error al iniciar el servidor MCP        | Comprobar que Docker esté instalado y que el usuario tenga permisos para ejecutarlo.  |
| No aparecen resultados                  | Verificar que la tabla `ventas` exista y contenga registros.                          |
| No se genera el gráfico                 | Revisar los parámetros recibidos por la herramienta y la carpeta `outputs/graficos/`. |
| No se exporta el reporte                | Revisar el SQL, el formato solicitado y los mensajes de error de `export_tools.py`.   |

## 13. Detener el entorno

Para detener la aplicación Streamlit, presionar `Ctrl + C` en la terminal donde se está ejecutando.

Para detener PostgreSQL:

```bash
docker compose down
```

Este comando detiene y elimina los contenedores definidos en Compose. Si se utiliza un volumen nombrado, los datos pueden conservarse para la siguiente ejecución.

Evitar utilizar `docker compose down -v` si se desea conservar el volumen de datos.

## 15. Conclusiones

El proyecto demuestra cómo construir un agente de análisis de información que integra un modelo de lenguaje con herramientas externas y una base de datos relacional.

A través de Agentic AI, el modelo interpreta las solicitudes y decide qué acciones ejecutar para responderlas. LangChain permite coordinar el agente y sus herramientas, mientras que Amazon Bedrock proporciona el modelo de lenguaje. MCP facilita la comunicación estandarizada con el servidor que expone las capacidades de PostgreSQL.

Finalmente, Streamlit proporciona una interfaz sencilla para interactuar con el asistente, mientras que Matplotlib y Pandas amplían sus capacidades mediante la generación de gráficos y reportes descargables.

La solución cumple el propósito de demostrar que un agente de IA puede transformar preguntas de negocio en consultas y acciones concretas, facilitando el acceso y análisis de información sin requerir que el usuario conozca SQL o interactúe directamente con la base de datos.

Como posibles evoluciones se plantean la persistencia de conversaciones, la autenticación de usuarios, la incorporación de pruebas automatizadas y el despliegue de la solución en un entorno compartido.
