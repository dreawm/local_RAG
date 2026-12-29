# 03 · Mi primer embedding

## Qué se hizo
- Instalación de `torch` y `sentence-transformers`, y descarga de `intfloat/multilingual-e5-small` (471 MB, en `~/.cache/huggingface`).
- Se comprobó **MPS** (la GPU del M2): disponible.
- Se exploraron las piezas del modelo, sus parámetros, su tokenizador, un vector, la similitud entre frases, los prefijos `query:`/`passage:`, nuestros chunks en tokens y el truncado.
- Consolidado en `src/local_rag/embeddings.py`: `cargar_modelo`, `embeber_documentos`, `embeber_consulta` y `contar_tokens`.

## Qué se aprendió
- Un **embedding es una coordenada** del significado, no una suma de números: lo que importa es la posición del vector respecto a los demás.
- El modelo tiene tres piezas: `Transformer` (BERT, un vector **por token**) → `Pooling` (media de los tokens → **un vector por texto**) → `Normalize` (norma 1).
- **Dimensiones ≠ parámetros**: 117,6 M de parámetros para devolver 384 números. Son decisiones de diseño independientes. El **82 %** de los parámetros es la **tabla del vocabulario** (250 037 × 384), porque un modelo multilingüe necesita muchos tokens.
- **Tokenización por subpalabras**: cualquier palabra se forma con piezas reutilizables (`▁mascota|s`), aprendidas por frecuencia y no por gramática (`desbloquearla` → `des|blo|que|ar|la`). En español salen ~3,8 caracteres por token.
- **Multilingüe**: "Se admiten mascotas" y "Small pets are allowed" → 0,92.
- **El número absoluto de similitud dice poco** en e5 (casi todo cae entre 0,75 y 0,92): importa el **orden** (top-k), no un umbral fijo.
- **Truncado**: lo que pasa de **512 tokens** se ignora sin avisar (mismo vector con y sin una frase añadida al final). Los chunks de `trocear_markdown(800)` ocupan ≤ 173 tokens, así que el modelo los lee enteros.

## Decisiones
- Modelo: `intfloat/multilingual-e5-small` (multilingüe, 384 dims, 512 tokens, 471 MB). El `paraphrase-multilingual-MiniLM-L12-v2` se descartó por su máximo de **128 tokens**, y `BAAI/bge-m3` (2,3 GB) queda para el paso 8.
- Se usan siempre los prefijos `query:`/`passage:`, como recomienda el modelo, aunque con 4 preguntas no se pudo medir su efecto.
- Dispositivo: MPS si está disponible.
- LM Studio (ya instalado, con varios LLMs y `nomic-embed-text-v1.5`) queda como candidato para el **paso 7** (LLM local) y el **paso 8** (comparar embeddings). Pendiente de decidir.

## Resultados del experimento (`notebooks/03_primer_embedding.ipynb`)
| medida | valor |
|---|---|
| parámetros totales | 117 653 760 |
| tabla del vocabulario | 96 014 208 (82 %) |
| dimensiones / máx. tokens | 384 / 512 |
| caracteres por token (chunks de la guía) | 3,82 |
| chunk más grande | 650 car. → 173 tokens |
| documento entero | 890 tokens → truncado |

Mini-buscador (4 preguntas × 4 frases de la guía):

| prefijos | aciertos |
|---|---|
| `query:` / `passage:` | 3/4 (falla "¿A qué hora tengo que dejar el apartamento?": empate casi total, 0,80 / 0,80 / 0,79 / 0,80) |
| sin prefijos | 4/4 |

Velocidad (encode):

| textos | MPS | CPU |
|---|---|---|
| 7 | ~43 ms | ~119 ms |
| 350 | ~1,3 s | ~4,3 s |

Versiones: `torch 2.16.0`, `sentence-transformers 6.3.0`, `transformers 5.27.1`.

## Dudas abiertas
- ¿Ayudan de verdad los prefijos `query:`/`passage:`? Hace falta un conjunto de preguntas mayor (paso 10).
- ¿Mejora la búsqueda con el título delante del chunk? (pendiente del paso 2; se puede medir en el paso 5).
- La pregunta del check-out falla porque no comparte palabras con "check-out". ¿Lo arreglaría un modelo mayor (paso 8) o la búsqueda híbrida (paso 9)?
