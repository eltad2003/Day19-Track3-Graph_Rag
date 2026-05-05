"""Flat index using ChromaDB if available, otherwise a simple in-memory retriever."""
from typing import List, Dict, Optional
from pathlib import Path
import os

try:
    import chromadb
    CHROMA_AVAILABLE = True
except Exception:
    CHROMA_AVAILABLE = False

from .utils import has_openai_key


class SimpleFlatIndex:
    def __init__(self):
        self.docs = []

    def add(self, doc_id: str, text: str):
        self.docs.append({'id': doc_id, 'text': text})

    def retrieve(self, query: str, k: int = 3):
        # naive substring scoring
        scored = []
        for d in self.docs:
            score = 0
            if query.lower() in d['text'].lower():
                score += 10
            # count common tokens
            score += sum(1 for w in query.lower().split()
                         if w in d['text'].lower())
            scored.append((score, d))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [d for s, d in scored[:k]]


def build_flat_index_from_csv(csv_path: str) -> object:
    from csv import DictReader
    p = Path(csv_path)
    if not p.exists():
        raise FileNotFoundError(csv_path)

    if CHROMA_AVAILABLE:
        try:
            # ChromaDB 0.3.28+ API: PersistentClient
            persist_dir = Path("chromadb_persist")
            persist_dir.mkdir(parents=True, exist_ok=True)
            client = chromadb.PersistentClient(path=str(persist_dir))
        except Exception:
            # Fallback: EphemeralClient (in-memory)
            try:
                client = chromadb.EphemeralClient()
            except Exception:
                # Fallback: HttpClient (old API)
                client = chromadb.Client()

        # Get or create collection
        collection = client.get_or_create_collection(
            name="tech_corpus",
            metadata={"hnsw:space": "cosine"}
        )

        # Add documents
        with p.open(encoding='utf-8') as f:
            for row in DictReader(f):
                try:
                    collection.add(ids=[row['id']], documents=[row['text']])
                except Exception as e:
                    print(f"Warning: Failed to add doc {row['id']}: {e}")

        return collection
    else:
        idx = SimpleFlatIndex()
        with p.open(encoding='utf-8') as f:
            for row in DictReader(f):
                idx.add(row['id'], row['text'])
        return idx
