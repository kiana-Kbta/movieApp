import time

from pipeline.answer import ask
from pipeline.retrieval import search_show

# Each case:
#   expected: keywords; the answer passes if ANY of them appears in it.
#             Use ["i don't know"] for questions the summaries can't answer.
#   episode:  (season, episode) that contains the answer, used to check retrieval.
#             None for unanswerable questions.
TEST_CASES = [
    # --- The Umbrella Academy: stated directly in a summary ---
    {"show": "the umbrella academy", "question": "Who can talk to Ben's ghost?",
     "expected": ["klaus"], "episode": (1, 1)},
    {"show": "the umbrella academy", "question": "Who adopted the seven children?",
     "expected": ["reginald", "hargreeves"], "episode": (1, 1)},
    {"show": "the umbrella academy", "question": "What is the name of the mannequin that was Five's companion in the future?",
     "expected": ["dolores"], "episode": (1, 2)},
    {"show": "the umbrella academy", "question": "Who does Klaus fall in love with during the Vietnam War?",
     "expected": ["dave"], "episode": (1, 6)},
    {"show": "the umbrella academy", "question": "What is Leonard's real name?",
     "expected": ["harold"], "episode": (1, 7)},
    {"show": "the umbrella academy", "question": "Whose son does Vanya look after as a nanny in Dallas?",
     "expected": ["sissy", "carl"], "episode": (2, 1)},
    {"show": "the umbrella academy", "question": "Who is Lila's adoptive mother?",
     "expected": ["handler"], "episode": (2, 3)},
    {"show": "the umbrella academy", "question": "What name does Vanya take after coming out as a transgender man?",
     "expected": ["viktor"], "episode": (3, 2)},
    {"show": "the umbrella academy", "question": "Who spiked the siblings' saké with marigold?",
     "expected": ["ben"], "episode": (4, 2)},
    {"show": "the umbrella academy", "question": "Who destroys the moon?",
     "expected": ["vanya"], "episode": (1, 10)},
    {"show": "the umbrella academy", "question": "Who killed Detective Patch?",
     "expected": ["cha-cha", "cha cha"], "episode": (1, 4)},
    {"show": "the umbrella academy", "question": "Who is Lester Pocket really?",
     "expected": ["harlan"], "episode": (3, 3)},
    {"show": "the umbrella academy", "question": "Who kills Reginald with an axe?",
     "expected": ["allison"], "episode": (3, 10)},
    {"show": "the umbrella academy", "question": "What is the name of the team Reginald forms instead of the Umbrella Academy?",
     "expected": ["sparrow"], "episode": (3, 1)},

    # --- Chernobyl ---
    {"show": "chernobyl", "question": "Which reactor exploded?",
     "expected": ["4"], "episode": (1, 1)},
    {"show": "chernobyl", "question": "Which emergency button triggered the explosion?",
     "expected": ["az-5", "az5"], "episode": (1, 3)},
    {"show": "chernobyl", "question": "Which scientist hangs himself two years after the disaster?",
     "expected": ["legasov"], "episode": (1, 1)},

    # --- Unanswerable: the summaries don't say ---
    {"show": "the umbrella academy", "question": "What is Klaus's favorite color?",
     "expected": ["i don't know"], "episode": None},
    {"show": "the umbrella academy", "question": "What is Luther's shoe size?",
     "expected": ["i don't know"], "episode": None},
    {"show": "chernobyl", "question": "What is the name of Legasov's wife?",
     "expected": ["i don't know"], "episode": None},
]


def is_correct(answer, expected):
    answer = answer.lower().replace("’", "'")  # curly apostrophe -> straight
    if expected == ["i don't know"]:
        return answer.startswith("i don't know")
    return any(keyword in answer for keyword in expected)


def retrieval_hit(show, question, episode):
    # Search separately instead of using ask()'s sources, because ask()
    # returns empty sources when the answer is "I don't know".
    # Seasons may be stored as int or str, so compare as strings.
    season, ep = episode
    chunks = search_show(show, question)
    return any(str(c["season"]) == str(season) and c["episode"] == ep for c in chunks)


def run_eval():
    correct = 0
    failures = []
    start = time.time()

    for i, case in enumerate(TEST_CASES, start=1):
        result = ask(case["show"], case["question"])
        ok = is_correct(result["answer"], case["expected"])
        if ok:
            correct += 1

        print(f"[{i}] {'PASS' if ok else 'FAIL'}  {case['question']}")
        print(f"    expected: {' / '.join(case['expected'])}")
        print(f"    got:      {result['answer']}")
        if case["episode"]:
            hit = retrieval_hit(case["show"], case["question"], case["episode"])
            print(f"    retrieval: {'found' if hit else 'MISSED'} S{case['episode'][0]}E{case['episode'][1]}")
            if not ok:
                failures.append((i, "retrieval" if not hit else "LLM"))
        elif not ok:
            failures.append((i, "LLM"))
        print()

    print(f"Score: {correct}/{len(TEST_CASES)}  ({time.time() - start:.0f}s)")
    for i, cause in failures:
        print(f"  #{i} failed: probably {cause}")


if __name__ == "__main__":
    run_eval()
