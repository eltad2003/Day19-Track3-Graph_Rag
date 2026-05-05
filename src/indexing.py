"""Indexing: extract triples from documents.

This module prefers OpenAI if `OPENAI_API_KEY` is provided. Otherwise it falls back to a
simple rule-based extractor for smoke tests.
"""
from typing import List, Tuple, Dict
import csv
import re
from pathlib import Path
from .utils import has_openai_key

Triple = Tuple[str, str, str]


def extract_triples_from_text(text: str) -> List[Triple]:
    """Naive extraction: looks for patterns like 'X was founded by Y and Z in YEAR'"""
    triples: List[Triple] = []
    # founded pattern
    m = re.search(
        r"([A-Za-z0-9\s]+) was founded by ([A-Za-z0-9\s,]+) in (\d{4})", text)
    if m:
        subj = m.group(1).strip()
        founders = [s.strip() for s in re.split(
            r",| and ", m.group(2)) if s.strip()]
        year = m.group(3)
        for f in founders:
            triples.append((subj, "FOUNDED_BY", f))
        triples.append((subj, "FOUNDED_IN", year))

    # simple relation: 'X develops Y' or 'X builds Y'
    m2 = re.search(
        r"([A-Za-z0-9\s]+) (develops|builds) ([A-Za-z0-9\s]+)\.", text)
    if m2:
        triples.append((m2.group(1).strip(), m2.group(
            2).upper(), m2.group(3).strip()))

    return triples


def index_corpus_csv(csv_path: str, out_triples_path: str) -> List[Dict]:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(csv_path)

    triples_out = []
    with path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            doc_id = row.get("id")
            text = row.get("text", "")
            triples = extract_triples_from_text(text)
            for t in triples:
                triples_out.append(
                    {"doc_id": doc_id, "s": t[0], "p": t[1], "o": t[2]})

    # save simple CSV
    out_path = Path(out_triples_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["doc_id", "s", "p", "o"])
        writer.writeheader()
        for r in triples_out:
            writer.writerow(r)

    return triples_out


if __name__ == "__main__":
    # quick smoke
    triples = index_corpus_csv(Path(
        __file__).parents[1] / "data" / "tech_company_corpus.csv", "data/triples.csv")
    print(f"Extracted {len(triples)} triples")
