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


def fetch_new_orders(since: datetime) -> list:
    response = requests.get(
        f"{CRM_BASE_URL}/api/v5/orders/history",
        params={
            "apiKey": CRM_KEY,
            "filter[startDate]": since.strftime("%Y-%m-%d %H:%M:%S"),
        },
    )
    response.raise_for_status()
    data = response.json()

    if not data.get("success"):
        raise RuntimeError(data.get("errorMsg", "Ошибка запроса к RetailCRM"))

    new_orders = []
    seen_ids = set()

    for change in data.get("history", []):
        if change.get("field") != "status":
            continue
        if change.get("newValue", {}).get("code") != "new":
            continue

        order = change.get("order", {})
        order_id = order.get("id")
        if order_id and order_id not in seen_ids:
            seen_ids.add(order_id)
            new_orders.append(order)

    return new_orders


async def check_orders():
    global last_check

    since = last_check
    last_check = datetime.now()

    orders = await asyncio.to_thread(fetch_new_orders, since)

    for order in orders:
        total = float(order.get("totalSumm", 0))
        if total < THRESHOLD:
            continue

        text = (
            f"Крупный заказ!\n"
            f"Клиент: {order.get('firstName', '')} {order.get('lastName', '')}\n"
            f"Сумма: {total:,.0f} тенге\n"
            f"Телефон: {order.get('phone', 'не указан')}"
        )
        await bot.send_message(CHAT_ID, text)

async def main():
    print("Мониторинг запущен!")
    while True:
        try:
            await check_orders()
        except Exception as e:
            print(f"Ошибка: {e}")
        await asyncio.sleep(POLL_INTERVAL)

asyncio.run(main())
