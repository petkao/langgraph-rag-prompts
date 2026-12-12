from typing import Annotated, Literal, TypedDict
from langchain_core.documents import Document
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field


class GraphState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    question: str
    rewritten_query: str
    documents: list[Document]
    generation: str


class GradeDocuments(BaseModel):
    binary_score: Literal["yes", "no"] = Field(
        description="Documents are relevant to the question, 'yes' or 'no'"
    )


class RewrittenQuery(BaseModel):
    query: str = Field(
        description="Standalone, keyword-optimized search query"
    )
