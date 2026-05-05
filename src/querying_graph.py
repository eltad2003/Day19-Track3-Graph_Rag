from typing import Dict, Any, List
import networkx as nx
from .utils import has_openai_key
import time


def simple_entity_match(query: str, graph: nx.Graph) -> List[str]:
    # match nodes whose name tokens appear in query
    q = query.lower()
    matches = [n for n in graph.nodes if n.lower() in q or any(
        tok in n.lower() for tok in q.split())]
    return matches


def gather_subgraph(graph: nx.Graph, seeds: List[str], depth: int = 2) -> nx.Graph:
    nodes = set()
    for s in seeds:
        nodes.add(s)
        for d in nx.single_source_shortest_path_length(graph, s, cutoff=depth):
            nodes.add(d)
    return graph.subgraph(nodes).copy()


def textualize_subgraph(g: nx.Graph) -> str:
    parts = []
    for u, v, data in g.edges(data=True):
        rel = data.get('relation', '')
        parts.append(f"{u} {rel} {v}.")
    return "\n".join(parts)


def answer_query_graph(query: str, graph: nx.Graph, llm=None) -> Dict[str, Any]:
    t0 = time.time()
    seeds = simple_entity_match(query, graph)
    sub = gather_subgraph(graph, seeds, depth=2)
    context = textualize_subgraph(sub)

    # if llm provided and key exists, call it; otherwise return assembled context
    if llm and has_openai_key():
        resp = llm(
            f"Use the following facts to answer: {context}\nQuestion: {query}")
        answer = resp
        tokens = 0
    else:
        answer = "\n".join([f"Found fact: {s}" for s in context.split(
            '\n')]) or "No supporting facts found."
        tokens = 0

    return {"answer": answer, "evidence": context, "time_s": time.time() - t0, "tokens": tokens}
