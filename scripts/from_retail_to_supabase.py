import os
import requests
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

RETAIL_API_KEY = os.getenv("RETAIL_API_KEY")
RETAIL_BASE_URL = os.getenv("RETAIL_SITE_DOMAIN", "").rstrip("/")
SUPABASE_URL = os.getenv("SUPABASE_SITE_DOMAIN")
SUPABASE_API_KEY = os.getenv("SUPABASE_API_KEY")

if not RETAIL_API_KEY:
    raise ValueError("RETAIL_API_KEY не задан в .env")
if not RETAIL_BASE_URL:
    raise ValueError("RETAIL_SITE_DOMAIN не задан в .env")
if not SUPABASE_URL or not SUPABASE_API_KEY:
    raise ValueError("SUPABASE_SITE_DOMAIN или SUPABASE_API_KEY не заданы в .env")

supabase = create_client(SUPABASE_URL, SUPABASE_API_KEY)

ORDERS_URL = f"{RETAIL_BASE_URL}/api/v5/orders"


def fetch_orders() -> list:
    all_orders = []
    page = 1

    while True:
        response = requests.get(
            ORDERS_URL,
            params={"apiKey": RETAIL_API_KEY, "limit": 100, "page": page},
        )
        response.raise_for_status()
        data = response.json()

        if not data.get("success"):
            raise RuntimeError(data.get("errorMsg", "Ошибка запроса к RetailCRM"))

        orders = data.get("orders", [])
        all_orders.extend(orders)

        total_pages = data.get("pagination", {}).get("totalPageCount", 1)

        if page >= total_pages:
            break
        page += 1

    return all_orders


def main():
    print("Получение заказов из RetailCRM...")
    orders = fetch_orders()
    print(f"Получено заказов: {len(orders)}")

    for order in orders:
        supabase.table("orders").insert({
            "external_id": order.get("externalId"),
            "first_name": order.get("firstName"),
            "last_name": order.get("lastName"),
            "status": order.get("status"),
            "total_summ": order.get("totalSumm"),
            "created_at": order.get("createdAt"),
        }).execute()

    print(f"Загружено в Supabase: {len(orders)} заказов")


if __name__ == "__main__":
    main()
