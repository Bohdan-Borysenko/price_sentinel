from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from .database import get_db
from .models import Product
from .schemas import ProductCreate, ProductResponse
from .tasks import scrape_price

app = FastAPI(title="Price Sentinel API")

@app.get("/")
async def root():
    return {"message": "Price Sentinel API is running"}

# Эндпоинт для добавления нового товара для отслеживания
@app.post("/products/", response_model=ProductResponse)
async def create_product(product_data: ProductCreate, db: AsyncSession = Depends(get_db)):
    # 1. Проверяем, есть ли уже такой товар
    result = await db.execute(select(Product).where(Product.url == product_data.url))
    existing_product = result.scalars().first()
    
    if existing_product:
        raise HTTPException(status_code=400, detail="Этот товар уже отслеживается")

    # 2. Создаем новую запись в базе
    new_product = Product(
        url=product_data.url,
        target_price=product_data.target_price
    )
    
    db.add(new_product)
    await db.commit()
    await db.refresh(new_product)

    # --- ИЗМЕНЕНИЯ ЗДЕСЬ ---
    # Переносим импорт внутрь, чтобы избежать проблем с инициализацией Celery
    from .tasks import scrape_price
    
    # Добавляем принт, чтобы увидеть это в логах docker-compose logs -f app
    print(f"DEBUG: Triggering scrape_price.delay for ID {new_product.id}")
    
    # Отправляем задачу
    scrape_price.delay(new_product.id, new_product.url)
    # -----------------------
    
    return new_product