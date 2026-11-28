
import asyncio
from pathlib import Path

import streamlit as st
from langchain_core.messages import HumanMessage

from agente_ventas.agent import agent


# Configuración
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHARTS_DIR = PROJECT_ROOT / "outputs" / "graficos"
REPORTS_DIR = PROJECT_ROOT / "outputs" / "reportes"

st.set_page_config(
    page_title="Agente de Ventas",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Agente inteligente de análisis de ventas")
st.caption(
    "Consulta tus ventas en lenguaje natural, "
    "genera gráficos y exporta reportes."
)


# Historial de conversación
if "agent_messages" not in st.session_state:
    st.session_state.agent_messages = []


def get_text(content):
    """Extrae el texto de una respuesta de LangChain."""

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return "\n".join(
            item["text"]
            for item in content
            if isinstance(item, dict) and "text" in item
        )

    return str(content)


# Barra lateral
with st.sidebar:
    st.header("Opciones")

    if st.button("Limpiar conversación", use_container_width=True):
        st.session_state.agent_messages = []
        st.rerun()

    st.divider()

    st.markdown("**Tecnologías**")
    st.write("- LangGraph")
    st.write("- Amazon Nova 2 Lite")
    st.write("- MCP")
    st.write("- PostgreSQL")
    st.write("- Matplotlib")


# Mostrar historial
for message in st.session_state.agent_messages:
    if message.type == "human":
        with st.chat_message("user"):
            st.write(get_text(message.content))

    elif message.type == "ai" and not getattr(message, "tool_calls", []):
        with st.chat_message("assistant"):
            st.markdown(get_text(message.content))


# Entrada del usuario
prompt = st.chat_input("Ejemplo: ¿Qué región generó más ingresos?")

if prompt:
    with st.chat_message("user"):
        st.write(prompt)

    messages = [
        *st.session_state.agent_messages,
        HumanMessage(content=prompt),
    ]

    with st.chat_message("assistant"):
        with st.spinner("Analizando las ventas..."):
            try:
                result = asyncio.run(
                    agent.ainvoke({"messages": messages})
                )

                st.session_state.agent_messages = result["messages"]

                respuesta = get_text(
                    result["messages"][-1].content
                )

                st.markdown(respuesta)

            except Exception as error:
                st.error(f"No fue posible procesar la consulta: {error}")


# Mostrar archivos generados
st.divider()
st.subheader("📁 Resultados generados")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Gráficos**")

    charts = sorted(
        CHARTS_DIR.glob("*.png") if CHARTS_DIR.exists() else [],
        key=lambda file: file.stat().st_mtime,
        reverse=True,
    )

    if charts:
        for chart in charts[:3]:
            st.image(str(chart), caption=chart.name)
    else:
        st.info("Todavía no hay gráficos generados.")

with col2:
    st.markdown("**Reportes descargables**")

    reports = sorted(
        (
            list(REPORTS_DIR.glob("*.xlsx"))
            + list(REPORTS_DIR.glob("*.csv"))
        ) if REPORTS_DIR.exists() else [],
        key=lambda file: file.stat().st_mtime,
        reverse=True,
    )

    if reports:
        for report in reports[:5]:
            mime = (
                "text/csv"
                if report.suffix == ".csv"
                else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

            st.download_button(
                label=f"Descargar {report.name}",
                data=report.read_bytes(),
                file_name=report.name,
                mime=mime,
                use_container_width=True,
            )
    else:
        st.info("Todavía no hay reportes generados.")
