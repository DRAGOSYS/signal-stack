import json
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
FILE = Path("interview.json")

PROMPT = """You are interviewing a founder to set up a business intelligence system.
Using the company profile and previous answers, ask the ONE most useful next question.
Do not repeat a topic already covered. Follow up if the last answer was vague or
revealed something important. If a question was skipped, do not ask it again.
Over 10 questions, cover revenue, customers, their problems, why they choose us,
competitors, market changes, risks, growth goals, internal data and key decisions.
Return JSON: {"question": str, "why": str}"""

def next_question(profile, history):
    reply = Groq().chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": json.dumps(
                {"profile": profile, "previous": history})},
        ],
        response_format={"type": "json_object"},
        reasoning_effort="low",
        max_completion_tokens=1000,
    )
    return json.loads(reply.choices[0].message.content)

def save(history):
    FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")

if __name__ == "__main__":
    profile = json.loads(Path("profile.json").read_text(encoding="utf-8"))
    history = json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else []

    while len(history) < 10:
        q = next_question(profile, history)
        print(f"\nQ{len(history) + 1}. {q['question']}")
        answer = input("Answer (Enter to skip): ").strip()
        history.append({"question": q["question"], "answer": answer or "SKIPPED"})
        save(history)

    while True:
        choice = input("\nQuestion number to edit (Enter to finish): ").strip()
        if not choice:
            break
        if choice.isdigit() and 1 <= int(choice) <= len(history):
            history[int(choice) - 1]["answer"] = input("New answer: ").strip()
            save(history)