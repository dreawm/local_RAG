"""Chunking: partir un texto en trozos para indexarlos (paso 2).

Cada chunk se convertirá en un vector. Trozos demasiado grandes mezclan temas
(el vector se "diluye") y pueden superar el máximo de tokens del modelo; trozos
demasiado pequeños se quedan sin contexto.

Funciones, de la más simple a la más elaborada:

- ``trocear_fijo``: cada N caracteres, con solape opcional. No mira el contenido.
- ``trocear_parrafos``: agrupa párrafos completos hasta un tamaño máximo.
- ``trocear_secciones``: una sección de Markdown por chunk (corta antes de cada ``#``).
- ``trocear_markdown``: combina las anteriores. Es la que usará el buscador.
"""

import re


def trocear_fijo(texto: str, tamano: int, solape: int = 0) -> list[str]:
    """Corta el texto cada ``tamano`` caracteres, sin mirar el contenido.

    Args:
        texto: texto a trocear.
        tamano: longitud de cada chunk, en caracteres.
        solape: caracteres que se repiten al principio del chunk siguiente.
            Si el solape es mayor o igual que una idea, esa idea nunca queda partida.

    Returns:
        Lista de chunks. Cada uno empieza ``tamano - solape`` caracteres después del anterior.
    """
    if not 0 <= solape < tamano:
        raise ValueError("El solape debe cumplir 0 <= solape < tamano.")
    paso = tamano - solape
    return [texto[i:i + tamano] for i in range(0, len(texto), paso)]


def trocear_parrafos(texto: str, tamano_max: int) -> list[str]:
    """Agrupa párrafos completos (separados por una línea en blanco) en chunks.

    Si el siguiente párrafo ya no cabe, se cierra el chunk y empieza otro. Un
    párrafo que por sí solo supere ``tamano_max`` se corta con ``trocear_fijo``
    y un solape del 10 %.

    Args:
        texto: texto a trocear.
        tamano_max: longitud máxima de cada chunk, en caracteres.

    Returns:
        Lista de chunks de como mucho ``tamano_max`` caracteres.
    """
    parrafos = [p.strip() for p in texto.split("\n\n") if p.strip()]
    chunks, actual = [], ""
    for p in parrafos:
        if len(p) > tamano_max:  # párrafo gigante: no cabe ni solo
            if actual:
                chunks.append(actual)
                actual = ""
            chunks.extend(trocear_fijo(p, tamano_max, solape=tamano_max // 10))
        elif actual and len(actual) + 2 + len(p) > tamano_max:
            chunks.append(actual)
            actual = p
        else:
            actual = f"{actual}\n\n{p}" if actual else p
    if actual:
        chunks.append(actual)
    return chunks


def trocear_secciones(texto_md: str) -> list[str]:
    """Parte un Markdown justo antes de cada título (``#``, ``##``…).

    Args:
        texto_md: documento en Markdown.

    Returns:
        Una sección por chunk, con su título dentro.
    """
    partes = re.split(r"\n(?=#{1,6} )", texto_md)  # (?=…) corta ANTES del título sin borrarlo
    return [p.strip() for p in partes if p.strip()]


def _limpiar_titulo(linea: str) -> tuple[int, str]:
    """Devuelve (nivel, texto) de una línea de título: ``'## **Hola**'`` -> ``(2, 'Hola')``."""
    almohadillas, _, resto = linea.partition(" ")
    return len(almohadillas), resto.replace("**", "").strip()


def trocear_markdown(texto_md: str, tamano_max: int = 800) -> list[dict]:
    """Trocea un Markdown por secciones y subdivide las que sean demasiado grandes.

    Cada chunk lleva la ruta de títulos (por ejemplo, ``"Guía del huésped › 2. Normas
    de la casa"``) en dos sitios:

    - **delante del texto**, para que entre en el embedding y la búsqueda la "vea";
    - **en la metadata**, para poder filtrar por sección o citar la fuente.

    Args:
        texto_md: documento en Markdown (por ejemplo, de ``leer_pdf_markdown``).
        tamano_max: longitud máxima de cada chunk, en caracteres, contando el título.

    Returns:
        Lista de diccionarios ``{"texto": str, "metadata": {"titulos": [...], "seccion": str}}``.
    """
    chunks = []
    ruta: list[str] = []  # títulos abiertos: [h1, h2, ...]
    for seccion in trocear_secciones(texto_md):
        primera, _, cuerpo = seccion.partition("\n")
        if primera.startswith("#"):
            nivel, titulo = _limpiar_titulo(primera)
            ruta = ruta[:nivel - 1] + [titulo]
        else:  # texto antes del primer título
            cuerpo = seccion
        if not cuerpo.strip():
            continue
        cabecera = " › ".join(ruta)
        espacio = max(tamano_max - len(cabecera) - 2, tamano_max // 2)
        for trozo in trocear_parrafos(cuerpo, espacio):
            chunks.append({
                "texto": f"{cabecera}\n\n{trozo}" if cabecera else trozo,
                "metadata": {"titulos": list(ruta), "seccion": ruta[-1] if ruta else ""},
            })
    return chunks
