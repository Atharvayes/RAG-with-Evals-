
# from dotenv import load_dotenv
# from .file_reader import extract_paragraphs

# from langchain_core.vectorstores import InMemoryVectorStore
# from langchain_huggingface import HuggingFaceEmbeddings

# load_dotenv()

# # Hugging Face embedding model
# embedding = HuggingFaceEmbeddings(
#     model_name="sentence-transformers/all-MiniLM-L6-v2",
#     model_kwargs={"device": "cpu"},
#     encode_kwargs={"normalize_embeddings": True}
# )

# # Initialize vector store
# vectore_store = InMemoryVectorStore(embedding)

# # Extract PDF chunks
# chunks = extract_paragraphs("pdfs/Penguins_ACL.pdf")

# # Generate embeddings and index chunks
# vectore_store.add_texts(texts=chunks)

# print(f"Indexed {len(chunks)} chunks")


# from langchain_core.vectorstores import InMemoryVectorStore
# from langchain_huggingface import HuggingFaceEmbeddings

# from .file_reader import extract_all_markdown_chunks


# # --------------------------------------------------
# # 1. Initialize Hugging Face embedding model
# # --------------------------------------------------

# embedding_model = HuggingFaceEmbeddings(
#     model_name="sentence-transformers/all-MiniLM-L6-v2",
#     model_kwargs={
#         "device": "cpu"
#     },
#     encode_kwargs={
#         "normalize_embeddings": True
#     },
# )


# # --------------------------------------------------
# # 2. Create vector store
# # --------------------------------------------------

# vectore_store = InMemoryVectorStore(
#     embedding=embedding_model
# )


# # --------------------------------------------------
# # 3. Convert PDFs to Markdown and chunk Markdown
# # --------------------------------------------------

# chunks = extract_all_markdown_chunks()


# # --------------------------------------------------
# # 4. Index chunks
# # --------------------------------------------------

# if chunks:
#     vectore_store.add_texts(
#         texts=chunks
#     )

#     print(f"Successfully indexed {len(chunks)} chunks.")

# else:
#     print("No chunks found. Please check your PDF and Markdown files.")




from pathlib import Path

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore

from .file_reader import (
    MARKDOWN_DIR,
    convert_all_pdfs,
    extract_all_markdown_chunks,
)


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

EMBEDDING_MODEL = (
    "sentence-transformers/all-MiniLM-L6-v2"
)


# ---------------------------------------------------------
# Embedding model
# ---------------------------------------------------------

embeddings = HuggingFaceEmbeddings(
    model_name=EMBEDDING_MODEL,
    model_kwargs={
        "device": "cpu"
    },
    encode_kwargs={
        "normalize_embeddings": True
    },
)


# ---------------------------------------------------------
# PDF -> Markdown -> Structured chunks
# ---------------------------------------------------------

def create_documents():
    """
    Convert PDFs to Markdown and create structured chunks.

    Pipeline:
        PDFs -> Markdown -> structured Documents
    """

    print("\nConverting PDFs to Markdown...")

    convert_all_pdfs()

    print("\nCreating structured chunks...")

    documents = extract_all_markdown_chunks()

    if not documents:
        raise ValueError(
            "No chunks were created from the Markdown files."
        )

    print(
        f"\nTotal chunks created: {len(documents)}"
    )

    return documents


# ---------------------------------------------------------
# Vector store
# ---------------------------------------------------------

def build_vector_store():
    """
    Build an in-memory vector store from the structured
    Markdown chunks.
    """

    documents = create_documents()

    print("\nCreating embeddings and indexing...")

    vector_store = InMemoryVectorStore.from_documents(
        documents=documents,
        embedding=embeddings,
    )

    print(
        f"Successfully indexed {len(documents)} chunks."
    )

    return vector_store


# ---------------------------------------------------------
# Global vector store
# ---------------------------------------------------------

# This is initialized when indexing.py is imported.
# The agent and tools should import this same object
# within the same Python process.

vectore_store = build_vector_store()


# ---------------------------------------------------------
# Run directly for testing
# ---------------------------------------------------------

if __name__ == "__main__":

    print("\nVector store is ready.")

    test_query = (
        "What are the rules for a kick-off?"
    )

    results = vectore_store.similarity_search(
        query=test_query,
        k=3,
    )

    print("\nTest retrieval results:")

    for index, document in enumerate(
        results,
        start=1,
    ):

        print(f"\nResult {index}")
        print("-" * 50)

        print(
            document.page_content[:800]
        )

        print("\nMetadata:")
        print(
            document.metadata
        )
