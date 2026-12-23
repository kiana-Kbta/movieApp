from sentence_transformers import SentenceTransformer
import numpy as np
import re
import chromadb
from pipeline.wiki_search import search_season_pages, get_page_content
from pipeline.page_finder import find_missing_episodes
from rank_bm25 import BM25Okapi

# One BM25 index per show, built the first time that show is searched.
bm25_cache = {}

model = SentenceTransformer("all-MiniLM-L6-v2")
tokenizer = model.tokenizer
client = chromadb.PersistentClient(path="chroma_data")
collection = client.get_or_create_collection("episodes")

#not used by the code
def split_by_tokens(text, max_tokens_per_chunk):
    tokens = tokenizer.encode(text, add_special_tokens=False)
    chunks = []
    current_chunk_tokens = []
    current_token_count = 0
    for token in tokens:
        current_chunk_tokens.append(token)
        current_token_count += 1
        if current_token_count >= max_tokens_per_chunk:
            chunks.append(tokenizer.decode(current_chunk_tokens))
            current_chunk_tokens = []
            current_token_count = 0
    if current_chunk_tokens: # Add any remaining part
        chunks.append(tokenizer.decode(current_chunk_tokens))
    return chunks


def split_by_sentences(text, size=3, overlap=1):
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    step = size - overlap
    chunks = []

    for start in range(0, max(len(sentences) - overlap, 1), step):
        chunks.append(" ".join(sentences[start:start + size]))
    return chunks


def build_chunk_records(episodes_array, size=3, overlap=1):
    chunk_records = []
    for episode in episodes_array:
        for chunk in split_by_sentences(episode["summary"], size, overlap):
            chunk_records.append({
                "show": episode["show"],
                "season": episode["season"],
                "episode": episode["episode"],
                "text": chunk,
            })
    return chunk_records

def cosine_similarity(a, b):
    similarity=np.dot(a, b)/(np.linalg.norm(a)*np.linalg.norm(b))
    return similarity

def show_exists(show):
    found = collection.get(where={"show": show}, limit=1)
    return len(found["ids"]) > 0

def store_chunks(records, embeddings):
    collection.upsert(
        ids=[f"{record['show']}-{i}" for i, record in enumerate(records)],
        embeddings=embeddings.tolist(),
        documents=[record["text"] for record in records],
        metadatas=[
            {"show": record["show"], "season": record["season"], "episode": record["episode"]}
            for record in records
        ],
    )


def ingest_show(show):
    pages = search_season_pages(show)
    episodes = get_page_content(pages, show)
    episodes += find_missing_episodes(show, pages, episodes)
    if not episodes:
        return False

    records = build_chunk_records(episodes)
    embeddings = model.encode([record["text"] for record in records])
    store_chunks(records, embeddings)
    return True

#functions related to bm_25
def tokenize(text):
    return re.findall(r"\w+", text.lower())

def get_bm25(show):
    if show not in bm25_cache:
        data = collection.get(where={"show": show}, include=["documents", "metadatas"])
        bm25 = BM25Okapi([tokenize(doc) for doc in data["documents"]])
        bm25_cache[show] = (bm25, data)
    return bm25_cache[show]


def keyword_search(show, question, n):
    bm25, data = get_bm25(show)
    scores = bm25.get_scores(tokenize(question))
    best = np.argsort(scores)[::-1][:n]
    return [data["ids"][i] for i in best]

def reciprocal_rank_fusion(rankings, c=60):
    fused = {}
    for ranking in rankings:
        for rank, chunk_id in enumerate(ranking, start=1):
            fused[chunk_id] = fused.get(chunk_id, 0) + 1 / (c + rank)
    return sorted(fused, key=fused.get, reverse=True)

def search_show(show, question, k=3, candidates=10):
    show = show.strip().lower()

    if not show_exists(show) and not ingest_show(show):
        return []

    question_vector = model.encode(question).tolist()
    results = collection.query(
        query_embeddings=[question_vector],
        n_results=k,
        where={"show": show},
    )
    vector_ids = results["ids"][0]

    # BM25
    keyword_ids = keyword_search(show, question, candidates)

    # merge the two rankings and keep the top k
    top_ids = reciprocal_rank_fusion([vector_ids, keyword_ids])[:k]

    _, data = get_bm25(show)
    by_id = {
        chunk_id: (doc, meta)
        for chunk_id, doc, meta in zip(data["ids"], data["documents"], data["metadatas"])
    }
    return [{**by_id[i][1], "text": by_id[i][0]} for i in top_ids]

