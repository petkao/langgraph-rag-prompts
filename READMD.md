Run this command inside `/Users/tzechungkao/langgraph-rag-prompts` to create the `README.md` file:

```bash
cat << 'EOF' > README.md
# LangGraph RAG Prompt Engineering

A modular reference implementation demonstrating how to design, structure, and enforce **typed prompt contracts** inside a stateful **LangChain + LangGraph** Retrieval-Augmented Generation (RAG) pipeline.

Instead of relying on a single monolithic system prompt, this repository isolates each reasoning step—query condensation, retrieval grading, and grounded synthesis—into dedicated LangGraph nodes backed by `ChatPromptTemplate` and Pydantic structured outputs.

---

## Architecture & Execution Flow

The graph executes a linear Corrective-style RAG flow where each node reads from and writes to a shared `TypedDict` state:

```text
[START] ──▶ rewrite_query ──▶ retrieve ──▶ grade_documents ──▶ generate ──▶ [END]

```

### Repository Layout

```text
langgraph-rag-prompts/
├── pyproject.toml              # Project metadata and LangChain/LangGraph dependencies
├── langgraph.json              # LangGraph CLI & LangSmith Studio graph configuration
├── .env.example                # Environment variable template (OpenAI & LangSmith)
└── src/
    └── rag_agent/
        ├── __init__.py
        ├── state.py            # TypedDict GraphState & Pydantic structured output schemas
        ├── prompts.py          # ChatPromptTemplates & Markdown document formatter
        ├── nodes.py            # Node implementations bound to LLMs and schemas
        └── graph.py            # StateGraph compilation and edge definitions

```

---

## State Schema (`src/rag_agent/state.py`)

### `GraphState`

The central state object passed across supersteps in `StateGraph`:

| Key | Type | Reducer / Behavior | Purpose |
| --- | --- | --- | --- |
| `messages` | `Annotated[list[AnyMessage], add_messages]` | Appends new messages while preserving history | Stores multi-turn conversation history (`HumanMessage`, `AIMessage`). |
| `question` | `str` | Overwrite | The raw user query from the current turn. |
| `rewritten_query` | `str` | Overwrite | Standalone, pronoun-resolved query generated for vector/keyword retrieval. |
| `documents` | `list[Document]` | Overwrite | Retrieved chunks initially populated by `retrieve` and filtered by `grade_documents`. |
| `generation` | `str` | Overwrite | Final grounded response (or deterministic fallback message). |

### Pydantic Output Contracts

* **`RewrittenQuery`**: Enforces `{ "query": str }` from `rewrite_query` so downstream retrievers receive clean text without conversational preamble.
* **`GradeDocuments`**: Enforces `{ "binary_score": Literal["yes", "no"] }` from `grade_documents` so relevance filtering behaves deterministically.

---

## Prompt Contracts (`src/rag_agent/prompts.py`)

### 1. `CONDENSE_PROMPT` (Query Rewriter)

* **Node:** `rewrite_query`
* **Inputs:** `chat_history` (prior turns), `question` (latest input)
* **Output Schema:** `RewrittenQuery`
* **Design Pattern:** Resolves coreferences (e.g., *"how does it scale?"* $\rightarrow$ *"how does FlashRankRerank scale?"*) and strips conversational filler while explicitly forbidding the model from answering the question prematurely.

### 2. `GRADER_PROMPT` (Retrieval Relevance Filter)

* **Node:** `grade_documents`
* **Inputs:** `document` (`page_content`), `question` (`rewritten_query`)
* **Output Schema:** `GradeDocuments`
* **Design Pattern:** Evaluates each retrieved chunk independently against the rewritten query, dropping irrelevant noise before synthesis to reduce context pollution and token waste.

### 3. `format_docs_markdown()` (Context Delimiter)

* **Helper Function:** Called inside `generate`
* **Design Pattern:** Converts `list[Document]` into structured Markdown blocks with explicit document indices, `source` metadata, and `relevance_score` headers separated by horizontal rules (`---`). Clear structural boundaries help the generator attribute facts accurately and avoid cross-chunk conflation.

### 4. `RAG_GENERATOR_PROMPT` (Grounded Synthesizer)

* **Node:** `generate`
* **Inputs:** `context` (Markdown string), `chat_history`, `question`
* **Output:** `AIMessage`
* **Design Pattern:**
* Enforces strict closed-book grounding (`"Answer ... using ONLY the Markdown-formatted context blocks below"`).
* Requires inline source attribution (`[Document Number]`).
* Pairs with a deterministic Python guard in `generate()` that short-circuits with `"Insufficient context to answer."` whenever `documents` is empty.



---

## Local Setup & LangGraph Studio

### 1. Create Virtual Environment & Install Dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e . "langgraph-cli[inmem]"

```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and populate your API keys:

```bash
cp .env.example .env

```

```env
OPENAI_API_KEY=sk-...
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=langgraph-rag-prompts

```

### 3. Launch Local Server & LangSmith Studio

Start the in-memory LangGraph development server using `langgraph.json`:

```bash
langgraph dev

```

Once running, open the Studio URL printed in your terminal to inspect node-by-node state transitions, test prompt variations, and view LangSmith traces.

---

## Extending the Pipeline

* **Retriever Integration (`src/rag_agent/graph.py`):** Replace `retrieve_stub` with a Top-K vector retriever (e.g., returning 5–10 candidates) wrapped in a `ContextualCompressionRetriever` with `FlashRankRerank`.
* **Corrective Routing:** Add a conditional edge after `grade_documents` that routes to a query-reformulation or web-search fallback node when `len(state["documents"]) == 0`.
EOF

```

### Commit and Push the `README.md`
```bash
git add README.md
git commit -m "Add comprehensive README documenting prompt contracts, state schema, and Studio setup"
git push

```

Here is the complete, self-contained `README.md` with everything combined into a single block—including the Mermaid diagrams, full prompt templates and schemas, file structure, state documentation, smoke test, and LangGraph Studio instructions—so you can copy and paste it into Antigravity IDE in one shot:

```markdown
# LangGraph RAG Prompt Engineering

A modular reference architecture demonstrating how to design, structure, and enforce **typed prompt contracts** inside a stateful **LangChain + LangGraph** Retrieval-Augmented Generation (RAG) agent.

Rather than relying on a single monolithic system prompt, this repository isolates each cognitive step—query condensation, relevance grading, and grounded synthesis—into dedicated LangGraph nodes backed by `ChatPromptTemplate` and Pydantic structured output schemas.

---

## Architecture & State Flow

### Graph Execution Topology

```mermaid
flowchart LR
    START([START]) --> RW[rewrite_query<br/>CONDENSE_PROMPT]
    RW --> RET[retrieve<br/>Top-K / Reranker]
    RET --> GR[grade_documents<br/>GRADER_PROMPT]
    GR --> GEN[generate<br/>RAG_GENERATOR_PROMPT]
    GEN --> END([END])

    classDef llmNode fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#f8fafc;
    classDef dataNode fill:#0f172a,stroke:#94a3b8,stroke-width:1.5px,color:#e2e8f0;
    classDef terminal fill:#064e3b,stroke:#34d399,stroke-width:2px,color:#ecfdf5;

    class RW,GR,GEN llmNode;
    class RET dataNode;
    class START,END terminal;

```

### Node-to-State Data Contract

```mermaid
sequenceDiagram
    autonumber
    participant User
    participant State as GraphState (TypedDict)
    participant Rewrite as rewrite_query
    participant Retrieve as retrieve
    participant Grader as grade_documents
    participant Generator as generate

    User->>State: Initialize {question, messages}
    State->>Rewrite: chat_history + question
    Rewrite-->>State: Update rewritten_query (RewrittenQuery)
    State->>Retrieve: rewritten_query
    Retrieve-->>State: Populate documents (list[Document])
    State->>Grader: rewritten_query + each Document
    Grader-->>State: Filter documents (GradeDocuments: "yes" | "no")
    alt len(documents) == 0
        Generator-->>State: Short-circuit: "Insufficient context to answer."
    else len(documents) > 0
        Generator->>Generator: format_docs_markdown(documents)
        Generator-->>State: Update generation + append AIMessage
    end

```

---

## Repository Structure

```text
langgraph-rag-prompts/
├── pyproject.toml              # Package metadata and LangChain/LangGraph dependencies
├── langgraph.json              # LangGraph CLI & LangSmith Studio entrypoint manifest
├── .env.example                # Environment variable template (OpenAI & LangSmith)
├── .gitignore                  # Virtual environment, cache, and secret exclusions
└── src/
    └── rag_agent/
        ├── __init__.py
        ├── state.py            # TypedDict GraphState & Pydantic structured output models
        ├── prompts.py          # ChatPromptTemplates & Markdown context formatter
        ├── nodes.py            # Stateless node functions bound to LLMs and schemas
        └── graph.py            # StateGraph wiring and compiled graph export

```

---

## State Schema (`src/rag_agent/state.py`)

### `GraphState`

Every superstep in `StateGraph` reads from and writes partial updates back to `GraphState`:

| Key | Type | Reducer / Update Rule | Description |
| --- | --- | --- | --- |
| `messages` | `Annotated[list[AnyMessage], add_messages]` | **Append** (`add_messages`) | Accumulates multi-turn conversation history (`HumanMessage`, `AIMessage`) across invocations. |
| `question` | `str` | **Overwrite** | Raw user prompt for the current turn. |
| `rewritten_query` | `str` | **Overwrite** | Standalone, coreference-resolved search query produced by `rewrite_query`. |
| `documents` | `list[Document]` | **Overwrite** | Candidate chunks from `retrieve`, subsequently filtered in-place by `grade_documents`. |
| `generation` | `str` | **Overwrite** | Final grounded answer or deterministic fallback string. |

### Structured Output Contracts

Binding Pydantic models via `llm.with_structured_output(...)` avoids fragile string parsing between graph nodes:

```python
class GradeDocuments(BaseModel):
    binary_score: Literal["yes", "no"] = Field(
        description="Documents are relevant to the question, 'yes' or 'no'"
    )


class RewrittenQuery(BaseModel):
    query: str = Field(
        description="Standalone, keyword-optimized search query"
    )

```

---

## Prompt Engineering Contracts (`src/rag_agent/prompts.py`)

| Prompt / Helper | Target Node | Input Variables | Output Type | Core Design Principle |
| --- | --- | --- | --- | --- |
| `CONDENSE_PROMPT` | `rewrite_query` | `chat_history`, `question` | `RewrittenQuery` | Resolves pronouns (*"how does it scale?"* → *"how does FlashRankRerank scale?"*) and strips filler while forbidding premature answering. |
| `GRADER_PROMPT` | `grade_documents` | `document`, `question` | `GradeDocuments` | Evaluates each retrieved chunk independently against `rewritten_query` to prune irrelevant noise before generation. |
| `format_docs_markdown()` | `generate` (helper) | `list[Document]` | `str` (Markdown) | Wraps each chunk in `#### Document [i]` headers with `source` and `relevance_score` metadata separated by `---` delimiters to reduce cross-chunk conflation. |
| `RAG_GENERATOR_PROMPT` | `generate` | `context`, `chat_history`, `question` | `AIMessage` | Enforces strict closed-book grounding (`ONLY` use provided Markdown blocks) and inline citations (`[Document Number]`). |

### 1. Query Condensation (`CONDENSE_PROMPT`)

Isolates multi-turn conversation history from the retriever by rewriting ambiguous follow-ups into standalone search queries:

```python
CONDENSE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", (
        "Given the conversation history and the latest user question, formulate a "
        "standalone search query that can be understood without the chat history. "
        "Strip conversational filler and expand ambiguous pronouns. "
        "Do NOT answer the question—only reformulate it."
    )),
    MessagesPlaceholder(variable_name="chat_history", optional=True),
    ("human", "{question}")
])

```

### 2. Relevance Grading (`GRADER_PROMPT`)

Filters out low-signal documents before synthesis so irrelevant context does not degrade answer faithfulness:

```python
GRADER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", (
        "You are a strict relevance grader. Assess whether the retrieved document "
        "contains facts or semantic concepts useful for answering the user question. "
        "Respond strictly with 'yes' or 'no'."
    )),
    ("human", "Retrieved document:\n\n{document}\n\nUser question: {question}")
])

```

### 3. Markdown Context Delimiter (`format_docs_markdown`)

Structures retrieved chunks with explicit boundaries and metadata headers:

```python
def format_docs_markdown(docs: list[Document]) -> str:
    if not docs:
        return "No relevant documents retrieved."
    formatted = []
    for i, doc in enumerate(docs, start=1):
        source = doc.metadata.get("source", f"doc_{i}")
        score = doc.metadata.get("relevance_score", "N/A")
        formatted.append(
            f"#### Document [{i}] (Source: `{source}` | Relevance: {score})\n"
            f"{doc.page_content.strip()}"
        )
    return "\n\n---\n\n".join(formatted)

```

### 4. Grounded Synthesis (`RAG_GENERATOR_PROMPT`)

Separates immutable grounding policies from dynamic Markdown context and chat history:

```python
RAG_GENERATOR_PROMPT = ChatPromptTemplate.from_messages([
    ("system", (
        "You are a precise technical assistant. Answer the user's question using ONLY "
        "the Markdown-formatted context blocks below. Do not extrapolate.\n"
        "If the context lacks the answer, respond with: 'Insufficient context to answer.'\n"
        "Cite sources inline using [Document Number].\n\n"
        "### Retrieved Context\n{context}"
    )),
    MessagesPlaceholder(variable_name="chat_history", optional=True),
    ("human", "{question}")
])

```

### Deterministic Empty-Context Guard

Rather than relying on the LLM to gracefully handle an empty `{context}` block, `generate()` in `src/rag_agent/nodes.py` explicitly checks `if not docs:` in Python and short-circuits with `"Insufficient context to answer."`, avoiding unnecessary token spend and hallucination risk.

---

## Running & Testing Locally

### 1. Create a Virtual Environment and Install Dependencies

From the root of `langgraph-rag-prompts`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e . "langgraph-cli[inmem]"

```

### 2. Configure API Keys

Copy `.env.example` to `.env` and add your credentials:

```bash
cp .env.example .env

```

```env
OPENAI_API_KEY=sk-...
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=langgraph-rag-prompts

```

### 3. Run via Python Script (Quick Smoke Test)

Because `retrieve_stub` passes through `state["documents"]`, you can test the full prompt pipeline immediately by injecting sample `Document` objects:

```bash
python3 -c '
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage
from rag_agent.graph import graph

sample_docs = [
    Document(
        page_content="FlashRankRerank re-orders top-K retrieved candidates using lightweight cross-encoders.",
        metadata={"source": "retrieval_guide.md", "relevance_score": 0.94},
    ),
    Document(
        page_content="The cafeteria serves lunch from 11:30 AM to 2:00 PM.",
        metadata={"source": "campus_faq.md", "relevance_score": 0.12},
    ),
]

result = graph.invoke({
    "question": "How does it re-order candidates?",
    "messages": [
        HumanMessage(content="Tell me about FlashRankRerank."),
        HumanMessage(content="How does it re-order candidates?"),
    ],
    "documents": sample_docs,
})

print("Rewritten Query:", result["rewritten_query"])
print("Kept Docs:", len(result["documents"]))
print("Generation:", result["generation"])
'

```

### 4. Launch Local Server & LangSmith Studio

`langgraph.json` registers `./src/rag_agent/graph.py:graph` under the name `rag_agent`. Start the local development server:

```bash
langgraph dev

```

Open the **LangSmith Studio** URL printed in your terminal to:

* Visualize the graph topology and inspect state mutations after every node.
* Edit prompt templates in `src/rag_agent/prompts.py` with live hot-reload.
* Inspect token usage, latency, and structured outputs in LangSmith traces.

---

## Roadmap & Extension Points

* **Retriever Integration (`src/rag_agent/graph.py`):** Replace `retrieve_stub` with a Top-K vector retriever (returning ~5–10 candidates) wrapped in a `ContextualCompressionRetriever` with `FlashRankRerank`.
* **Corrective Fallback Routing:** Add a conditional edge after `grade_documents` that routes to a query-reformulation or web-search node when `len(state["documents"]) == 0`.
* **Automated Prompt Evaluation:** Add a `tests/` suite using `pytest` and `deepeval` (`FaithfulnessMetric`, `ContextualRelevancyMetric`, `AnswerRelevancyMetric`) to regression-test prompt edits.

```

<ElicitationsGroup message="Once saved and pushed, what would you like to build next?">
  <Elicitation label="Replace retrieve_stub with a Top-K retriever and FlashRankRerank" query="Update nodes.py, graph.py, and pyproject.toml to replace retrieve_stub with a concrete Top-K vector retriever paired with FlashRankRerank."/>
  <Elicitation label="Add a conditional web-search fallback edge in graph.py" query="Add a conditional edge after grade_documents in graph.py that routes to a web search fallback node when zero documents pass relevance grading."/>
  <Elicitation label="Add pytest and DeepEval evaluation tests for these prompts" query="Create a tests/ directory with pytest and DeepEval faithfulness and relevancy tests for the RAG prompts in prompts.py."/>
</ElicitationsGroup>

```