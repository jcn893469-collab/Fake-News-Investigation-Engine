import logging
import chromadb
from sklearn.feature_extraction.text import HashingVectorizer
from config import CHROMA_DB_PATH, CHUNK_SIZE, CHUNK_OVERLAP, RETRIEVAL_K

logger = logging.getLogger(__name__)


class HashingEmbeddingFunction:
    """
    A dependency-light embedding function for Chroma.

    Chroma's bundled `DefaultEmbeddingFunction` downloads an ONNX MiniLM
    model from S3 on first use, which fails outright in offline/restricted
    network environments and adds a slow first-request cold start. A
    scikit-learn `HashingVectorizer` needs no download, no training, and no
    torch -- it trades a bit of semantic nuance for reliability, which is
    the right call for a bundled "evidence similarity" feature rather than
    a production search engine. Swap in a hosted embedding API here if you
    need higher-quality retrieval.
    """

    def __init__(self, n_features: int = 512):
        self._vectorizer = HashingVectorizer(
            n_features=n_features, alternate_sign=False, norm='l2', stop_words='english'
        )

    def __call__(self, input):
        return self._vectorizer.transform(input).toarray().tolist()

    def name(self):
        return "hashing-vectorizer-512"


def _split_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP):
    """Simple sliding-window chunker (avoids pulling in all of LangChain for one function)."""
    text = text.strip()
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    step = max(chunk_size - overlap, 1)
    for start in range(0, len(text), step):
        chunk = text[start:start + chunk_size].strip()
        if chunk:
            chunks.append(chunk)
        if start + chunk_size >= len(text):
            break
    return chunks


class RAGService:
    def __init__(self):
        # PersistentClient is the modern chromadb API; the old
        # `chromadb.Client(Settings(chroma_db_impl="duckdb+parquet", ...))`
        # path was removed in chromadb >= 0.4.16 and raises at runtime.
        self.client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        self.embedding_fn = HashingEmbeddingFunction()

        self.collection = self.client.get_or_create_collection(
            name="evidence",
            embedding_function=self.embedding_fn,
        )

    def add_evidence(self, content: str, source: str, doc_id: str):
        """Chunk and add evidence to the vector store."""
        chunks = _split_text(content)
        if not chunks:
            return 0

        try:
            self.collection.add(
                ids=[f"{doc_id}_{i}" for i in range(len(chunks))],
                documents=chunks,
                metadatas=[{"source": source, "chunk": i} for i in range(len(chunks))],
            )
        except Exception:
            logger.exception("Failed to add evidence to vector store for doc_id=%s", doc_id)
            return 0
        return len(chunks)

    def retrieve_evidence(self, query: str, k: int = RETRIEVAL_K):
        """Retrieve relevant evidence using semantic search."""
        if not query or not query.strip():
            return {"documents": [], "sources": [], "distances": []}

        try:
            count = self.collection.count()
            if count == 0:
                return {"documents": [], "sources": [], "distances": []}

            results = self.collection.query(
                query_texts=[query[:2000]],  # avoid embedding runaway-length input
                n_results=min(k, count),
            )
        except Exception:
            logger.exception("Semantic search failed")
            return {"documents": [], "sources": [], "distances": []}

        documents = results.get('documents', [[]])[0] if results.get('documents') else []
        metadatas = results.get('metadatas', [[]])[0] if results.get('metadatas') else []
        distances = results.get('distances', [[]])[0] if results.get('distances') else []

        return {
            "documents": documents,
            "sources": [m.get('source', 'unknown') for m in metadatas],
            "distances": distances,
        }

    def semantic_search(self, query: str):
        return self.retrieve_evidence(query, k=RETRIEVAL_K)
