"""Búsqueda: encontrar los chunks más parecidos a una pregunta (la "R" de RAG).

Como los vectores de e5 tienen norma 1, la similitud coseno es simplemente el
**producto punto**: ``matriz @ consulta`` da la similitud de la pregunta con
todos los chunks a la vez. Después basta con ordenar y quedarse con los k mejores.
"""

import numpy as np
from sentence_transformers import SentenceTransformer

from local_rag.embeddings import embeber_consulta, embeber_documentos


def crear_indice(modelo: SentenceTransformer, chunks: list[dict]) -> np.ndarray:
    """Embebe todos los chunks (fase de indexación, se hace una vez).

    Args:
        modelo: modelo de embeddings (``cargar_modelo``).
        chunks: lista de ``{"texto": ..., "metadata": ...}`` (``trocear_markdown``).

    Returns:
        Matriz ``(n_chunks, dimensiones)``. La fila i es el vector del chunk i.
    """
    return embeber_documentos(modelo, [c["texto"] for c in chunks])


def buscar(modelo: SentenceTransformer, indice: np.ndarray, chunks: list[dict],
           pregunta: str, k: int = 3) -> list[dict]:
    """Devuelve los ``k`` chunks más parecidos a la pregunta (fase de consulta).

    Usa el **mismo** modelo con el que se creó el índice: si no, los vectores
    vivirían en "mapas" distintos y no se podrían comparar.

    Args:
        modelo: modelo de embeddings.
        indice: matriz de ``crear_indice``.
        chunks: los mismos chunks, en el mismo orden que el índice.
        pregunta: la consulta del usuario.
        k: cuántos chunks devolver.

    Returns:
        Lista de ``{"posicion", "puntuacion", "texto", "metadata"}``, de más a menos parecido.
    """
    puntuaciones = indice @ embeber_consulta(modelo, pregunta)  # similitud con todos los chunks
    mejores = np.argsort(-puntuaciones)[:k]                      # índices de mayor a menor
    return [
        {"posicion": int(i), "puntuacion": float(puntuaciones[i]), **chunks[i]}
        for i in mejores
    ]
