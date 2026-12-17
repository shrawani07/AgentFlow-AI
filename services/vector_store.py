"""In-memory ChromaDB index, one per research run."""
import uuid
import chromadb
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from utils.config import EMBED_MODEL, use_groq


class LocalEmbeddings:
    """On-device embeddings; the model downloads on first use."""

    def __init__(self) -> None:
        from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
        self.fn = DefaultEmbeddingFunction()

    def embed_documents(self, texts: list[str]) -> list:
        return self.fn(texts)

    def embed_query(self, text: str):
        return self.fn([text])[0]


class VectorStore:
    def __init__(self, embeddings=None) -> None:
        self.embeddings = embeddings or (
            LocalEmbeddings() if use_groq() else GoogleGenerativeAIEmbeddings(model=EMBED_MODEL))
        self.db = chromadb.EphemeralClient().create_collection(f"run-{uuid.uuid4().hex}")

    def add(self, pages: list[tuple[str, str]]) -> None:
        """Index (label, text) pages."""
        splitter = RecursiveCharacterTextSplitter(chunk_size=1200, chunk_overlap=150)
        chunks = [(label, c) for label, text in pages for c in splitter.split_text(text)]
        texts = [c for _, c in chunks]
        self.db.add(ids=[str(i) for i in range(len(chunks))], documents=texts,
                    embeddings=self.embeddings.embed_documents(texts),
                    metadatas=[{"label": label} for label, _ in chunks])

    def search(self, query: str, k: int = 4) -> list[dict]:
        res = self.db.query(query_embeddings=[self.embeddings.embed_query(query)], n_results=k)
        return [{"title": m["label"], "url": "", "content": d}
                for d, m in zip(res["documents"][0], res["metadatas"][0])]
