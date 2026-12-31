# 04 · RAG de punta a punta

## Qué se hizo
- **Carlos configuró LM Studio a mano**: levantó el servidor (`lms server start`), cargó `qwen3-4b-instruct-2507` con 8192 tokens de contexto, lo probó con `curl` y añadió `LLM_BASE_URL` y `LLM_MODELO` a `.env.example` (y se creó `.env`).
- Buscador mínimo (`src/local_rag/search.py`): `crear_indice` (fase de indexación) y `buscar` (`indice @ pregunta` → `argsort` → top-k).
- Generación (`src/local_rag/generation.py`): prompt aumentado (system con reglas + user con los chunks etiquetados por sección + pregunta) y llamada HTTP con `httpx` a LM Studio.
- Experimentos sin RAG frente a con RAG, y el trade-off de **k**.
- Diagrama de la arquitectura completa: [`arquitectura-rag.md`](arquitectura-rag.md).

## Qué se aprendió
- Un RAG usa **dos modelos** que no se hablan: **e5** busca (vectores) y **qwen** redacta (texto). **El LLM nunca ve un vector**: la conexión es **texto pegado en el prompt** (la "A" de *Augmented*, en `construir_mensajes`).
- Sin contexto, el LLM **alucina con seguridad** (dijo que no se admiten mascotas e inventó un "sitio oficial"): genera lo más *probable*, no lo verdadero.
- Para que diga "no lo sé" hacen falta dos piezas: la **regla** del system prompt y el **contexto** con el que comparar.
- El LLM **no tiene memoria**: el system prompt (y un posible historial) se **reenvía en cada petición**. El system prompt es el primer guardrail, pero blando (*prompt injection*); en producción se añaden filtros fuera del modelo.
- **Temperatura**: 0 = determinista (siempre el token más probable); cuanto más alta, más aleatoria. En RAG, 0 o casi 0.
- **k = cuántos chunks del ranking recibe el LLM.** Si es pequeña, puede faltar la respuesta; si es grande, añade ruido, tiempo y tokens. Lo habitual es entre 3 y 5.
- La ventana de contexto (8192) es un **límite de capacidad**; en una API de pago, el **coste** son los tokens que se envían en cada pregunta.
- **Memoria de conversación**: se guarda en tu lado (JSON o base de datos) y se reenvía lo relevante (los últimos N turnos, un resumen o recuperación sobre la memoria).

## Decisiones
- LLM local con **LM Studio** (`qwen3-4b-instruct-2507`, *instruct*, sin razonamiento, 2,3 GB), por HTTP con `httpx` para ver el JSON. Configuración en `.env` (`python-dotenv`), con valores por defecto si no existe.
- `temperature = 0` y `max_tokens = 500`.
- Cada chunk va al prompt con su etiqueta `[Sección: …]`, y se pide citar **todas** las secciones usadas. Con esa etiqueta, el LLM pasó de citar una sola sección a citar las dos.
- k por defecto = 3.
- Los antiguos pasos 4–10 se reestructuraron: Carlos ya vio en la maestría la similitud, el kNN y el k-means. Lo demás queda en "Opcionales".

## Resultados del experimento (`notebooks/04_rag.ipynb`)
| pregunta | sin RAG | con RAG (k=3) |
|---|---|---|
| ¿Puedo llevar a mi perro? | "¡Claro que sí!" + consejos genéricos (18 tokens de prompt) | ✅ hasta 10 kg, 15 €, sin sofás ni camas [2. Normas de la casa] (666 tokens) |
| ¿Dónde está la contraseña del wifi? | tutorial genérico sobre routers | ✅ en la tarjeta del recibidor [3. Wifi…] |
| ¿Hay piscina? | "¿De qué lugar hablas?" | ✅ "No tengo esa información en la guía." |

*"Llego a las 13:00 con mi perro. ¿Qué tengo que saber?"* (necesita 2 secciones):

| k | tokens de prompt | tiempo | resultado |
|---|---|---|---|
| 1 | 344 | 3 s | ❌ falta la sección Normas: no puede confirmar lo del perro |
| 2 | 536 | 10 s | ✅ completo, cita las 2 secciones |
| 3 | 634 | 12 s | ✅ completo, algo de relleno |
| 7 | 1274 | 26 s | ⚠️ ruido (wifi, lavadora, botiquín) y una frase inventada |

Además, con k=1, *"¿Puedo llevar a mi perro?"* recupera "Llegada y salida" (0,801) en vez de "Normas" (0,798) → "No tengo esa información": falla la **búsqueda**, no el LLM.

Versiones: `httpx 0.29.0`, `python-dotenv 1.2.5`, LM Studio con `qwen3-4b-instruct-2507` (GGUF, 2,28 GB).

## Dudas abiertas
- La búsqueda falla por márgenes de milésimas (0,801 frente a 0,798): ¿lo mejoraría otro modelo de embeddings o la búsqueda híbrida (BM25)? → Opcionales.
- ¿Cómo añadir memoria de conversación (historial) sin disparar los tokens?
- ¿Cómo responde un modelo mayor (`qwen/qwen3.5-9b`) con el mismo prompt? Basta con cambiar `LLM_MODELO` en `.env`.
