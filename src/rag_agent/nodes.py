from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI
from .prompts import (
    CONDENSE_PROMPT,
    GRADER_PROMPT,
    RAG_GENERATOR_PROMPT,
    format_docs_markdown,
)
from .state import GradeDocuments, GraphState, RewrittenQuery

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)


def rewrite_query(state: GraphState) -> dict:
    chain = CONDENSE_PROMPT | llm.with_structured_output(RewrittenQuery)
    result = chain.invoke({
        "chat_history": state.get("messages", [])[:-1],
        "question": state["question"],
    })
    return {"rewritten_query": result.query}


def grade_documents(state: GraphState) -> dict:
    chain = GRADER_PROMPT | llm.with_structured_output(GradeDocuments)
    filtered_docs = []
    for doc in state.get("documents", []):
        score = chain.invoke({
            "question": state["rewritten_query"],
            "document": doc.page_content,
        })
        if score.binary_score == "yes":
            filtered_docs.append(doc)
    return {"documents": filtered_docs}


def generate(state: GraphState) -> dict:
    docs = state.get("documents", [])
    if not docs:
        msg = "Insufficient context to answer."
        return {"generation": msg, "messages": [AIMessage(content=msg)]}

    context_md = format_docs_markdown(docs)
    chain = RAG_GENERATOR_PROMPT | llm
    response = chain.invoke({
        "context": context_md,
        "chat_history": state.get("messages", [])[:-1],
        "question": state["question"],
    })
    return {"generation": response.content, "messages": [response]}
