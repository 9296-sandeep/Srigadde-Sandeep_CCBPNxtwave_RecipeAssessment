from fastapi import FastAPI, Query
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from database import SessionLocal, engine
from models import Recipe, Base
from typing import Optional
from sqlalchemy import desc
from sqlalchemy.sql import text

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/api/recipes")
def get_recipes(page: int = 1, limit: int = 10, db: Session = next(get_db())):
    offset = (page - 1) * limit
    total = db.query(Recipe).count()
    recipes = db.query(Recipe).order_by(desc(Recipe.rating)).offset(offset).limit(limit).all()
    return {
        "page": page,
        "limit": limit,
        "total": total,
        "data": [r.__dict__ for r in recipes]
    }

@app.get("/api/recipes/search")
def search_recipes(
    db: Session = next(get_db()),
    calories: Optional[str] = None,
    title: Optional[str] = None,
    cuisine: Optional[str] = None,
    total_time: Optional[str] = None,
    rating: Optional[str] = None
):
    query = db.query(Recipe)
    
    if title:
        query = query.filter(Recipe.title.ilike(f"%{title}%"))
    if cuisine:
        query = query.filter(Recipe.cuisine.ilike(f"%{cuisine}%"))
    if rating:
        query = query.filter(text(f"rating {rating}"))
    if total_time:
        query = query.filter(text(f"total_time {total_time}"))
    if calories:
        query = query.filter(text(f"(nutrients->>'calories')::float {calories.replace('kcal', '').strip()}"))

    recipes = query.all()
    return {"data": [r.__dict__ for r in recipes]}
