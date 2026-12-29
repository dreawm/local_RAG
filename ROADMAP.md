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
- [x] **Objetivo**: pasar un PDF de prueba a **texto** y a **Markdown**.
- **Concepto**: *parsing*. Por qué conviene conservar títulos, listas y tablas (estructura).
- **Experimento**: comparar el texto plano con el Markdown del mismo PDF. ¿Qué se pierde y qué se conserva?
- **Archivos**: `notebooks/01_leer_documento.ipynb` → `src/local_rag/loaders.py`, `docs/01-leer-documento.md`.

## Paso 2 · Chunking a mano
- [x] **Objetivo**: partir el texto en chunks.
- **Concepto**: tamaño de chunk (en caracteres y en tokens), **overlap**, partir por tamaño frente a partir por secciones de Markdown, y el trade-off de chunks pequeños frente a grandes.
- **Experimento**: el mismo documento con 2 o 3 configuraciones (tamaño y overlap) → nº de chunks, longitud media y ejemplos de cortes buenos y malos.
- **Archivos**: `notebooks/02_chunking.ipynb` → `src/local_rag/chunking.py`, `docs/02-chunking.md`.

## Paso 3 · Mi primer embedding
- [x] **Objetivo**: cargar un modelo de embeddings de Hugging Face, pequeño y **multilingüe**.
- **Concepto**: qué es un embedding (coordenadas, no números que se suman), **dimensiones frente a parámetros** y tokenización dentro del modelo.
- **Experimento**:
  - imprimir un vector y su dimensión;
  - ver cómo tokeniza el modelo una frase en español;
  - comparar frases parecidas y distintas ("se admiten mascotas" frente a "check-out a las 11").
- **Archivos**: `notebooks/03_primer_embedding.ipynb` → `src/local_rag/embeddings.py`, `docs/03-primer-embedding.md`.

## Paso 4 · RAG de punta a punta
- [ ] **Objetivo**: conectar la búsqueda con un LLM local y responder preguntas sobre la guía citando la fuente.
- **Qué se hace**:
  - **buscador mínimo**: embeber los chunks, similitud = producto punto (los vectores de e5 ya tienen norma 1) y top-k. Sin exploración larga: Carlos ya vio similitud y kNN en la maestría;
  - **LLM local con LM Studio**: servidor en `localhost:1234` (API compatible con OpenAI), llamado por HTTP para ver el JSON que va y viene;
  - **prompt aumentado**: instrucciones + chunks recuperados + pregunta, pidiendo que cite la sección.
- **Preparación manual (la hace Carlos, para aprender)**:
  1. Levantar el servidor de LM Studio (desde la interfaz o con `lms server start`).
  2. Cargar `qwen3-4b-instruct-2507` con un contexto de 8192 tokens (`lms load qwen3-4b-instruct-2507 -c 8192`).
  3. Comprobar que responde: `curl http://localhost:1234/v1/models` y una petición de prueba a `/v1/chat/completions`.
  4. Añadir a `.env.example` las variables `LLM_BASE_URL` y `LLM_MODELO` (sin secretos: es un servidor local).
- **Concepto**: los **dos modelos** de un RAG (embeddings para buscar, LLM para redactar), la ventana de contexto y cómo reduce RAG las alucinaciones.
- **Experimento**:
  - la misma pregunta **sin** contexto y **con** contexto;
  - el trade-off de **k**: con pocos chunks puede faltar la respuesta, y con muchos se añade ruido.
- **Archivos**: `notebooks/04_rag.ipynb` → `src/local_rag/search.py` y `src/local_rag/generation.py`, `docs/04-rag.md`.

---

## Opcionales (para después)
Cada uno parte del RAG del paso 4 y cambia una sola pieza.

- [ ] **Índice persistente**: guardar vectores + texto + metadatos en `indexes/` y volver a cargarlos (indexación offline frente a consulta online).
- [ ] **Escala: k-means e IVF** con FAISS (`IndexFlatIP` frente a `IndexIVFFlat`): tiempo y recall según `nprobe`. Ya visto en la maestría.
- [ ] **Comparar modelos de embeddings**: `multilingual-e5-small` frente a `nomic-embed-text-v1.5` (LM Studio) y `bge-m3`. Aciertos en el top-k con preguntas en español.
- [ ] **Keyword, vector e híbrido**: TF-IDF y **BM25** (*stopwords*, TF, IDF), cuándo gana cada búsqueda (por ejemplo, `MiradorPuerto_5G` o `112`) y la fusión con **RRF**. Conecta con `search_text` del curso de Azure.
- [ ] **Evaluación**: preguntas con su chunk esperado → *recall@k*, y averiguar qué falla (¿chunking, modelo, k o prompt?). Script final del pipeline.

---

> **Recordatorio**: el repo es público. Antes de cada commit, limpia las salidas de los notebooks y revisa que no haya secretos ni PDFs con copyright.
