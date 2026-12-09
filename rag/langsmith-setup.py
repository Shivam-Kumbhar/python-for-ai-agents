# ========langsmith observablity here ============

import os

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langsmith import traceable
from langsmith.run_trees import RunTree

load_dotenv()


# =========creating a basic qureey to the llm =======
@traceable
def query_llm(query: str) -> str:
    # Create a ChatOpenAI instance with the specified model and API key
    llm = ChatOpenAI(
        model=os.getenv("MODEL"),
        base_url=os.getenv("BASE_URL"),
        api_key=os.getenv("OPEN_AI_API_KEY"),
        # temperature=0.7,
        # max_tokens=150,
    )

    # Create a prompt template for the query
    prompt_template = ChatPromptTemplate.from_template(
        "You are a helpful assistant. Answer the following question:\n{query}"
    )

    # Format the prompt with the query
    prompt = prompt_template.format_prompt(query=query)

    # Get the response from the LLM
    response = llm.invoke(prompt.to_messages())

    # Return the text of the response
    return response.content


if __name__ == "__main__":
    # Example usage of the query_llm function
    user_query = "What is the capital of France?"
    answer = query_llm(user_query)
    print(f"Answer: {answer}")
