"""Ingestion + retrieval layer.

Parses uploaded research files, chunks them, embeds them with a local
sentence-transformers model (no extra API key needed), and stores them in a
local on-disk Qdrant instance (no separate Qdrant server required to run
this locally). `search_research` is exposed as a plain function so it can
be handed straight to the deep agent as a tool.
"""

import csv
import os

from docx import Document as DocxDocument
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

QDRANT_PATH = os.getenv("QDRANT_PATH", "./qdrant_data")
COLLECTION = os.getenv("QDRANT_COLLECTION", "discoveryos")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
EMBEDDING_DIM = 384  # matches all-MiniLM-L6-v2

_embeddings = None
_client = None
_vectorstore = None


def get_embeddings() -> HuggingFaceEmbeddings:
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    return _embeddings


def get_client() -> QdrantClient:
    global _client
    if _client is None:
        _client = QdrantClient(path=QDRANT_PATH)
    return _client


def get_vectorstore() -> QdrantVectorStore:
    global _vectorstore
    if _vectorstore is None:
        client = get_client()
        if not client.collection_exists(COLLECTION):
            client.create_collection(
                COLLECTION, vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE)
            )
        _vectorstore = QdrantVectorStore(client=client, collection_name=COLLECTION, embedding=get_embeddings())
    return _vectorstore


def extract_text(filepath: str, filename: str) -> str:
    ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""

    if ext == "pdf":
        reader = PdfReader(filepath)
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if ext == "docx":
        doc = DocxDocument(filepath)
        return "\n".join(p.text for p in doc.paragraphs)

    if ext == "csv":
        rows = []
        with open(filepath, newline="", encoding="utf-8", errors="ignore") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(" | ".join(f"{k}: {v}" for k, v in row.items() if v))
        return "\n".join(rows)

    # .txt, transcripts, support ticket exports, anything plain-text
    with open(filepath, encoding="utf-8", errors="ignore") as f:
        return f.read()


def ingest_file(filepath: str, filename: str, segment: str) -> int:
    """Parses, chunks, embeds, and stores one uploaded file. Returns the
    number of chunks stored."""
    text = extract_text(filepath, filename)
    if not text.strip():
        return 0

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = splitter.split_text(text)
    if not chunks:
        return 0

    vs = get_vectorstore()
    metadatas = [{"filename": filename, "segment": segment} for _ in chunks]
    vs.add_texts(chunks, metadatas=metadatas)
    return len(chunks)


def search_research(query: str, k: int = 6) -> str:
    """Semantically search the ingested customer research (interview
    transcripts, survey responses, support conversations) for passages
    relevant to the query. Use this repeatedly with different queries
    (e.g. by pain point, by segment, by feature area) to gather enough
    evidence before writing the final report."""
    vs = get_vectorstore()
    docs = vs.similarity_search(query, k=k)
    if not docs:
        return "No matching research found for this query."

    lines = []
    for i, d in enumerate(docs):
        segment = d.metadata.get("segment", "unknown")
        source = d.metadata.get("filename", "unknown source")
        lines.append(f"[{i + 1}] (segment: {segment}, source: {source})\n{d.page_content}")
    return "\n\n".join(lines)


def reset_collection() -> None:
    """Wipes all ingested research (used by the 'Start Over' button)."""
    global _vectorstore
    client = get_client()
    if client.collection_exists(COLLECTION):
        client.delete_collection(COLLECTION)
    _vectorstore = None
