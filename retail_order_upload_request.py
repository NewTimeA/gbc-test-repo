import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("RETAIL_API_KEY")
BASE_URL = os.getenv("RETAIL_SITE_DOMAIN", "").rstrip("/")
UPLOAD_PATH = os.getenv("RETAIL_API_ORDER_UPLOAD_PATH", "api/v5/orders/upload")

UPLOAD_URL = f"{BASE_URL}/{UPLOAD_PATH}"
BATCH_SIZE = 50


def load_orders(filepath: str) -> list:
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)

def upload_batch(orders: list) -> dict:
    response = requests.post(
        UPLOAD_URL,
        data={
            "apiKey": API_KEY,
            "orders": json.dumps(orders, ensure_ascii=False),
        },
    )
    response.raise_for_status()
    return response.json()


def main():
    if not API_KEY or API_KEY == "your_api_key_here":
        raise ValueError("RETAIL_API_KEY не задан в .env")

    orders = load_orders("mock-orders.json")
    print(f"Загружено заказов из файла: {len(orders)}")

    for i in range(0, len(orders), BATCH_SIZE):
        batch = orders[i : i + BATCH_SIZE]
        batch_num = i // BATCH_SIZE + 1
        print(f"Отправка батча {batch_num} ({len(batch)} заказов)...")

        result = upload_batch(batch)

        if result.get("success"):
            uploaded = result.get("uploadedOrders", [])
            print(f"  Успешно загружено: {len(uploaded)} заказов")
            for order in uploaded:
                print(f"  - ID {order.get('id')}, номер {order.get('externalId')}")
        else:
            error = result.get("errorMsg", "Неизвестная ошибка")
            errors = result.get("errors", {})
            print(f"  Ошибка: {error}")
            if errors:
                print(f"  Детали: {errors}")


if __name__ == "__main__":
    main()