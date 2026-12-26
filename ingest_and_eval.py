"""Load the ShopNova FAQ into ChromaDB and measure retrieval quality (hit@k, MRR).

Usage:
    python ingest_and_eval.py                 # Ollama nomic-embed-text (default stack)
    python ingest_and_eval.py --k 3 --reset

Requires: pip install chromadb ; ollama pull nomic-embed-text
"""
import argparse, json
import chromadb
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def build_collection(client, ef, faq, reset):
    if reset:
        try:
            client.delete_collection("faq")
        except Exception:
            pass
    col = client.get_or_create_collection("faq", embedding_function=ef,
                                          metadata={"hnsw:space": "cosine"})
    col.upsert(
        ids=[e["id"] for e in faq],
        # question + answer in the embedded text: tickets often match the answer wording
        documents=[f"Q: {e['question']}\nA: {e['answer']}" for e in faq],
        metadatas=[{"category": e["category"], "intents": ",".join(e["intents"]),
                    "escalate": e["escalate"]} for e in faq],
    )
    return col


def search_faq(col, query, k=3):
    """The tool the Résolution agent calls. Returns ids, distances and text to cite."""
    r = col.query(query_texts=[query], n_results=k)
    return [{"id": i, "distance": d, "text": t}
            for i, d, t in zip(r["ids"][0], r["distances"][0], r["documents"][0])]


def evaluate(col, evalset, k, threshold):
    hits, rr, n, oos_ok, n_oos = 0, 0.0, 0, 0, 0
    for item in evalset:
        res = search_faq(col, item["query"], k)
        if not item["expected_faq_ids"]:              # out-of-scope question
            n_oos += 1
            oos_ok += res[0]["distance"] > threshold     # nothing close enough -> escalate
            continue
        n += 1
        ranks = [i + 1 for i, r in enumerate(res) if r["id"] in item["expected_faq_ids"]]
        if ranks:
            hits += 1
            rr += 1 / ranks[0]
        else:
            print(f"MISS {item['qid']}: {item['query']!r} -> {[r['id'] for r in res]}")
    print(f"hit@{k} = {hits/n:.2f}   MRR = {rr/n:.2f}   (n={n})")
    print(f"out-of-scope rejected (top-1 distance > {threshold}) = {oos_ok}/{n_oos}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--threshold", type=float, default=0.45, help="cosine distance above which retrieval counts as empty")
    ap.add_argument("--reset", action="store_true")
    ap.add_argument("--db", default="./chroma_db")
    args = ap.parse_args()

    ef = OllamaEmbeddingFunction(url="http://localhost:11434", model_name="nomic-embed-text")
    client = chromadb.PersistentClient(path=args.db)
    col = build_collection(client, ef, load_jsonl("faq_shopnova.jsonl"), args.reset)
    evaluate(col, load_jsonl("faq_eval.jsonl"), args.k, args.threshold)
