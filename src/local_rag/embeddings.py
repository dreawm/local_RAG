"""Embeddings: convertir textos en vectores (paso 3).

Un embedding es una **coordenada** del significado de un texto: los textos
parecidos quedan cerca. El modelo por defecto, ``intfloat/multilingual-e5-small``,
devuelve vectores de 384 dimensiones ya normalizados (norma 1) y lee como mucho
512 tokens: **lo que sobra se ignora sin avisar**.

e5 se entrenó con un formato asimétrico: las preguntas llevan el prefijo
``"query: "`` y los textos que se guardan, ``"passage: "``. Estas funciones lo
añaden solas para que no se olvide.
"""

import numpy as np
import torch
from sentence_transformers import SentenceTransformer

MODELO_POR_DEFECTO = "intfloat/multilingual-e5-small"
PREFIJO_CONSULTA = "query: "
PREFIJO_DOCUMENTO = "passage: "


def cargar_modelo(nombre: str = MODELO_POR_DEFECTO, dispositivo: str | None = None) -> SentenceTransformer:
    """Carga un modelo de embeddings de Hugging Face.

    La primera vez lo descarga en ``~/.cache/huggingface`` (unos 471 MB el de por defecto).

    Args:
        nombre: nombre del modelo en Hugging Face.
        dispositivo: ``"mps"`` (GPU del Mac), ``"cpu"``… Si no se indica, usa MPS
            cuando está disponible y, si no, la CPU.

    Returns:
        El modelo listo para ``encode``.
    """
    if dispositivo is None:
        dispositivo = "mps" if torch.backends.mps.is_available() else "cpu"
    return SentenceTransformer(nombre, device=dispositivo)


def embeber_documentos(modelo: SentenceTransformer, textos: list[str]) -> np.ndarray:
    """Convierte textos para guardar (chunks) en vectores, con el prefijo ``"passage: "``.

    Args:
        modelo: modelo cargado con ``cargar_modelo``.
        textos: lista de textos.

    Returns:
        Matriz de forma ``(n_textos, dimensiones)`` con vectores de norma 1.
    """
    return modelo.encode([PREFIJO_DOCUMENTO + t for t in textos], normalize_embeddings=True)


def embeber_consulta(modelo: SentenceTransformer, consulta: str) -> np.ndarray:
    """Convierte una pregunta en un vector, con el prefijo ``"query: "``.

    Args:
        modelo: el **mismo** modelo con el que se embebieron los documentos.
        consulta: la pregunta.

    Returns:
        Vector de forma ``(dimensiones,)`` y norma 1.
    """
    return modelo.encode(PREFIJO_CONSULTA + consulta, normalize_embeddings=True)


def contar_tokens(modelo: SentenceTransformer, texto: str) -> int:
    """Cuenta los tokens de un texto con el tokenizador del modelo.

    Incluye los tokens especiales de inicio y fin (``<s>`` y ``</s>``). Si el
    resultado supera ``modelo.max_seq_length``, el modelo truncará el texto.
    """
    return len(modelo.tokenizer(texto)["input_ids"])
