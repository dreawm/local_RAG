# Arquitectura del RAG de local_RAG

El RAG tiene dos fases y usa **dos modelos** que no se hablan entre sí:
- **e5** (`multilingual-e5-small`, en Python): convierte textos en vectores para **buscar**;
- **qwen** (`qwen3-4b-instruct-2507`, en LM Studio): **lee el texto** de los chunks elegidos y **redacta**. Nunca ve un vector.

```mermaid
flowchart TB
    subgraph IDX["🗂️ INDEXACIÓN · una vez, offline"]
        direction TB
        PDF["📄 PDF<br/>data/raw/guia_apartamento.pdf"]
        MD["📝 Markdown<br/>con títulos, listas y tablas"]
        CH["✂️ 7 chunks<br/>≤ 800 caracteres ≈ 210 tokens<br/>título delante + metadata"]
        VEC["🔢 Índice: matriz 7 × 384<br/>un vector por chunk (norma 1)"]
        PDF -->|"Paso 1 · Parsing<br/>leer_pdf_markdown()<br/>pymupdf4llm"| MD
        MD -->|"Paso 2 · Chunking<br/>trocear_markdown()"| CH
        CH -->|"Paso 3 · Embeddings<br/>crear_indice()<br/>e5 + 'passage: '"| VEC
    end

    subgraph QRY["💬 CONSULTA · en cada pregunta, online"]
        direction TB
        P["❓ Pregunta del usuario<br/>¿Puedo llevar a mi perro?"]
        QV["🔢 Vector de la pregunta (384)<br/>e5 + 'query: '"]
        TOP["🏆 Top-k chunks<br/>indice @ pregunta → argsort<br/>buscar()"]
        PROMPT["🧩 Prompt aumentado · construir_mensajes()<br/>SYSTEM: reglas (solo contexto, 'No tengo esa información', cita la sección)<br/>USER: CONTEXTO = k chunks con [Sección: …] + PREGUNTA"]
        LLM["🤖 LM Studio · qwen3-4b-instruct-2507<br/>POST localhost:1234/v1/chat/completions<br/>temperature = 0 · ventana 8192 tokens<br/>preguntar_llm()"]
        R["✅ Respuesta + cita<br/>Sí, hasta 10 kg, 15 euros… [2. Normas de la casa]"]
        P --> QV --> TOP --> PROMPT -->|"Paso 4 · HTTP (httpx)"| LLM --> R
    end

    VEC -. "mismo modelo e5<br/>en las dos fases" .-> TOP
    P -. "la pregunta también va<br/>en el prompt" .-> PROMPT

    classDef e5 fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef llm fill:#fce7f3,stroke:#db2777,color:#831843
    classDef dato fill:#f3f4f6,stroke:#6b7280,color:#111827
    class VEC,QV,TOP e5
    class PROMPT,LLM llm
    class PDF,MD,CH,P,R dato
```

🟦 Azul: la parte de **vectores** (e5, la "R" de *Retrieval*). 🟪 Rosa: la parte de **texto** (prompt y LLM, la "A" de *Augmented* y la "G" de *Generation*).

## Qué recibe exactamente el LLM

```
┌─ SYSTEM ──────────────────────────────────────────────────────────┐
│ Eres el asistente de un apartamento turístico. Responde SOLO con   │  ← reglas (primer guardrail)
│ el CONTEXTO. Si no está: "No tengo esa información en la guía."    │     se reenvían en CADA llamada
│ Cita entre corchetes TODAS las secciones usadas.                   │
└────────────────────────────────────────────────────────────────────┘
┌─ USER ────────────────────────────────────────────────────────────┐
│ CONTEXTO:                                                          │
│ [Sección: 1. Llegada y salida]   texto del chunk (Markdown)        │  ← los k chunks recuperados
│ ---                                                                │     (texto, no vectores)
│ [Sección: 2. Normas de la casa]  texto del chunk (Markdown)        │
│ ---                                                                │
│ [Sección: 4. Precios …]          texto del chunk (Markdown)        │
│                                                                    │
│ PREGUNTA: ¿Puedo llevar a mi perro?                                │  ← la pregunta, al final
└────────────────────────────────────────────────────────────────────┘
```

Con memoria de conversación, los turnos anteriores (`user` / `assistant`) irían **entre** el system y este último mensaje.

## Dónde está cada pieza en el código

| Pieza | Archivo | Función |
|---|---|---|
| PDF → Markdown | `src/local_rag/loaders.py` | `leer_pdf_markdown` |
| Markdown → chunks | `src/local_rag/chunking.py` | `trocear_markdown` |
| Texto → vector | `src/local_rag/embeddings.py` | `cargar_modelo`, `embeber_documentos`, `embeber_consulta` |
| Índice y top-k | `src/local_rag/search.py` | `crear_indice`, `buscar` |
| Prompt aumentado + LLM | `src/local_rag/generation.py` | `construir_mensajes`, `preguntar_llm` |
| Todo junto | `notebooks/04_rag.ipynb` | `rag()` |
