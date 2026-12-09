# from pymupdf import open
# import re
# from typing import List
# from pathlib import Path

# def extract_paragraphs(pdf_path: str | Path) -> List[str]:
#     """this function takes a pdf path and return an array of its paragraphs"""
#     doc = open(pdf_path)
#     paragraphs = []

#     for page in doc:
#         # get blocks from the page
#         blocks = page.get_text("blocks")

#         # sort blocks from top to bottom
#         blocks = sorted(blocks, key=lambda b:(b[1], b[0]))

#         for block in blocks:
#             text = block[4]

#             # Replace line breaks inside a paragraph with spaces
#             text = re.sub(r"\r+", " ", text).strip()

#             if text:
#                 paragraphs.append(text)

#     return paragraphs

# #print(len(extract_paragraphs("../pdfs/Penguins_ACL.pdf")))



# from pathlib import Path

# import fitz

# from langchain_text_splitters import (
#     MarkdownHeaderTextSplitter,
#     RecursiveCharacterTextSplitter,
# )


# # Project directories
# PROJECT_ROOT = Path(__file__).resolve().parent.parent

# PDF_DIR = PROJECT_ROOT / "pdfs"
# MARKDOWN_DIR = PROJECT_ROOT / "markdown"


# def convert_pdf_to_markdown(pdf_path: Path) -> Path:
#     """
#     Convert a PDF file into a Markdown file.

#     Each PDF page is represented in the Markdown file
#     with a page marker to preserve page information.
#     """

#     MARKDOWN_DIR.mkdir(parents=True, exist_ok=True)

#     markdown_path = MARKDOWN_DIR / f"{pdf_path.stem}.md"

#     markdown_content = []

#     with fitz.open(pdf_path) as pdf:

#         for page_number, page in enumerate(pdf, start=1):

#             page_text = page.get_text("text").strip()

#             if not page_text:
#                 continue

#             markdown_content.append(
#                 f"\n\n<!-- page: {page_number} -->\n\n"
#             )

#             markdown_content.append(page_text)

#     markdown_path.write_text(
#         "".join(markdown_content),
#         encoding="utf-8"
#     )

#     print(f"Converted: {pdf_path.name} -> {markdown_path.name}")

#     return markdown_path


# def convert_all_pdfs() -> list[Path]:
#     """
#     Convert every PDF in the pdfs directory into Markdown.
#     """

#     if not PDF_DIR.exists():
#         raise FileNotFoundError(
#             f"PDF directory not found: {PDF_DIR}"
#         )

#     pdf_files = list(PDF_DIR.glob("*.pdf"))

#     if not pdf_files:
#         raise FileNotFoundError(
#             f"No PDF files found in {PDF_DIR}"
#         )

#     markdown_files = []

#     for pdf_path in pdf_files:
#         markdown_path = convert_pdf_to_markdown(pdf_path)
#         markdown_files.append(markdown_path)

#     return markdown_files


# def extract_paragraphs(
#     markdown_path: Path | str,
#     chunk_size: int = 1000,
#     chunk_overlap: int = 150,
# ) -> list[str]:
#     """
#     Read a Markdown file and split it into chunks.

#     Markdown headings are used to preserve document structure
#     before further splitting into smaller chunks.
#     """

#     markdown_path = Path(markdown_path)

#     if not markdown_path.exists():
#         raise FileNotFoundError(
#             f"Markdown file not found: {markdown_path}"
#         )

#     markdown_text = markdown_path.read_text(
#         encoding="utf-8"
#     )

#     # Split using Markdown heading structure
#     header_splitter = MarkdownHeaderTextSplitter(
#         headers_to_split_on=[
#             ("#", "Header 1"),
#             ("##", "Header 2"),
#             ("###", "Header 3"),
#         ],
#         strip_headers=False,
#     )

#     header_documents = header_splitter.split_text(
#         markdown_text
#     )

#     # Split large sections into smaller chunks
#     text_splitter = RecursiveCharacterTextSplitter(
#         chunk_size=chunk_size,
#         chunk_overlap=chunk_overlap,
#         separators=[
#             "\n\n",
#             "\n",
#             ". ",
#             " ",
#             "",
#         ],
#     )

#     chunk_documents = text_splitter.split_documents(
#         header_documents
#     )

#     chunks = [
#         document.page_content
#         for document in chunk_documents
#         if document.page_content.strip()
#     ]

#     return chunks


# def extract_all_markdown_chunks() -> list[str]:
#     """
#     Convert all PDFs to Markdown, then chunk the Markdown files.
#     """

#     markdown_files = convert_all_pdfs()

#     all_chunks = []

#     for markdown_path in markdown_files:

#         chunks = extract_paragraphs(markdown_path)

#         all_chunks.extend(chunks)

#         print(
#             f"{markdown_path.name}: "
#             f"{len(chunks)} chunks"
#         )

#     return all_chunks







from pathlib import Path
import re

import pymupdf
from langchain_core.documents import Document


# ---------------------------------------------------------
# Paths
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PDF_DIR = PROJECT_ROOT / "pdfs"
MARKDOWN_DIR = PROJECT_ROOT / "markdown"

MARKDOWN_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------
# Chunking configuration
# ---------------------------------------------------------

# Approximate word-based limits.
# These are intentionally smaller than generic RAG chunks
# because this document contains individual rules.

TARGET_WORDS = 250
MAX_WORDS = 400
OVERLAP_WORDS = 40


# ---------------------------------------------------------
# Regex patterns
# ---------------------------------------------------------

PAGE_MARKER = re.compile(
    r"<!--\s*page:\s*(\d+)\s*-->",
    re.IGNORECASE
)

MARKDOWN_HEADING = re.compile(
    r"^(#{1,6})\s+(.+?)\s*$"
)

LAW_HEADING = re.compile(
    r"^\s*LAW\s+(\d{1,2})"
    r"\s*[:\-–—.]?\s*(.*?)\s*$",
    re.IGNORECASE
)

# Detect headings such as:
# THE FIELD OF PLAY
# DIMENSIONS
# PROCEDURE
# OFFENCES AND SANCTIONS

def is_uppercase_heading(line: str) -> bool:
    line = line.strip()

    if not line:
        return False

    if len(line) > 100:
        return False

    words = line.split()

    if len(words) > 12:
        return False

    # Avoid treating numbered paragraphs as headings.
    if re.match(r"^\d+[\.)]", line):
        return False

    letters = [c for c in line if c.isalpha()]

    if not letters:
        return False

    uppercase_ratio = sum(
        c.isupper() for c in letters
    ) / len(letters)

    return uppercase_ratio >= 0.85


# ---------------------------------------------------------
# PDF -> Markdown
# ---------------------------------------------------------

def convert_pdf_to_markdown(pdf_path: Path) -> Path:
    """
    Convert one PDF into a Markdown file.

    Each PDF page receives a marker so that the chunker
    can preserve page metadata.
    """

    markdown_path = MARKDOWN_DIR / (
        pdf_path.stem + ".md"
    )

    markdown_pages = []

    with pymupdf.open(pdf_path) as pdf:

        for page_number, page in enumerate(pdf, start=1):

            page_text = page.get_text("text")

            # Normalize line endings.
            page_text = page_text.replace("\r\n", "\n")
            page_text = page_text.replace("\r", "\n")

            # Remove excessive blank lines.
            page_text = re.sub(
                r"\n{3,}",
                "\n\n",
                page_text
            )

            page_text = page_text.strip()

            markdown_pages.append(
                f"<!-- page: {page_number} -->\n\n"
                f"{page_text}\n"
            )

    markdown_path.write_text(
        "\n\n".join(markdown_pages),
        encoding="utf-8"
    )

    print(
        f"Converted: {pdf_path.name} -> "
        f"{markdown_path.name}"
    )

    return markdown_path


def convert_all_pdfs() -> list[Path]:
    """
    Convert every PDF in the pdfs directory.
    """

    if not PDF_DIR.exists():
        raise FileNotFoundError(
            f"PDF directory not found: {PDF_DIR}"
        )

    pdf_files = list(PDF_DIR.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found in {PDF_DIR}"
        )

    markdown_files = []

    for pdf_path in pdf_files:
        markdown_path = convert_pdf_to_markdown(
            pdf_path
        )

        markdown_files.append(markdown_path)

    return markdown_files


# ---------------------------------------------------------
# Markdown structure parsing
# ---------------------------------------------------------

def parse_markdown_sections(
    markdown_path: Path
) -> list[dict]:
    """
    Parse Markdown into structural sections.

    Tracks:
    - Law number
    - Heading hierarchy
    - PDF page number
    - Section text
    """

    text = markdown_path.read_text(
        encoding="utf-8"
    )

    lines = text.splitlines()

    sections = []

    current_law_number = None
    current_law_title = None

    heading_stack = []
    current_page = 1

    current_lines = []

    def save_section():

        nonlocal current_lines

        content = "\n".join(
            current_lines
        ).strip()

        if content:

            sections.append({
                "law_number": current_law_number,
                "law_title": current_law_title,
                "headings": heading_stack.copy(),
                "page": current_page,
                "text": content
            })

        current_lines = []

    for line in lines:

        # Track PDF page number.
        page_match = PAGE_MARKER.match(line)

        if page_match:

            save_section()

            current_page = int(
                page_match.group(1)
            )

            continue

        stripped = line.strip()

        if not stripped:
            current_lines.append("")
            continue

        # Detect Law heading.
        law_match = LAW_HEADING.match(
            stripped
        )

        if law_match:

            save_section()

            current_law_number = (
                law_match.group(1)
            )

            current_law_title = (
                law_match.group(2).strip()
            )

            heading_stack = [
                f"Law {current_law_number}: "
                f"{current_law_title}"
            ]

            current_lines.append(stripped)

            continue

        # Detect explicit Markdown headings.
        heading_match = MARKDOWN_HEADING.match(
            stripped
        )

        if heading_match:

            save_section()

            heading_level = len(
                heading_match.group(1)
            )

            heading_text = (
                heading_match.group(2).strip()
            )

            heading_stack = (
                heading_stack[:heading_level - 1]
            )

            heading_stack.append(
                heading_text
            )

            current_lines.append(stripped)

            continue

        # Detect headings extracted from PDF
        # that were originally uppercase.
        if is_uppercase_heading(stripped):

            save_section()

            heading_stack = (
                heading_stack[:2]
            )

            heading_stack.append(
                stripped.title()
            )

            current_lines.append(
                f"### {stripped.title()}"
            )

            continue

        current_lines.append(line)

    save_section()

    return sections


# ---------------------------------------------------------
# Text splitting helpers
# ---------------------------------------------------------

def count_words(text: str) -> int:
    return len(text.split())


def split_long_text(
    text: str,
    max_words: int = MAX_WORDS,
    overlap_words: int = OVERLAP_WORDS
) -> list[str]:
    """
    Split oversized text while preserving sentence
    boundaries where possible.
    """

    if count_words(text) <= max_words:
        return [text.strip()]

    sentences = re.split(
        r"(?<=[.!?])\s+(?=[A-Z0-9])",
        text
    )

    chunks = []
    current_sentences = []
    current_word_count = 0

    for sentence in sentences:

        sentence = sentence.strip()

        if not sentence:
            continue

        sentence_words = count_words(
            sentence
        )

        if (
            current_word_count + sentence_words
            > max_words
            and current_sentences
        ):

            chunks.append(
                " ".join(current_sentences)
            )

            # Keep a small overlap from the previous
            # chunk to preserve local context.
            overlap = []
            overlap_count = 0

            for previous_sentence in reversed(
                current_sentences
            ):

                words = count_words(
                    previous_sentence
                )

                if (
                    overlap_count + words
                    > overlap_words
                ):
                    break

                overlap.insert(
                    0,
                    previous_sentence
                )

                overlap_count += words

            current_sentences = overlap
            current_word_count = overlap_count

        current_sentences.append(
            sentence
        )

        current_word_count += (
            sentence_words
        )

    if current_sentences:

        chunks.append(
            " ".join(current_sentences)
        )

    return chunks


def create_chunks_from_section(
    section: dict,
    source_name: str
) -> list[Document]:
    """
    Convert a structural section into smaller
    retrieval chunks.
    """

    text = section["text"].strip()

    if not text:
        return []

    # Preserve paragraph boundaries.
    paragraphs = re.split(
        r"\n\s*\n",
        text
    )

    chunks = []

    current_paragraphs = []
    current_word_count = 0

    for paragraph in paragraphs:

        paragraph = paragraph.strip()

        if not paragraph:
            continue

        paragraph_word_count = count_words(
            paragraph
        )

        # Split a single oversized paragraph.
        if paragraph_word_count > MAX_WORDS:

            if current_paragraphs:

                chunks.append(
                    "\n\n".join(
                        current_paragraphs
                    )
                )

                current_paragraphs = []
                current_word_count = 0

            chunks.extend(
                split_long_text(paragraph)
            )

            continue

        # Pack paragraphs together until target size.
        if (
            current_word_count
            + paragraph_word_count
            > TARGET_WORDS
            and current_paragraphs
        ):

            chunks.append(
                "\n\n".join(
                    current_paragraphs
                )
            )

            current_paragraphs = []
            current_word_count = 0

        current_paragraphs.append(
            paragraph
        )

        current_word_count += (
            paragraph_word_count
        )

    if current_paragraphs:

        chunks.append(
            "\n\n".join(
                current_paragraphs
            )
        )

    documents = []

    for chunk_index, chunk_text in enumerate(
        chunks
    ):

        headings = section["headings"]

        documents.append(
            Document(
                page_content=chunk_text,
                metadata={
                    "source": source_name,
                    "law_number": (
                        section["law_number"]
                    ),
                    "law_title": (
                        section["law_title"]
                    ),
                    "section": (
                        headings[-1]
                        if headings
                        else None
                    ),
                    "heading_path": " > ".join(
                        headings
                    ),
                    "pdf_page": section["page"],
                    "chunk_index": chunk_index,
                    "chunk_type": "rule"
                }
            )
        )

    return documents


# ---------------------------------------------------------
# Markdown -> chunks
# ---------------------------------------------------------

def extract_paragraphs(
    markdown_path: Path
) -> list[Document]:
    """
    Extract structure-aware chunks from one Markdown file.
    """

    sections = parse_markdown_sections(
        markdown_path
    )

    documents = []

    for section in sections:

        section_documents = (
            create_chunks_from_section(
                section=section,
                source_name=markdown_path.name
            )
        )

        documents.extend(
            section_documents
        )

    print(
        f"{markdown_path.name}: "
        f"{len(documents)} chunks"
    )

    return documents


def extract_all_markdown_chunks() -> list[Document]:
    """
    Convert PDFs to Markdown if needed, then chunk
    all Markdown files.
    """

    if not list(MARKDOWN_DIR.glob("*.md")):
        convert_all_pdfs()

    markdown_files = list(
        MARKDOWN_DIR.glob("*.md")
    )

    if not markdown_files:
        raise FileNotFoundError(
            "No Markdown files found."
        )

    all_documents = []

    for markdown_path in markdown_files:

        documents = extract_paragraphs(
            markdown_path
        )

        all_documents.extend(
            documents
        )

    return all_documents


# ---------------------------------------------------------
# Run directly for testing
# ---------------------------------------------------------

if __name__ == "__main__":

    convert_all_pdfs()

    documents = extract_all_markdown_chunks()

    print(
        f"\nTotal chunks created: "
        f"{len(documents)}"
    )

    if documents:

        print("\nExample chunk:")
        print(
            documents[0].page_content[:1000]
        )

        print("\nExample metadata:")
        print(
            documents[0].metadata
        )
