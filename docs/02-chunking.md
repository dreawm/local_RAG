# 02 · Chunking

## Qué se hizo
- Cuatro troceadores a mano sobre la guía en Markdown (3212 caracteres): tamaño fijo, tamaño fijo con solape, por párrafos y por secciones de Markdown.
- Comparación con `langchain-text-splitters` (`RecursiveCharacterTextSplitter` y `MarkdownHeaderTextSplitter`).
- Experimento de la pregunta de las mascotas y medición de la "suerte" del tamaño fijo.
- Consolidado en `src/local_rag/chunking.py`: `trocear_fijo`, `trocear_parrafos`, `trocear_secciones` y `trocear_markdown` (la combinación que usará el buscador).

## Qué se aprendió
- **Por qué trocear**: cada chunk será un vector. Si es grande, el vector se **diluye** (mezcla temas) y puede superar el máximo de tokens del modelo, que trunca sin avisar. Si es pequeño, se queda **sin contexto**.
- El **tamaño fijo no mira el contenido**: acierta o falla por suerte.
- **Solape**: genera **más** chunks (no más grandes). Si el solape es ≥ que la idea que quieres proteger, esa idea nunca se parte. Se paga con redundancia: más vectores, más comparaciones y resultados repetidos en el top-k. Lo habitual es un 10–20 %.
- **Párrafos**: no corta frases, pero puede dejar un **título separado de su contenido** (para el troceador, un título es un párrafo más).
- **Secciones**: cada chunk "sabe" de qué trata, pero los tamaños varían mucho, y una sección enorme vuelve a dar problemas. Solución: **combinar** (por secciones y, si hace falta, subdividir por párrafos).
- **Título en el texto y en metadata**: la metadata sirve para filtrar y citar (como un `WHERE`), pero el embedding solo "ve" el texto. Lo mejor es usar las dos cosas.
- La librería hace lo mismo que nuestros troceadores, pero **recursivo** (`\n\n` → `\n` → espacio → carácter) y con los títulos como metadata.

## Decisiones
- Documento de prueba: `data/raw/guia_apartamento.pdf` (ficticio; se genera con `scripts/crear_guia_pdf.py`).
- Para el buscador se usará `trocear_markdown(md, tamano_max=800)`: secciones, subdivididas por párrafos si hace falta, con la ruta de títulos delante del texto y en `metadata`.
- Tamaños en **caracteres** por ahora: en tokens se medirán en el paso 3, con el tokenizador del modelo de embeddings.

## Resultados del experimento (`notebooks/02_chunking.ipynb`)
| método | nº chunks | media | mín | máx | cortes sucios |
|---|---|---|---|---|---|
| fijo 300 | 11 | 292 | 212 | 300 | 8 |
| fijo 300 + solape 50 | 13 | 293 | 212 | 300 | 11 |
| párrafos ≤ 500 | 9 | 352 | 231 | 478 | 0 |
| secciones MD | 7 | 456 | 307 | 607 | 0 |
| `RecursiveCharacterTextSplitter` 500/50 | 9 | 370 | 268 | 493 | 0 |
| `trocear_markdown` 800 | 7 | 491 | 300 | 650 | 0 |

¿Algún chunk contiene la respuesta completa de las mascotas (145 caracteres)? Midiendo las 300 posiciones de corte posibles (tamaño fijo 300):

| solape | respuesta completa | nº chunks |
|---|---|---|
| 0 | 52 % | 11 |
| 50 | 69 % | 13 |
| 100 | 85 % | 17 |
| 150 | 100 % | 22 |

Versión: `langchain-text-splitters 1.2.0`.

## Dudas abiertas
- ¿Qué tamaño de chunk conviene **en tokens** para el modelo elegido? (paso 3)
- El título delante del texto, ¿mejora de verdad la búsqueda? Se puede medir en el paso 5 o en el 10.
- Los títulos llevan `**` (negrita) en el Markdown de `pymupdf4llm`: `trocear_markdown` los limpia, pero el texto de los chunks aún puede traer `**`.
