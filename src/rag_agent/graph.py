from langgraph.graph import END, START, StateGraph
from .nodes import generate, grade_documents, rewrite_query
from .state import GraphState


def retrieve_stub(state: GraphState) -> dict:
    # Replace with your Top-K retriever + reranker (e.g., FlashRankRerank)
    return {"documents": state.get("documents", [])}


workflow = StateGraph(GraphState)
workflow.add_node("rewrite_query", rewrite_query)
workflow.add_node("retrieve", retrieve_stub)
workflow.add_node("grade_documents", grade_documents)
workflow.add_node("generate", generate)

workflow.add_edge(START, "rewrite_query")
workflow.add_edge("rewrite_query", "retrieve")
workflow.add_edge("retrieve", "grade_documents")
workflow.add_edge("grade_documents", "generate")
workflow.add_edge("generate", END)

graph = workflow.compile()
