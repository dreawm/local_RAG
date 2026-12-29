# 01 · Leer un documento

## Qué se hizo
- Se leyó por dentro `data/raw/guia_apartamento.pdf`, una guía **ficticia** de 2 páginas con títulos, una lista y una tabla (se genera con `scripts/crear_guia_pdf.py`). Se miraron su *content stream* y las tablas `ToUnicode` de sus dos fuentes.
- **Decodificador a mano**: códigos de glifo de 2 bytes → letras con la tabla de cada fuente, siguiendo los operadores `Tf` (fuente), `Tm` (posición absoluta) y `Td` (salto de línea), y agrupando por la coordenada `y`.
- Texto plano con `pypdf` y Markdown con `pymupdf4llm`, y comparación de ambos.
- Consolidado en `src/local_rag/loaders.py`: `leer_pdf_texto()` y `leer_pdf_markdown()`.
- Al principio se usó `Test.pdf` (1 página, una sola fuente), que después se sustituyó por la guía para no tener datos personales y trabajar con un documento más rico.

## Qué se aprendió
- Un PDF es un **dibujo**: instrucciones como `BT … Tf … Tm … Td … TJ … ET` colocan **glifos** en posiciones (x, y). Ni la palabra "Guía" aparece tal cual (es `<0028005600d30042>`), ni el **orden de lectura** está guardado: hay que deducirlo de las coordenadas.
- Agrupar **solo por `y`** pega las celdas de una tabla (`Limpieza adicional35 euros`) y mezclaría las dos columnas de un PDF a doble columna. Haría falta usar también la `x`.
- **Ligaduras**: `pypdf` deja `ﬁestas` (la "fi" es un solo glifo), así que buscar la palabra `"fiestas"` fallaría. `pymupdf4llm` la normaliza.
- **Parsing = la "T" del ETL** de un RAG: transforma el dibujo en texto con estructura, una sola vez, en la fase de indexación.
- `pymupdf4llm` detecta títulos por la **fuente** (18 y 14 pt en negrita frente a 11 pt normal) y con un **modelo de layout** (`pymupdf_layout`, ONNX). Con `Test.pdf`, donde todo era Aptos 12 pt, también detectó el título: ahí solo pudo usar la posición y el contexto.
- **Markdown** se usa tanto en IA porque guarda la estructura de forma explícita (`#`, `- `, `|`), gasta pocos tokens y los LLMs lo conocen bien. No elimina la adivinanza: la deja hecha **una vez**, al convertir.
- Trade-off **estructura ↔ velocidad**: compensa pagar más en la indexación (offline) porque el beneficio se aprovecha en cada consulta.

## Decisiones
- Documento de prueba único: `guia_apartamento.pdf` (ficticio, sin copyright ni datos personales).
- `use_ocr=False` por defecto: el PDF tiene capa de texto. El OCR solo hace falta en documentos escaneados.
- El decodificador a mano se queda en el notebook (es didáctico). En `src/` solo van las dos funciones con librería.
- Para el paso 2 se usará la salida **Markdown**, para poder partir por secciones.

## Resultados del experimento (`notebooks/01_leer_documento.ipynb`)
| método | caracteres | líneas | títulos (#) | viñetas • | ítems (- ) | filas de tabla | ¿"fiestas"? | tiempo |
|---|---|---|---|---|---|---|---|---|
| a mano (CMap + `y`) | — | 47 | 0 | 5 | 0 | 0 (celdas pegadas) | no (ligadura) | — |
| `pypdf` (texto) | 3083 | 47 | 0 | 5 | 0 | 0 | no | ~9 ms |
| `pymupdf4llm` (Markdown) | 3212 | 26 | 7 | 0 | 5 | 6 | sí | ~364 ms |

Versiones: `pypdf 7.4.2`, `pymupdf 2.3`, `pymupdf4llm 2.3`.

## Dudas abiertas
- Para el paso 5 harán falta **metadatos por página**: mirar `pymupdf4llm.to_markdown(..., page_chunks=True)`.
- Dos columnas: el agrupado solo por `y` las mezclaría; habría que agrupar también por `x` (*clustering*).
- Ligaduras y otras rarezas de Unicode: ¿normalizar el texto (por ejemplo, `unicodedata.normalize("NFKC", …)`) antes de indexar? Se verá en el paso 9.
