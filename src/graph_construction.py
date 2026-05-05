import networkx as nx
import csv
import pickle
from pathlib import Path
from typing import List, Dict


def build_graph_from_triples(triples_csv: str):
    g = nx.MultiDiGraph()
    p = Path(triples_csv)
    if not p.exists():
        raise FileNotFoundError(triples_csv)

    with p.open(encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            s = row['s']
            p_rel = row['p']
            o = row['o']
            # add nodes
            if not g.has_node(s):
                g.add_node(s, type='entity')
            if not g.has_node(o):
                g.add_node(o, type='entity')
            # add edge
            g.add_edge(s, o, key=p_rel, relation=p_rel,
                       source=row.get('doc_id'))

    return g


def save_graph(g, out_path: str):
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, 'wb') as f:
        pickle.dump(g, f)


def load_graph(path: str):
    with open(path, 'rb') as f:
        return pickle.load(f)


if __name__ == '__main__':
    triples_csv = Path(__file__).parents[1] / 'data' / 'triples.csv'
    g = build_graph_from_triples(str(triples_csv))
    save_graph(g, 'data/graph.gpickle')
    print(f"Graph nodes: {g.number_of_nodes()}, edges: {g.number_of_edges()}")
