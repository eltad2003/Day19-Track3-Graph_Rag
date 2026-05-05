import argparse
import csv
import time
from pathlib import Path
import importlib

from src import indexing, graph_construction, flat_index, querying_graph, querying_flat


def build_all(data_csv):
    triples_out = indexing.index_corpus_csv(data_csv, 'data/triples.csv')
    g = graph_construction.build_graph_from_triples('data/triples.csv')
    graph_construction.save_graph(g, 'data/graph.gpickle')
    flat = flat_index.build_flat_index_from_csv(data_csv)
    return g, flat


def run(questions_csv, limit=None, out_csv='results.csv'):
    g, flat = build_all('data/tech_company_corpus.csv')

    results = []
    with open(questions_csv, encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if limit and i >= limit:
                break
            qid = row['question_id']
            q = row['question']
            print(f"Running question {qid}: {q}")
            g_res = querying_graph.answer_query_graph(q, g)
            f_res = querying_flat.answer_query_flat(q, flat)
            results.append({
                'question_id': qid,
                'question': q,
                'graph_answer': g_res['answer'],
                'flat_answer': f_res['answer'],
                'graph_time_s': g_res['time_s'],
                'flat_time_s': f_res['time_s'],
                'graph_tokens': g_res.get('tokens', 0),
                'flat_tokens': f_res.get('tokens', 0),
            })

    # write out
    outp = Path(out_csv)
    with outp.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        for r in results:
            writer.writerow(r)

    print(f"Wrote results to {outp}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--questions', required=False,
                        default='benchmarks/20_questions.csv')
    parser.add_argument('--limit', type=int, required=False)
    parser.add_argument('--out', default='results.csv')
    args = parser.parse_args()
    run(args.questions, limit=args.limit, out_csv=args.out)
