import os
from pathlib import Path
from typing import List
import sys
from langchain_community.document_loaders import PyPDFLoader, TextLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_community.embeddings import HuggingFaceBgeEmbeddings
from langchain_qdrant import Qdrant as QdrantVectorStore
from qdrant_client import QdrantClient

from ..config import settings
from ...logger import setup_logger

log = setup_logger(__name__)

# --- Configuration ---

# Use the same embedding model as the Qdrant service
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

# Define the folder where your source documents are located
SOURCE_DATA_DIR = Path("data")


# --- Qdrant Setup (using configuration) ---

def get_qdrant_client_and_store(collection_name: str) -> QdrantVectorStore:
    """Initializes the Qdrant client and LangChain VectorStore object."""
    try:
        qdrant_client = QdrantClient(
            url=settings.vector_db.url.get_secret_value(),
            api_key=settings.vector_db.api_key.get_secret_value(),
        )
        embeddings = HuggingFaceBgeEmbeddings(model_name=EMBEDDING_MODEL)

        vector_store = QdrantVectorStore(
            client=qdrant_client,
            collection_name=collection_name,
            embeddings=embeddings,
        )
        return vector_store
    except Exception as e:
        log.error(f"Failed to initialize Qdrant client for ingestion: {e}")
        raise


# --- Ingestion Pipeline Functions ---

def load_documents(data_path: Path) -> List[Document]:
    """Loads documents from a specified directory using appropriate loaders."""
    log.info(f"Loading documents from directory: {data_path.resolve()}")

    # Use DirectoryLoader for simple loading of common file types (PDF, TXT)
    # You might need to install 'unstructured' or 'pypdf' for this to work
    loader = DirectoryLoader(
        str(data_path),
        glob="**/*.pdf",
        loader_cls=PyPDFLoader,  # Use PyPDFLoader for PDF files
        recursive=True
    )
    # For a mix of types, you would typically use a separate loader for each type

    docs = loader.load()
    log.info(f"Loaded {len(docs)} raw documents.")
    return docs


def split_documents(documents: List[Document]) -> List[Document]:
    """Splits large documents into smaller, semantic chunks."""
    log.info("Splitting documents into chunks...")

    # Use the RecursiveCharacterTextSplitter for robust, semantic splitting
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
        is_separator_regex=False,
    )
    chunks = text_splitter.split_documents(documents)
    log.info(f"Created {len(chunks)} chunks for embedding.")
    return chunks


def ingest_data_to_qdrant(documents: List[Document], collection_name: str):
    """Embeds documents and uploads them to the specified Qdrant collection."""

    # 1. Get the initialized Qdrant Vector Store
    vector_store = get_qdrant_client_and_store(collection_name)

    log.info(f"Starting upload to Qdrant collection: {collection_name}...")

    # 2. Upload the documents
    # The .add_documents method handles embedding each chunk and storing it
    ids = vector_store.add_documents(documents)

    log.info(f"Successfully uploaded {len(ids)} vectors to Qdrant.")
    log.info("Data ingestion complete!")


# --- Main Execution Script ---

if __name__ == "__main__":
    # Ensure the data directory exists before trying to load
    if not SOURCE_DATA_DIR.exists():
        log.warning(f"Source data directory '{SOURCE_DATA_DIR.resolve()}' not found.")
        log.warning("Please create it and place your documents (e.g., policy.pdf) inside.")
        # Create the directory for convenience
        SOURCE_DATA_DIR.mkdir(exist_ok=True)
        sys.exit(1)  # Exit if no data is found

    try:
        # 1. Load the raw documents
        raw_documents = load_documents(SOURCE_DATA_DIR)

        # 2. Split into chunks
        chunks = split_documents(raw_documents)

        # 3. Ingest into Qdrant
        ingest_data_to_qdrant(chunks, settings.vector_db.collection_name)

    except Exception as e:
        log.error(f"An error occurred during the main ingestion process: {e}")
