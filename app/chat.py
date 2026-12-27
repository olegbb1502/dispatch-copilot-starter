"""Порядок кроків задає цей код. Модель лише розуміє питання та формулює відповідь."""
import asyncio
import logging
import re
import time
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable

from app import db
from app.ai import actions, cache, filters, history, load, logs, model, prompt, reliable, roles, routing, safety, search, tools
from app.config import settings
from app.types import AnswerRejected, Busy, Intent, ModelError, Turn, User

log = logging.getLogger("chat")
UNAVAILABLE = "Модель зараз недоступна. Спробуйте ще раз за хвилину."


def fallback_intent(question: str) -> Intent:
    """Коли модель не пояснила питання, код бере хоча б номер рейсу."""
    found = re.search(r"UA-?\s?(\d{4})", question, re.IGNORECASE)
    return Intent(trip=f"UA-{found[1]}" if found else None, question=question)


async def load_history(session_id: str, login: str) -> list[dict]:
    return await db.fetch(
        "SELECT role, content FROM messages WHERE session_id=$1 AND login=$2 ORDER BY id", session_id, login)


async def save_history(session_id: str, turn: Turn, answer: str) -> None:
    for role, content in (("user", turn.question), ("assistant", answer)):
        await db.execute("INSERT INTO messages (session_id, login, role, content) VALUES ($1,$2,$3,$4)",
                         session_id, turn.user.login, role, content)


async def safely(step: str, call: Awaitable, default):
    """Збій одного AI-кроку не зупиняє сервіс."""
    try:
        return await call
    except Exception as error:
        log.warning("Крок «%s» не вдався: %r", step, error)
        return default


async def prepare_history(messages: list[dict]) -> list[dict]:
    recent = history.recent_messages(messages)
    older = messages[: len(messages) - len(recent)]
    summary = await safely("підсумок", asyncio.wait_for(history.summarize(older), settings.model_timeout), "")
    note = [{"role": "user", "content": f"Короткий зміст попередньої розмови: {summary}"}] if summary else []
    return note + recent


def scope_for(turn: Turn) -> list[int] | None:
    """Пошук іде лише по клієнту рейсу та лише в межах прав користувача."""
    allowed = roles.contract_scope(turn.user)
    trip_client = turn.facts.get("client_id")
    if trip_client is None:
        return allowed
    return [trip_client] if allowed is None or trip_client in allowed else []


async def answer(question: str, user: User, session_id: str,
                 is_disconnected: Callable[[], Awaitable[bool]]) -> AsyncIterator[dict]:
    started = time.monotonic()
    turn = Turn(request_id=uuid.uuid4().hex[:12], user=user, question=question)
    log.info("[%s] %s: %s", turn.request_id, user.login, filters.mask_phones(question))
    yield {"type": "start", "request_id": turn.request_id}

    async def step(name: str, data: dict) -> None:
        await safely("журнал", logs.log_step(turn, name, data), None)

    async def finish(text: str, outcome: str) -> list[dict]:
        if outcome != "rejected":
            await save_history(session_id, turn, text)
        await step("answer", {"outcome": outcome, "text": text,
                              "ms": round((time.monotonic() - started) * 1000)})
        return [{"type": "sources", "sources": turn.sources}, {"type": "done"}]

    async def refuse(reason: str) -> list[dict]:
        text = await safety.safe_answer(reason, turn)
        await safely("подія", safety.save_event(turn, reason), None)
        turn.sources = []
        return [{"type": "replace", "text": text}, *await finish(text, "rejected")]

    await step("question", {"login": user.login, "question": question})
    if problem := filters.check_input(question):
        for event in await refuse(problem):
            yield event
        return

    turn.history = await prepare_history(await load_history(session_id, user.login))
    turn.intent = await safely("розуміння", prompt.understand(question, turn.history), None) or fallback_intent(question)
    await step("intent", {"intent": turn.intent.intent, "trip": turn.intent.trip})

    # Проста відповідь з бази, без моделі.
    if quick := await safely("маршрут", routing.quick_answer(turn.intent, user), None):
        yield {"type": "delta", "text": quick}
        for event in await finish(quick, "quick"):
            yield event
        return

    needs_data = turn.intent.trip or turn.intent.intent == "find_delays"
    no_data = {"error": "Не вдалося отримати дані про рейс. Спробуйте ще раз."} if needs_data else {}
    turn.facts = await safely("інструменти", tools.gather_facts(turn.intent, user), no_data)
    await step("facts", turn.facts)

    if turn.intent.intent == "reschedule":
        if proposal := await safely("дія", actions.propose_reschedule(turn.intent, user, turn.facts), None):
            yield {"type": "delta", "text": proposal["text"]}
            if proposal.get("id"):
                yield {"type": "action", "id": proposal["id"]}
            for event in await finish(proposal["text"], "proposal"):
                yield event
            return

    key = cache.cache_key(turn)
    if key and (cached := await safely("кеш", cache.use_cache(key), None)):
        turn.sources = cached["sources"]
        yield {"type": "delta", "text": cached["text"]}
        for event in await finish(cached["text"], "cached"):
            yield event
        return

    db.search_scope.set(scope_for(turn))
    turn.clauses = await safely("пошук", search.search_contracts(question, user), [])
    turn.facts, turn.clauses = roles.hide_for_role(user, turn.facts, turn.clauses)
    if missing := search.check_found(turn.intent, turn.clauses, turn.facts):
        yield {"type": "delta", "text": missing}
        for event in await finish(missing, "not_found"):
            yield event
        return

    try:
        messages, turn.sources = search.add_clauses(prompt.build_messages(turn), turn.clauses)
    except OSError as error:
        log.error("[%s] промпт: %r", turn.request_id, error)
        yield {"type": "error", "message": "Помилка налаштування: не знайдено файл промпту."}
        return
    await step("request", {"sources": turn.sources, "messages": len(messages)})

    stream = reliable.with_retry(lambda: reliable.with_timeout(model.stream_model(messages)))
    stream = load.limit_parallel(stream)
    stream = reliable.stop_if_disconnected(stream, is_disconnected)
    stream = filters.guard_stream(stream, turn)
    parts: list[str] = []
    try:
        async for part in stream:
            parts.append(part)
            yield {"type": "delta", "text": part}
    except AnswerRejected as rejected:
        for event in await refuse(rejected.reason):
            yield event
        return
    except Busy as busy:
        await step("answer", {"outcome": "busy"})
        yield {"type": "error", "message": str(busy)}
        return
    except Exception as error:
        log.error("[%s] модель: %r", turn.request_id, error)
        await step("answer", {"outcome": "error", "error": repr(error)})
        card = await safely("картка", routing.fallback_answer(turn), None)
        if card:
            yield {"type": "replace", "text": card}
        else:
            yield {"type": "error", "message": str(error) if isinstance(error, ModelError) else UNAVAILABLE}
        return

    if await is_disconnected():
        await step("answer", {"outcome": "cancelled"})
        return
    text = "".join(parts)
    if key and text:
        await safely("кеш", cache.use_cache(key, {"text": text, "sources": turn.sources}), None)
    for event in await finish(text, "model"):
        yield event
