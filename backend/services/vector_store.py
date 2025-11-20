from qdrant_client import QdrantClient
from langchain_qdrant import Qdrant as QdrantVectorStore
from langchain_core.documents import Document
from langchain_community.embeddings import HuggingFaceBgeEmbeddings  # Example embedder
from typing import List
from ..config import settings
from ...logger import setup_logger
log = setup_logger(__name__)


class QdrantService:
    def __init__(self):
        try:
            self.client = QdrantClient(
                url=settings.vector_db.url.get_secret_value(),
                api_key=settings.vector_db.api_key.get_secret_value(),
            )

            # Use a standard, high-performance embedding model
            self.embeddings = HuggingFaceBgeEmbeddings(model_name="BAAI/bge-small-en-v1.5")

            # Initialize the LangChain Qdrant Vector Store wrapper
            self.vector_store = QdrantVectorStore(
                client=self.client,
                collection_name=settings.vector_db.collection_name,
                embeddings=self.embeddings,
            )
            log.info("QdrantService initialized successfully.")

        except Exception as e:
            log.error(f"Failed to initialize QdrantService: {e}")
            raise

    def retrieve_documents(self, query: str, k: int = 5) -> List[Document]:
        """
        Performs a similarity search against the configured Qdrant collection.

        Args:
            query: The user's question or search query.
            k: The number of documents to retrieve.

        Returns:
            A list of langchain_core.documents.Document objects.
        """
        log.info(f"Retrieving {k} documents for query: '{query[:50]}...'")

        try:
            # The LangChain VectorStore interface handles embedding the query and searching
            docs = self.vector_store.similarity_search(query, k=k)
            log.info(f"Successfully retrieved {len(docs)} documents.")
            return docs

        except Exception as e:
            log.error(f"Qdrant retrieval failed: {e}")
            return [Document(page_content=f"Retrieval Error: Could not connect to Qdrant. {e}")]


# Create a singleton instance of the service
qdrant_service = QdrantService()
