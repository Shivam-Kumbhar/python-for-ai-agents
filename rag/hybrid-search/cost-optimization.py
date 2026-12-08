# ===============token budgeting ================

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_openai import ChatOpenAI

load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env")

# =======creating a class for budgeting tokens for hybrid search========


class token_budget:
    # function to calculate the input and output tokens for a given query and results
    def __init__(
        self,
        query: str,
        results: list[Document],
        model_name: str | None = None,
    ) -> None:
        self.query = query
        self.results = results
        self.model_name = model_name or os.environ["MODEL"]
        self.input_tokens = self.calculate_input_tokens()
        self.output_tokens = self.calculate_output_tokens()

    def calculate_input_tokens(self) -> int:
        """Calculate the number of input tokens for the query and results."""
        # For simplicity, we will assume 1 token per word in the query and results.
        query_tokens = len(self.query.split())
        results_tokens = sum(len(doc.page_content.split()) for doc in self.results)
        return query_tokens + results_tokens

    def calculate_output_tokens(self) -> int:
        """Calculate the number of output tokens for the model's response."""
        # Reserve a fixed response budget for the configured model.
        return 50

    def total_tokens(self) -> int:
        """Calculate the total number of tokens (input + output)."""
        return self.input_tokens + self.output_tokens

    # function to stop the llm if the total tokens exceed a certain limit
    def check_token_limit(self, limit: int = 4096) -> bool:
        """Check if the total tokens exceed the limit."""
        return self.total_tokens() <= limit


sample_docs = [
    Document(
        page_content="PostgreSQL with pgvector enables fast cosine similarity search.",
        metadata={"source": "db_docs", "topic": "database"},
    ),
    Document(
        page_content=(
            "Reciprocal Rank Fusion (RRF) combines ranked results from semantic vector search "
            "and lexical BM25 keyword search using the formula 1 / (k + rank), where k is "
            "usually 60. This prevents high ranks in one retriever from completely drowning out "
            "strong matches in the other."
        ),
        metadata={"source": "rag_notes", "topic": "rag"},
    ),
    Document(
        page_content=(
            "Token budgeting ensures that your system prompt, conversation history, retrieved "
            "context chunks, and expected model response all fit safely inside the model's "
            "context window. When retrieved chunks exceed the budget, you either stop adding "
            "lower-ranked chunks or truncate them before calling the LLM, which keeps latency "
            "predictable and prevents context overflow errors."
        ),
        metadata={"source": "cost_notes", "topic": "optimization"},
    ),
    Document(
        page_content="LM Studio runs local GGUF models on port 1234.",
        metadata={"source": "setup_notes", "topic": "local_llm"},
    ),
]



if __name__ == "__main__":
    query = "How does RRF work in hybrid search?"
    results = sample_docs[:2]  # Assume we retrieved the first two documents
    budget_checker = token_budget(query=query, results=results)

    print(f"Model: {budget_checker.model_name}")
    print(f"Input tokens: {budget_checker.input_tokens}")
    print(f"Output tokens: {budget_checker.output_tokens}")
    print(f"Total tokens: {budget_checker.total_tokens()}")
    print(f"Within token limit: {budget_checker.check_token_limit(limit=4096)}")

    llm = ChatOpenAI(
        model=budget_checker.model_name,
        base_url=os.environ["BASE_URL"],
        api_key=os.environ["OPEN_AI_API_KEY"],
        timeout=30,
    )
    context = "\n\n".join(document.page_content for document in results)
    prompt = f"Context:\n{context}\n\nQuestion:\n{query}"
    response = llm.invoke(prompt)

    print(f"LLM response:\n{response.content}")