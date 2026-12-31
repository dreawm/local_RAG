"""Generación: redactar la respuesta con un LLM (la "G" de RAG).

El LLM corre en local con LM Studio, que ofrece una API compatible con la de
OpenAI en ``LLM_BASE_URL`` (por defecto ``http://localhost:1234/v1``). Se llama
por HTTP con ``httpx`` para ver exactamente el JSON que va y viene.

El **prompt aumentado** tiene tres partes:
1. instrucciones (mensaje ``system``): responde solo con el contexto y cita la sección;
2. contexto: los chunks recuperados, cada uno con la etiqueta de su sección;
3. la pregunta.
"""

import os
import time

import httpx
from dotenv import load_dotenv

load_dotenv()  # lee .env si existe (si no, se usan los valores por defecto)

LLM_BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:1234/v1")
LLM_MODELO = os.getenv("LLM_MODELO", "qwen3-4b-instruct-2507")

NO_SE = "No tengo esa información en la guía."

INSTRUCCIONES = (
    "Eres el asistente de un apartamento turístico. Responde en español usando SOLO la "
    "información del CONTEXTO. Si la respuesta no está en el contexto, responde exactamente: "
    f"'{NO_SE}' No inventes nada. Al final, indica entre corchetes TODAS las secciones que "
    "hayas usado, por ejemplo: [2. Normas de la casa]."
)


def construir_contexto(resultados: list[dict]) -> str:
    """Junta los chunks recuperados, cada uno precedido de la etiqueta de su sección."""
    return "\n\n---\n\n".join(
        f"[Sección: {r['metadata']['seccion']}]\n{r['texto']}" for r in resultados
    )


def construir_mensajes(pregunta: str, resultados: list[dict] | None) -> list[dict]:
    """Crea la lista de mensajes para el LLM.

    Args:
        pregunta: la pregunta del usuario.
        resultados: chunks de ``buscar``. Si es ``None``, se pregunta **sin** contexto
            (sin RAG), para comparar.

    Returns:
        Mensajes en el formato de chat de OpenAI: ``[{"role": ..., "content": ...}]``.
    """
    if resultados is None:
        return [{"role": "user", "content": pregunta}]
    return [
        {"role": "system", "content": INSTRUCCIONES},
        {"role": "user", "content": f"CONTEXTO:\n{construir_contexto(resultados)}\n\nPREGUNTA: {pregunta}"},
    ]


def preguntar_llm(mensajes: list[dict], temperatura: float = 0.0, max_tokens: int = 500,
                  modelo: str = LLM_MODELO, base_url: str = LLM_BASE_URL) -> dict:
    """Envía los mensajes al LLM y devuelve su respuesta.

    Args:
        mensajes: lista de ``construir_mensajes``.
        temperatura: 0 = determinista (siempre el token más probable). En RAG conviene 0.
        max_tokens: límite de tokens de la respuesta.
        modelo: identificador del modelo cargado en LM Studio.
        base_url: dirección del servidor.

    Returns:
        ``{"texto", "tokens_prompt", "tokens_respuesta", "segundos"}``.
    """
    t0 = time.perf_counter()
    respuesta = httpx.post(
        f"{base_url}/chat/completions",
        json={"model": modelo, "messages": mensajes, "temperature": temperatura, "max_tokens": max_tokens},
        timeout=180,
    )
    respuesta.raise_for_status()  # error claro si el servidor no está levantado o falla
    datos = respuesta.json()
    return {
        "texto": datos["choices"][0]["message"]["content"],
        "tokens_prompt": datos["usage"]["prompt_tokens"],
        "tokens_respuesta": datos["usage"]["completion_tokens"],
        "segundos": round(time.perf_counter() - t0, 1),
    }
