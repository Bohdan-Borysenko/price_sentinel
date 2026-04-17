import httpx
import asyncio
import os
import random
from .worker import celery
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from .models import Product, PriceHistory
from .database import DATABASE_URL

# Создаем движок
engine = create_async_engine(DATABASE_URL, pool_pre_ping=True)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def send_telegram_alert(product_url, price):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("MY_CHAT_ID")
    if not token or not chat_id:
        print("DEBUG: TG credentials missing")
        return
    
    text = f"🚨 **Скидка!**\nЦена: {price}\nТовар: {product_url}"
    async with httpx.AsyncClient() as client:
        try:
            await client.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
            )
        except Exception as e:
            print(f"TG Error: {e}")

async def run_scrape_logic(product_id, url):
    # 1. Имитируем парсинг
    price = round(random.uniform(500, 2000), 2)
    print(f"DEBUG: Found price {price} for {url}")

    async with AsyncSessionLocal() as session:
        # 2. Ищем товар
        result = await session.execute(select(Product).where(Product.id == product_id))
        product = result.scalars().first()
        
        if product:
            # 3. Проверка цены
            if price <= product.target_price:
                print(f"DEBUG: Alerting TG for {price}")
                await send_telegram_alert(product.url, price)
            
            # 4. Сохранение
            product.last_price = price
            session.add(PriceHistory(product_id=product_id, price=price))
            await session.commit()
    return price

@celery.task
def scrape_price(product_id: int, url: str):
    # Запускаем асинхронную логику в синхронном Celery правильно
    return asyncio.run(run_scrape_logic(product_id, url))

@celery.task
def check_all_prices():
    async def get_ids():
        async with AsyncSessionLocal() as session:
            res = await session.execute(select(Product.id, Product.url))
            return res.all()
            
    products = asyncio.run(get_ids())
    for p_id, p_url in products:
        scrape_price.delay(p_id, p_url)