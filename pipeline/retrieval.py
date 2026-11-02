from sentence_transformers import SentenceTransformer
import numpy as np
import re
import chromadb
from pipeline.wiki_search import get_show_content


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
    episodes = get_show_content(show)
    if not episodes:
        return False

    records = build_chunk_records(episodes)
    embeddings = model.encode([record["text"] for record in records])
    store_chunks(records, embeddings)
    return True


def search_show(show, question, k=3):
    show = show.strip().lower()

    if not show_exists(show) and not ingest_show(show):
        return []

    question_vector = model.encode(question).tolist()
    results = collection.query(
        query_embeddings=[question_vector],
        n_results=k,
        where={"show": show},
    )

    return [
        {**metadata, "text": text, "distance": distance}
        for text, metadata, distance in zip(
            results["documents"][0], results["metadatas"][0], results["distances"][0]
        )
    ]
