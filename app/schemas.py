from pydantic import BaseModel, HttpUrl
from typing import Optional

# Что мы ждем от пользователя при добавлении товара
class ProductCreate(BaseModel):
    url: str
    target_price: float

# Что мы будем возвращать пользователю (ответ от API)
class ProductResponse(BaseModel):
    id: int
    url: str
    title: Optional[str] = None
    target_price: float
    last_price: Optional[float] = None

    class Config:
        from_attributes = True