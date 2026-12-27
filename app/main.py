import json
import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from app import access, auth, chat, db, domain
from app.ai import actions, logs, release
from app.config import ROOT
from app.types import User

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
COOKIE = "session"


@asynccontextmanager
async def lifespan(app: FastAPI):
    await db.init()
    yield


app = FastAPI(title="Помічник диспетчера", lifespan=lifespan)


class Login(BaseModel):
    login: str
    password: str


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    session_id: str = Field(min_length=1, max_length=64)


async def current(request: Request) -> User:
    user = await auth.user_for(request.cookies.get(COOKIE))
    if not user:
        raise HTTPException(401, "Увійдіть у систему.")
    return user


def only_admin(user: User = Depends(current)) -> User:
    if user.role != "admin":
        raise HTTPException(403, "Доступно лише адміністратору.")
    return user


@app.get("/")
def index():
    return FileResponse(ROOT / "app" / "static" / "index.html")


@app.get("/health")
async def health():
    await db.fetch_one("SELECT 1")
    await auth.store.ping()
    return {"status": "ok"}


@app.post("/api/login")
async def login(body: Login, response: Response):
    token = await auth.login(body.login, body.password)
    if not token:
        raise HTTPException(401, "Невірний логін або пароль.")
    response.set_cookie(COOKIE, token, httponly=True, samesite="strict", max_age=auth.SESSION_SECONDS)
    return await auth.load_user(body.login)


@app.post("/api/logout")
async def logout(request: Request, response: Response):
    await auth.logout(request.cookies.get(COOKIE, ""))
    response.delete_cookie(COOKIE)
    return {}


@app.get("/api/me")
async def me(user: User = Depends(current)):
    return user


@app.get("/api/shipments")
async def shipments(user: User = Depends(current)):
    rows = await db.fetch(domain.TRIP_SQL + " ORDER BY t.number")
    cards = [await domain.shipment_card(t["number"], user) for t in rows if access.can_see(user, t)]
    return [access.public_card(card, user) for card in cards]


@app.post("/api/chat")
async def ask(body: Question, request: Request, user: User = Depends(current)):
    async def events():
        async for event in chat.answer(body.question, user, body.session_id, request.is_disconnected):
            yield json.dumps(event, ensure_ascii=False) + "\n"

    return StreamingResponse(events(), media_type="application/x-ndjson")


@app.post("/api/actions/{action_id}/confirm")
async def confirm(action_id: str, user: User = Depends(current)):
    message = await actions.run_confirmed(action_id, user)
    return {"message": message or "Дії ще не підключені."}


@app.post("/api/admin/reindex")
async def reindex(user: User = Depends(only_admin)):
    await auth.store.lpush("jobs", "reindex")
    return {"message": "Індексацію поставлено в чергу."}


@app.get("/api/admin/report")
async def report(user: User = Depends(only_admin)):
    return await logs.daily_report()


@app.get("/api/admin/requests/{request_id}")
async def request_log(request_id: str, user: User = Depends(only_admin)):
    return await release.find_by_request_id(request_id)
