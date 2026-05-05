import pytest
from src import indexing, graph_construction, flat_index, querying_graph, querying_flat


def test_smoke_pipeline(tmp_path):
    data_csv = 'data/tech_company_corpus.csv'
    # index
    triples = indexing.index_corpus_csv(
        data_csv, str(tmp_path / 'triples.csv'))
    assert len(triples) > 0
    # graph
    g = graph_construction.build_graph_from_triples(
        str(tmp_path / 'triples.csv'))
    assert g.number_of_nodes() >= 1
    # flat index
    flat = flat_index.build_flat_index_from_csv(data_csv)
    # query
    q = 'Who founded OpenAI?'
    g_res = querying_graph.answer_query_graph(q, g)
    f_res = querying_flat.answer_query_flat(q, flat)
    assert 'answer' in g_res
    assert 'answer' in f_res
