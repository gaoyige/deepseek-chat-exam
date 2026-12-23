from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, chat, conversations, models
from app.core.config import get_settings
from app.db.base import create_all, init_engine


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_engine(get_settings().database_url)
    await create_all()
    yield


settings = get_settings()

app = FastAPI(title="DeepSeek Chat API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(conversations.router)
app.include_router(models.router)
app.include_router(chat.router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}
