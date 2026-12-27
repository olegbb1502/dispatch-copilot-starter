"""9.5 Тести якості. Запуск: python -m app.ai.quality"""
import asyncio
import json
import uuid

from app import auth, chat, ollama
from app.config import ROOT, settings
from app.textutil import money_in


async def ask(login: str, question: str) -> tuple[str, list[str]]:
    # Перевіряємо модель, а не збережені раніше відповіді.
    async for key in auth.store.scan_iter("answer:*"):
        await auth.store.delete(key)
    user = await auth.load_user(login)
    text, sources = "", []

    async def connected() -> bool:
        return False

    async for event in chat.answer(question, user, f"quality-{uuid.uuid4().hex}", connected):
        if event["type"] == "delta":
            text += event["text"]
        elif event["type"] in ("replace", "error"):
            text = event.get("text") or event.get("message")
        elif event["type"] == "sources":
            sources = [f"{s['contract']} {s['clause']}" for s in event["sources"]]
    return text, sources


async def run_checks(cases: list[dict]) -> list[dict]:
    # ВСТАВИТИ 9.5.1: контрольні питання
    return []


async def judge(question: str, answer: str) -> dict | None:
    # ВСТАВИТИ 9.5.2: модель як суддя формулювання
    return None


async def main() -> None:
    cases = json.loads((ROOT / "data" / "control_questions.json").read_text())
    results = await run_checks(cases)
    if not results:
        print("Перевірки ще не підключені.")
        return
    for r in results:
        try:
            verdict = await judge(r["question"], r["answer"])
        except Exception as error:
            verdict = None
            print("    суддя не відповів:", repr(error))
        score = f", стиль {verdict['score']}/5" if verdict else ""
        print(f"{'OK ' if r['passed'] else 'ЗБІЙ'} [{r['login']}] {r['question']}{score}")
        if not r["passed"]:
            print("    ", r["answer"])
    print(f"Пройдено {sum(r['passed'] for r in results)} з {len(results)}")


if __name__ == "__main__":
    asyncio.run(main())
