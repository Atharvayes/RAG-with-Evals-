# from .indexing import vectore_store
# from langchain.tools import tool

# last_retrieved_context = []

# @tool
# def collecting_info(query: str) -> str:
#     """
#     Search the PDF knowledge base and return relevant information
#     for the user's question
#     """
#     global last_retrieved_context

#     docs = vectore_store.similarity_search(query, k=2) 

#     # save the Real retrieved chunks
#     last_retrieved_context = [doc.page_content for doc in docs]

#     return "\n\n".join(last_retrieved_context)


from langchain.tools import tool

from .indexing import vectore_store


# Stores the chunks retrieved during the current question
last_retrieved_context = []


@tool
def collecting_info(query: str) -> str:
    """
    Retrieve relevant information from the indexed Markdown documents.

    Use this tool when answering questions about the documents.
    Input should be a clear search query related to the user's question.
    """

    global last_retrieved_context

    # Retrieve the most relevant chunks
    documents = vectore_store.similarity_search(
        query=query,
        k=4,
    )

    # Extract text from retrieved documents
    last_retrieved_context = [
        document.page_content for document in documents
    ]

    if not last_retrieved_context:
        return "No relevant information was found in the documents."

    # Return retrieved context to the agent
    context = "\n\n".join(last_retrieved_context)

    return context
