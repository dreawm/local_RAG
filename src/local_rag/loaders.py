"""Lectura de documentos (paso 1 · parsing).

Un PDF no guarda texto, sino instrucciones de dibujo (glifos en posiciones x, y).
Estas funciones reconstruyen el texto con dos librerías:

- ``leer_pdf_texto``: texto plano con ``pypdf``. Rápido, pero sin estructura.
- ``leer_pdf_markdown``: Markdown con ``pymupdf4llm``. Más lento (usa un modelo
  de layout), pero detecta títulos y listas, lo que facilita partir por secciones.
"""

import logging
from pathlib import Path

import pymupdf4llm
from pypdf import PdfReader

# pypdf avisa de pequeños defectos internos de algunos PDFs que no afectan al texto.
logging.getLogger("pypdf").setLevel(logging.ERROR)


def leer_pdf_texto(ruta: str | Path) -> str:
    """Extrae el texto plano de un PDF con ``pypdf``.

    Args:
        ruta: ruta al archivo PDF.

    Returns:
        El texto de todas las páginas, separadas por un salto de línea doble.
    """
    lector = PdfReader(ruta)
    return "\n\n".join(pagina.extract_text() for pagina in lector.pages)


def leer_pdf_markdown(ruta: str | Path, usar_ocr: bool = False) -> str:
    """Convierte un PDF a Markdown con ``pymupdf4llm``.

    Args:
        ruta: ruta al archivo PDF.
        usar_ocr: aplicar OCR. Solo hace falta en PDFs escaneados (imágenes sin
            capa de texto); por defecto no se usa.

    Returns:
        El documento en Markdown (títulos con ``#``, listas con ``- ``…).
    """
    return pymupdf4llm.to_markdown(str(ruta), use_ocr=usar_ocr)
