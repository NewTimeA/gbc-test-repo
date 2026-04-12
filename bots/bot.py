import asyncio
import os
import requests
from datetime import datetime
from aiogram import Bot
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
CRM_BASE_URL = os.getenv("RETAIL_SITE_DOMAIN", "").rstrip("/")
CRM_KEY = os.getenv("RETAIL_API_KEY")

THRESHOLD = 50000
POLL_INTERVAL = 30

if not BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN не задан в .env")
if not CHAT_ID:
    raise ValueError("TELEGRAM_CHAT_ID не задан в .env")
if not CRM_BASE_URL or not CRM_KEY:
    raise ValueError("RETAIL_SITE_DOMAIN или RETAIL_API_KEY не заданы в .env")

bot = Bot(token=BOT_TOKEN)
last_check = datetime.now()