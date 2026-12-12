from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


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

GRADER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", (
        "You are a strict relevance grader. Assess whether the retrieved document "
        "contains facts or semantic concepts useful for answering the user question. "
        "Respond strictly with 'yes' or 'no'."
    )),
    ("human", "Retrieved document:\n\n{document}\n\nUser question: {question}")
])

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
