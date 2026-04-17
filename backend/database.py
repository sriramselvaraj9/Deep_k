from sqlalchemy import create_engine, Column, Integer, String, DateTime, JSON, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
import json
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///recipes.db")

if "sqlite" in DATABASE_URL:
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Recipe(Base):
    __tablename__ = "recipes"
    
    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, unique=True, index=True)
    title = Column(String, index=True)
    cuisine = Column(String)
    prep_time = Column(String)
    cook_time = Column(String)
    total_time = Column(String)
    servings = Column(Integer)
    difficulty = Column(String)
    ingredients = Column(JSON)
    instructions = Column(JSON)
    nutrition_estimate = Column(JSON)
    substitutions = Column(JSON)
    shopping_list = Column(JSON)
    related_recipes = Column(JSON)
    raw_content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            "id": self.id,
            "url": self.url,
            "title": self.title,
            "cuisine": self.cuisine,
            "prep_time": self.prep_time,
            "cook_time": self.cook_time,
            "total_time": self.total_time,
            "servings": self.servings,
            "difficulty": self.difficulty,
            "ingredients": self.ingredients if isinstance(self.ingredients, list) else json.loads(self.ingredients) if self.ingredients else [],
            "instructions": self.instructions if isinstance(self.instructions, list) else json.loads(self.instructions) if self.instructions else [],
            "nutrition_estimate": self.nutrition_estimate if isinstance(self.nutrition_estimate, dict) else json.loads(self.nutrition_estimate) if self.nutrition_estimate else {},
            "substitutions": self.substitutions if isinstance(self.substitutions, list) else json.loads(self.substitutions) if self.substitutions else [],
            "shopping_list": self.shopping_list if isinstance(self.shopping_list, dict) else json.loads(self.shopping_list) if self.shopping_list else {},
            "related_recipes": self.related_recipes if isinstance(self.related_recipes, list) else json.loads(self.related_recipes) if self.related_recipes else [],
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
