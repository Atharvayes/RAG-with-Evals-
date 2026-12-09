
# from . import tools as tl
# from .prompts import system_agent_prompt
# from langchain_groq import ChatGroq
# from .tools import collecting_info
# from langchain.agents import create_agent
# from langchain.messages import HumanMessage

# llm = ChatGroq(
#     model="openai/gpt-oss-20b",
#     temperature=0
# )

# agent = create_agent(
#     model=llm,
#     tools=[collecting_info],
#     system_prompt=system_agent_prompt
# )

# def ask(question) -> dict:
#     """Answer the user's question about the PDF."""

#     tl.last_retrieved_context = []

#     result = agent.invoke(
#         {"messages": [HumanMessage(content=question)]}
#     )

#     # Get the final AI response
#     messages = result["messages"]

#     answer = messages[-1].content

#     return {
#         "answer": answer,
#         "context": tl.last_retrieved_context
#     }

# print(ask("What is the main topic of the PDF?"))



from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain.messages import HumanMessage

from . import tools as tl
from .prompts import system_agent_prompt


load_dotenv()


# Initialize Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
)


# Create the RAG agent
agent = create_agent(
    model=llm,
    tools=[tl.collecting_info],
    system_prompt=system_agent_prompt,
)


def ask(question: str) -> dict:
    """
    Ask a question about the indexed Markdown documents.

    Returns:
        answer: Agent's response
        context: Retrieved document chunks
    """

    # Clear context from the previous question
    tl.last_retrieved_context = []

    # Invoke the agent
    result = agent.invoke(
        {
            "messages": [
                HumanMessage(content=question)
            ]
        }
    )

    # Get the final assistant response
    messages = result["messages"]

    answer = messages[-1].content

    # Get the retrieved chunks
    context = tl.last_retrieved_context

    return {
        "answer": answer,
        "context": context,
    }


if __name__ == "__main__":
    question = input("Ask a question: ")

    response = ask(question)

    print("\nAnswer:")
    print(response["answer"])

    print("\nRetrieved Context:")
    for chunk in response["context"]:
        print("-" * 50)
        print(chunk)
