# 00 · Entorno

## Qué se hizo
- Estructura del proyecto: `notebooks/`, `src/local_rag/` (con `__init__.py`), `data/raw/` y `docs/`.
- En el `.venv` (conda, Python 3.11.18): `jupyterlab` e `ipykernel`.
- Kernel registrado como **`local_RAG (.venv)`** (`name: local_rag`).
- `pyproject.toml` mínimo e instalación editable (`pip install -e .`).
- `requirements.txt` con las versiones fijadas y `.env.example` vacío.

## Qué se aprendió
- El **kernel** es el proceso de Python que ejecuta las celdas. Registrar el del `.venv` garantiza que el notebook usa las librerías del proyecto (comprobable con `sys.executable`).
- **Modo editable** (`-e`): pip no copia el código, sino que apunta a `src/`. Si cambias un `.py`, el cambio se ve en el notebook sin reinstalar (basta con reiniciar el kernel o usar `%autoreload`).
- **Layout `src/`**: obliga a importar el paquete instalado y no un archivo suelto de la carpeta actual, lo que evita imports "que funcionan por casualidad".

## Decisiones
- `jupyterlab` (y no solo `ipykernel`) para poder abrir los notebooks también en el navegador; en VS Code basta con elegir el kernel.
- **PyTorch se deja para el paso 3**: es una descarga grande y aún no hace falta. Ahí se comprobará **MPS**.
- `requirements.txt` solo lista dependencias **directas**, agrupadas por paso.

## Resultados del experimento (`notebooks/00_entorno.ipynb`)
| Comprobación | Resultado |
|---|---|
| Versión de Python | 3.11.18 |
| Intérprete | `…/local_RAG/.venv/bin/python` ✅ |
| `import local_rag` | 0.0.1, desde `src/local_rag/__init__.py` ✅ |
| PyTorch / MPS | pendiente (paso 3) |

Versiones: `jupyterlab 4.7.0`, `ipykernel 7.4.0`.

## Dudas abiertas
- ¿LLM local o por API en el paso 7? (decide qué variables irán en `.env.example`).
- ¿Usar `nbstripout` para limpiar salidas automáticamente antes de cada commit?
