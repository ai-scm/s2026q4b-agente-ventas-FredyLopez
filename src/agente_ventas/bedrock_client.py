
import os

import boto3
from dotenv import load_dotenv


# Cargar las variables del archivo .env
load_dotenv()

# Configuración de Bedrock
REGION = os.getenv("AWS_REGION", "us-east-1")
MODEL_ID = "us.amazon.nova-2-lite-v1:0"

# Cliente de Amazon Bedrock Runtime
client = boto3.client(
    service_name="bedrock-runtime",
    region_name=REGION,
)


def ask_nova(prompt: str) -> str:
    """Envía una pregunta a Nova 2 Lite y devuelve su respuesta."""

    response = client.converse(
        modelId=MODEL_ID,
        messages=[
            {
                "role": "user",
                "content": [{"text": prompt}],
            }
        ],
        inferenceConfig={
            "maxTokens": 500,
            "temperature": 0.2,
        },
    )

    content = response["output"]["message"]["content"]

    return "\n".join(
        item["text"]
        for item in content
        if "text" in item
    )


if __name__ == "__main__":
    pregunta = (
        "¿Qué es un agente de inteligencia artificial "
        "y cómo puede ayudar a analizar ventas?"
    )

    print("Consultando Amazon Nova 2 Lite...\n")
    respuesta = ask_nova(pregunta)

    print("Respuesta del modelo:\n")
    print(respuesta)
