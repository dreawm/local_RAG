# local_RAG

Un sistema **RAG (Retrieval Augmented Generation) construido a mano**, en Python y en local, con fines de aprendizaje: entender qué hay debajo de los RAG gestionados (Databricks, Azure AI Search), pieza a pieza. Cubre chunking, embeddings, similitud coseno, índices k-means/IVF, BM25, búsqueda híbrida y generación con un LLM.

La ruta completa, paso a paso, está en [`ROADMAP.md`](ROADMAP.md).

## Estructura

```
local_RAG/
├── notebooks/        # un notebook por paso (exploración)
├── src/local_rag/    # funciones consolidadas que importan los notebooks
├── data/raw/         # 1–2 PDFs de prueba (propios o de dominio público)
├── docs/             # bitácora: lo aprendido en cada paso
├── ROADMAP.md        # pasos 0–10
└── CLAUDE.md         # instrucciones para Claude Code
```

`data/processed/`, `indexes/` y el entorno `.venv/` no se versionan: se recrean al ejecutar los notebooks.

## Cómo empezar

```bash
conda activate ./.venv          # entorno conda del proyecto (Python 3.11)
python -m pip install -r requirements.txt
jupyter lab                     # abrir el notebook del paso y elegir el kernel "local_RAG (.venv)"
```

*(`requirements.txt` y la estructura de carpetas se crean en el paso 0.)*
