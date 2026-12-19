import os
from fastapi import FastAPI, Request
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Update
from dotenv import load_dotenv

from handlers import router
from database import init_db

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
dp.include_router(router)

# Vercel aynan shu "app" obyektini qidiradi
app = FastAPI()


@app.get("/")
async def root():
    return {"status": "ok", "message": "QR bot webhook server"}


@app.get("/setwebhook")
async def set_webhook(request: Request):
    host = request.headers.get("host")
    url = f"https://{host}/webhook"
    await init_db()
    await bot.set_webhook(url)
    return {"ok": True, "webhook": url}


@app.post("/webhook")
async def webhook(request: Request):
    try:
        data = await request.json()
        update = Update(**data)
        await init_db()
        await dp.feed_update(bot, update)
    except Exception as e:
        print("Webhook error:", e)
    return {"ok": True}