from pipeline.retrieval import search_show
import ollama
import re

SYSTEM_PROMPT = """You answer questions about TV shows using ONLY the episode summaries given by the user.                                        
Rules:                                                                                                                                            
- Only state facts that are written in the summaries. Do not use outside knowledge.                                                               
- Do not guess who did something. If the summaries don't clearly say who did it, say so.                                                          
- Cite each episode you used once, like (Season 1, Episode 10).                                                                                   
- If the summaries don't contain the answer, reply exactly: "I don't know."                                                                       
"""
MODEL = "llama3.2"

def build_prompt(query, results):
    episodes = {}
    for res in results:
        key = (res['season'], res['episode'])
        if key not in episodes:
            episodes[key] = []
        for sentence in re.split(r'(?<=[.!?])\s+', res['text']):
            if sentence not in episodes[key]:
                episodes[key].append(sentence)
    context = ""
    for (season, episode), sentences in episodes.items():
        context += f"[Season {season}, Episode {episode}]\n"
        context += " ".join(sentences) + "\n\n"

    return f"Episode summaries:\n\n{context}Question: {query}"

def get_sources(chunks):
    sources = []
    for chunk in chunks:
        source = {"season": chunk["season"], "episode": chunk["episode"]}
        if source not in sources:
            sources.append(source)
    return sources

def generate_answer(prompt):
    response = ollama.chat(model=MODEL, messages=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt},],options={"temperature": 0})

    return response["message"]["content"]

def ask(show, query):
    chunks = search_show(show, query)
    if not chunks:
        return {
            "answer": "Nothing found. Make sure you entered the correct name of the show.",
            "sources": [],
        }

    prompt = build_prompt(query, chunks)
    answer = generate_answer(prompt)
    if answer.lower().startswith("i don't know"):
        return {"answer": answer, "sources": []}

    return {"answer": answer, "sources": get_sources(chunks)}

if __name__ == "__main__":
    question = "Who destroyed the moon?"
    result = ask("the umbrella academy", question)
    print(result["answer"])
    print("Sources:", result["sources"])