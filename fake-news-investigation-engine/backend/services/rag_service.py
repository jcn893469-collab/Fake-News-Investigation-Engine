import chromadb
from chromadb.config import Settings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from config import CHROMA_DB_PATH, CHUNK_SIZE, CHUNK_OVERLAP, RETRIEVAL_K

class RAGService:
    def __init__(self):
        # Initialize Chroma client
        settings = Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=CHROMA_DB_PATH,
            anonymized_telemetry=False
        )
        self.client = chromadb.Client(settings)
        self.collection = self.client.get_or_create_collection("evidence")
        
        # Initialize embeddings
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        # Text splitter
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP
        )
    
    def add_evidence(self, content: str, source: str, doc_id: str):
        """Add evidence to RAG database"""
        chunks = self.splitter.split_text(content)
        
        for i, chunk in enumerate(chunks):
            embedding = self.embeddings.embed_query(chunk)
            self.collection.add(
                ids=[f"{doc_id}_{i}"],
                embeddings=[embedding],
                documents=[chunk],
                metadatas=[{"source": source, "chunk": i}]
            )
    
    def retrieve_evidence(self, query: str, k: int = RETRIEVAL_K):
        """Retrieve relevant evidence using semantic search"""
        query_embedding = self.embeddings.embed_query(query)
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k
        )
        
        return {
            "documents": results['documents'][0] if results['documents'] else [],
            "sources": [m['source'] for m in results['metadatas'][0]] if results['metadatas'] else [],
            "distances": results['distances'][0] if results['distances'] else []
        }
    
    def semantic_search(self, query: str):
        """Perform semantic search"""
        return self.retrieve_evidence(query, k=RETRIEVAL_K)
