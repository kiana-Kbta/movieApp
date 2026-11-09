from pipeline.retrieval import search_show
import ollama

def build_prompt(question, results):
    context = ""
    for result in results:
        context += f"[Season {result['season']}, Episode {result['episode']}]\n{result['text']}\n\n"

    instruction_prompt = f'''You are a helpful chatbot that answers questions about TV shows.                                                     
        Use only the following episode summaries to answer the question.                                                                                  
        Say which episode(s) your answer comes from.                                                                                                      
        If the summaries don't contain the answer, say "I don't know."                                                                                    

        {context}Question: {question}                                                                                                                     
        '''
    return instruction_prompt

def get_sources(chunks):
    sources = []
    for chunk in chunks:
        source = {"season": chunk["season"], "episode": chunk["episode"]}
        if source not in sources:
            sources.append(source)
    return sources

def generate_answer(prompt):
    response = ollama.chat(model="llama3.2", messages=[{"role": "user", "content": prompt}])

    return response["message"]["content"]

def ask(show, question):
    chunks = search_show(show, question)
    if not chunks:
        return {
            "answer": "Nothing found. Make sure you entered the correct name of the show.",
            "sources": [],
        }

    prompt = build_prompt(question, chunks)
    answer = generate_answer(prompt)
    return {"answer": answer, "sources": get_sources(chunks)}

if __name__ == "__main__":
    question = "What is Klaus's favorite color?"
    result = ask("the umbrella academy", question)
    print(result["answer"])
    print("Sources:", result["sources"])