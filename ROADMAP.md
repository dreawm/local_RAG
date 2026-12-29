# ROADMAP · RAG desde cero

Ruta de aprendizaje, **una pieza por paso**. Cada paso tiene un objetivo, un concepto que se aprende, un **experimento observable** y los archivos que genera. Se marca `- [x]` al terminarlo.

Convención de archivos de cada paso `NN`:
- `notebooks/NN_<paso>.ipynb`: exploración;
- `src/local_rag/<modulo>.py`: funciones consolidadas;
- `docs/NN-<paso>.md`: bitácora.

---

## Paso 0 · Preparar el entorno
- [x] **Objetivo**: dejar el proyecto listo para trabajar.
- **Qué se hace**:
  - crear la estructura `notebooks/`, `src/local_rag/` (con `__init__.py`), `data/raw/` y `docs/`;
  - activar el `.venv` (Python 3.11) e instalar Jupyter e `ipykernel`;
  - registrar el kernel `local_RAG (.venv)`;
  - crear el primer `requirements.txt` y un `.env.example` vacío;
  - instalar el paquete del proyecto en modo editable (`pip install -e .` con un `pyproject.toml` mínimo), para que los notebooks puedan hacer `from local_rag import …`.
- **Experimento**: un notebook `00_entorno.ipynb` que imprime la versión de Python, confirma que usa el kernel del `.venv` y comprueba si PyTorch ve **MPS** (o se deja para el paso 3).
- **Archivos**: `notebooks/00_entorno.ipynb`, `pyproject.toml`, `requirements.txt`, `docs/00-entorno.md`.

## Paso 1 · Leer un documento
- [ ] **Objetivo**: pasar un PDF de prueba a **texto** y a **Markdown**.
- **Concepto**: *parsing*. Por qué conviene conservar títulos, listas y tablas (estructura).
- **Experimento**: comparar el texto plano con el Markdown del mismo PDF. ¿Qué se pierde y qué se conserva?
- **Archivos**: `notebooks/01_leer_documento.ipynb` → `src/local_rag/loaders.py`, `docs/01-leer-documento.md`.

## Paso 2 · Chunking a mano
- [ ] **Objetivo**: partir el texto en chunks.
- **Concepto**: tamaño de chunk (en caracteres y en tokens), **overlap**, partir por tamaño frente a partir por secciones de Markdown, y el trade-off de chunks pequeños frente a grandes.
- **Experimento**: el mismo documento con 2 o 3 configuraciones (tamaño y overlap) → nº de chunks, longitud media y ejemplos de cortes buenos y malos.
- **Archivos**: `notebooks/02_chunking.ipynb` → `src/local_rag/chunking.py`, `docs/02-chunking.md`.

## Paso 3 · Mi primer embedding
- [ ] **Objetivo**: cargar un modelo de embeddings de Hugging Face, pequeño y **multilingüe**.
- **Concepto**: qué es un embedding (coordenadas, no números que se suman), **dimensiones frente a parámetros** y tokenización dentro del modelo.
- **Experimento**:
  - imprimir un vector y su dimensión;
  - ver cómo tokeniza el modelo una frase en español;
  - comparar frases parecidas y distintas ("se admiten mascotas" frente a "check-out a las 11").
- **Archivos**: `notebooks/03_primer_embedding.ipynb` → `src/local_rag/embeddings.py`, `docs/03-primer-embedding.md`.

## Paso 4 · Similitud coseno a mano
- [ ] **Objetivo**: implementar la similitud coseno con NumPy.
- **Concepto**: producto punto, norma, **normalizar** vectores, por qué coseno y producto interno dan el mismo orden con vectores normalizados, y el ranking **top-k**.
- **Experimento**:
  - reproducir el ejemplo a mano de la guía (q, c1, c2 → 0.99 y 0.27);
  - después, con embeddings reales, ordenar frases por parecido.
- **Archivos**: `notebooks/04_similitud_coseno.ipynb` → `src/local_rag/search.py`, `docs/04-similitud-coseno.md`.

## Paso 5 · Mi primer buscador
- [ ] **Objetivo**: unir los pasos 1–4 en un buscador.
- **Qué se hace**: embeber todos los chunks y guardar **vector + texto + metadatos** (archivo, página). Pregunta → top-k chunks.
- **Concepto**: la fase de indexación (offline) frente a la de consulta (online); por qué hay que usar el **mismo modelo** en las dos.
- **Experimento**: 5 preguntas sobre el PDF → ¿salen los chunks correctos? Guardar el índice en `indexes/` y volver a cargarlo.
- **Archivos**: `notebooks/05_primer_buscador.ipynb` → `src/local_rag/index.py`, `docs/05-primer-buscador.md`.

## Paso 6 · Escala: k-means e IVF
- [ ] **Objetivo**: entender cómo se busca rápido entre muchos vectores.
- **Concepto**: búsqueda **exacta** (fuerza bruta) frente a **ANN con IVF**. Es el **k-means** de la maestría: los **centroides** son el promedio de cada partición, `nlist` es el nº de particiones y `nprobe` cuántas se escanean.
- **Experimento**:
  - crear muchos vectores (sintéticos o chunks repetidos);
  - medir **tiempo** y **recall** frente a la búsqueda exacta para varios valores de `nprobe`;
  - dibujar la curva **recall ↔ velocidad**.

  Antes, programar un k-means mínimo a mano para ver cómo se mueven los centroides.
- **Archivos**: `notebooks/06_kmeans_ivf.ipynb` (FAISS: `IndexFlatIP` frente a `IndexIVFFlat`), `docs/06-kmeans-ivf.md`.

## Paso 7 · La G de RAG: el LLM
- [ ] **Objetivo**: generar la respuesta.
- **Qué se hace**: construir el **prompt aumentado** (instrucciones + chunks recuperados + pregunta), llamar a un LLM (local o por API, a decidir) y pedir que **cite la fuente**.
- **Concepto**: los **dos modelos** de un RAG (embeddings para buscar, LLM para redactar); la ventana de contexto; cómo reduce RAG las alucinaciones.
- **Experimento**: misma pregunta **sin** contexto y **con** contexto → comparar las respuestas.
- **Archivos**: `notebooks/07_generacion.ipynb` → `src/local_rag/generation.py`, `docs/07-generacion.md`.

## Paso 8 · Comparar modelos de embeddings
- [ ] **Objetivo**: ver por qué hay tantos modelos.
- **Concepto**: idioma (multilingüe frente a solo inglés), dimensiones, longitud máxima, tamaño y velocidad; el ranking **MTEB**.
- **Experimento**: 2 o 3 modelos sobre los mismos chunks y las mismas preguntas en español → aciertos en el top-k, tiempo y tamaño del índice.
- **Archivos**: `notebooks/08_comparar_modelos.ipynb`, `docs/08-comparar-modelos.md`.

## Paso 9 · Keyword, vector e híbrido
- [ ] **Objetivo**: añadir búsqueda por palabras clave y fusionarla.
- **Concepto**: **BM25** (term frequency, IDF y normalización por longitud), cuándo gana la búsqueda por palabras (códigos, nombres) y cuándo la vectorial (sinónimos), y la fusión con **RRF**.
- **Experimento**: preguntas que fallan con un método y aciertan con el otro (como *"clases"* frente a *"curso"* del curso de Azure) → híbrido.
- **Archivos**: `notebooks/09_hibrido.ipynb` → `src/local_rag/search.py` (ampliado), `docs/09-hibrido.md`.

## Paso 10 · ¿Funciona bien?
- [ ] **Objetivo**: evaluar el sistema.
- **Qué se hace**: un pequeño conjunto de preguntas con su respuesta o chunk esperado → *recall@k* del retrieval y revisión de las respuestas.
- **Experimento**: identificar qué falla (¿chunking, modelo, top-k, prompt?) y probar una mejora.
- **Archivos**: `notebooks/10_evaluacion.ipynb`, el script final del pipeline completo y `docs/10-evaluacion.md`.

---

> **Recordatorio**: el repo es público. Antes de cada commit, limpia las salidas de los notebooks y revisa que no haya secretos ni PDFs con copyright.
