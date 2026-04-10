import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("RETAIL_API_KEY")
BASE_URL = os.getenv("RETAIL_SITE_DOMAIN", "").rstrip("/")
UPLOAD_PATH = os.getenv("RETAIL_API_ORDER_UPLOAD_PATH", "api/v5/orders/upload")
RETAIL_SITE_CODE=os.getenv("RETAIL_SITE_CODE")

UPLOAD_URL = f"{BASE_URL}/{UPLOAD_PATH}"
BATCH_SIZE = 50

def load_orders(filepath: str) -> list:
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)

def upload_batch(orders: list) -> dict:
    response = requests.post(
        UPLOAD_URL,
        params={"apiKey": API_KEY},
        data={
            "orders": json.dumps(orders, ensure_ascii=False),
            "site": RETAIL_SITE_CODE,
        },
    )
    response.raise_for_status()

    return response.json()


def main():
    if not API_KEY:
        raise ValueError("RETAIL_API_KEY не задан в .env")

    orders = load_orders("mock-orders.json")
    print(f"Загружено заказов из файла: {len(orders)}")

    for idx, order in enumerate(orders, start=1):
        order["orderType"] = "main"
        if "externalId" not in order:
            order["externalId"] = f"nova-{idx:04d}"

    for i in range(0, len(orders), BATCH_SIZE):
        batch = orders[i : i + BATCH_SIZE]
        batch_num = i // BATCH_SIZE + 1
        print(f"Отправка батча {batch_num} ({len(batch)} заказов)...")

        result = upload_batch(batch)

        if result.get("success"):
            uploaded = result.get("uploadedOrders", [])
            print(f"  Успешно загружено: {len(uploaded)} заказов")
        else:
            error = result.get("errorMsg", "Неизвестная ошибка")
            errors = result.get("errors", {})
            print(f"  Ошибка: {error}")
            if errors:
                print(f"  Детали: {errors}")


if __name__ == "__main__":
    main()