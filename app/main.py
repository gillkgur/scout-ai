from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.integrations.telegram_bot import create_telegram_application


@asynccontextmanager
async def lifespan(app: FastAPI):
    telegram_app = create_telegram_application(
        settings.telegram_bot_token
    )

    await telegram_app.initialize()
    await telegram_app.start()

    if telegram_app.updater is None:
        raise RuntimeError("Telegram updater is unavailable.")

    await telegram_app.updater.start_polling()

    app.state.telegram_app = telegram_app

    yield

    await telegram_app.updater.stop()
    await telegram_app.stop()
    await telegram_app.shutdown()


app = FastAPI(
    title="Scout - Job Hunt Assistant",
    description="Personal job hunting assistant",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": "scout",
        "version": "0.1.0",
    }


@app.get("/")
async def root():
    return {
        "message": "Welcome to Scout, your personal job-hunting assistant!"
    }
