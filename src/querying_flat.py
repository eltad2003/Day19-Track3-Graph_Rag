from typing import Dict, Any
import time


def answer_query_flat(query: str, flat_index, llm=None, k: int = 3):
    t0 = time.time()
    # retrieve
    retrieved = []

    if hasattr(flat_index, 'query'):
        # ChromaDB collection interface
        try:
            result = flat_index.query(query_texts=[query], n_results=k)
            # ChromaDB returns: {'documents': [[doc1, doc2, ...]], 'ids': [[id1, id2, ...]], ...}
            if result and 'documents' in result and len(result['documents']) > 0:
                # First (and only) query's results
                docs_list = result['documents'][0]
                ids_list = result['ids'][0] if 'ids' in result else [
                    f"doc_{i}" for i in range(len(docs_list))]
                for i, (doc_id, text) in enumerate(zip(ids_list, docs_list)):
                    retrieved.append({'id': doc_id, 'text': text})
        except Exception as e:
            print(f"Warning: ChromaDB query failed: {e}")
            # Fallback to empty retrieval
            retrieved = []

    elif hasattr(flat_index, 'retrieve'):
        # SimpleFlatIndex interface
        retrieved = flat_index.retrieve(query, k=k)

    else:
        retrieved = []

    context = "\n".join([d.get('text', '') for d in retrieved])

    if llm:
        resp = llm(f"Context: {context}\nQuestion: {query}")
        answer = resp
        tokens = 0
    else:
        # naive answer: return first doc text
        answer = retrieved[0]['text'] if retrieved else "Không tìm thấy tài liệu liên quan"
        tokens = 0

    return {"answer": answer, "evidence": retrieved, "time_s": time.time() - t0, "tokens": tokens}
